"""Create the dataset and the demo tables in BigQuery. Safe to re-run.

Usage (from the project root):
    python scripts/setup_bigquery_tables.py            # uses --env / TEST_ENV, default qa
    python scripts/setup_bigquery_tables.py --env dev
"""
import argparse
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from google.cloud import bigquery  # noqa: E402

from shared_steps.db_connection import ENV_CONFIG_PATH, get_client  # noqa: E402
from shared_steps.yaml_reader import read_yaml  # noqa: E402

SQL_FILE = ROOT / "sql" / "setup_departments_tables.sql"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--env", default=os.getenv("TEST_ENV", "qa"),
                        help="Environment name in config/environment.yaml")
    args = parser.parse_args()

    environments = read_yaml(ENV_CONFIG_PATH).get("environments", {})
    if args.env not in environments:
        raise SystemExit(f"Unknown environment '{args.env}'. Defined: {', '.join(environments)}")
    settings = environments[args.env]

    client = get_client(settings.get("project_id"), settings.get("location"))
    dataset_id = f"{client.project}.{settings.get('dataset', 'employees')}"

    dataset = bigquery.Dataset(dataset_id)
    dataset.location = settings.get("location") or "US"
    client.create_dataset(dataset, exists_ok=True)

    job_config = bigquery.QueryJobConfig(default_dataset=dataset_id)
    client.query(SQL_FILE.read_text(encoding="utf-8"), job_config=job_config).result()
    print(f"Demo tables created in {dataset_id}")


if __name__ == "__main__":
    main()
