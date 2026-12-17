"""Reusable steps: connect to BigQuery and load query results into a DataFrame.

Connection settings (project_id / location) come from config/environment.yaml.
A value left out falls back to the BQ_PROJECT_ID / BQ_LOCATION environment variables,
and project_id then falls back to your default gcloud project.
Authentication uses Application Default Credentials (gcloud auth application-default login),
so there are no passwords in the config.
"""
import os
from functools import lru_cache
from pathlib import Path

import pandas as pd
from google.cloud import bigquery

from shared_steps.yaml_reader import read_yaml

# <project root>/config/environment.yaml - shared connection settings for all tests
ENV_CONFIG_PATH = Path(__file__).resolve().parents[1] / "config" / "environment.yaml"


@lru_cache(maxsize=None)
def get_client(project_id=None, location=None) -> bigquery.Client:
    """One client per (project, location), reused by every query in the test run."""
    return bigquery.Client(
        project=project_id or os.getenv("BQ_PROJECT_ID") or None,
        location=location or os.getenv("BQ_LOCATION") or None,
    )


def _normalize_dtypes(df: pd.DataFrame) -> pd.DataFrame:
    """Turn BigQuery's nullable pandas types into plain ones so they compare cleanly with CSV data.

    INT64 columns arrive as nullable Int64 and are cast to int64 when they hold no nulls;
    string columns are cast to plain object.
    """
    for column in df.columns:
        dtype = df[column].dtype
        if pd.api.types.is_extension_array_dtype(dtype):
            if pd.api.types.is_integer_dtype(dtype) and not df[column].isna().any():
                df[column] = df[column].astype("int64")
            elif pd.api.types.is_string_dtype(dtype):
                df[column] = df[column].astype(object)
    return df


def read_query(query: str, project_id=None, location=None, **_unused) -> pd.DataFrame:
    """Run a SELECT and return the result as a DataFrame.

    Extra keys from the environment entry (for example `dataset`) are accepted and ignored here;
    they are only used by scripts/setup_bigquery_tables.py.
    """
    client = get_client(project_id, location)
    return _normalize_dtypes(client.query(query).to_dataframe())


def get_df_db_value(file_path, env_name: str, query_key: str, columns_key: str) -> pd.DataFrame:
    """Load the target DataFrame using settings from <file_path>/data.yaml.

    env_name:    key under `environments` in config/environment.yaml
    query_key:   key under `queries` (the SQL to run)
    columns_key: key under `columns` (columns to keep, in order)
    """
    data = read_yaml(Path(file_path) / "data.yaml")
    environments = read_yaml(ENV_CONFIG_PATH).get("environments", {})

    try:
        env_settings = environments[env_name]
    except KeyError:
        known = ", ".join(environments)
        raise ValueError(
            f"Unknown environment '{env_name}'. Defined in {ENV_CONFIG_PATH.name}: {known}"
        ) from None

    query = data["queries"][query_key]
    columns = data["columns"][columns_key]

    df = read_query(query, **env_settings)
    return df[columns]
