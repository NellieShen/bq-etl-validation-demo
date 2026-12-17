"""Reusable step: read a source CSV file into a DataFrame."""
from pathlib import Path

import pandas as pd


class CSVREADER:
    @staticmethod
    def read_csv_file(path: str | Path) -> pd.DataFrame:
        path = Path(path)
        if not path.exists():
            raise FileNotFoundError(f"CSV file not found: {path}")
        return pd.read_csv(path)

    @staticmethod
    def source_csv_creation_rename_column_name(
        file_path: str | Path,
        file_name: str,
        rename_columns: dict | None = None,
        value_maps: dict | None = None,
    ) -> pd.DataFrame:
        """Read <file_path>/<file_name>.csv, rename columns and map coded values.

        rename_columns: {"dept no": "dept_no", ...}
        value_maps:     {"status": {1: "Active", 0: "Inactive"}}
        """
        df = CSVREADER.read_csv_file(Path(file_path) / f"{file_name}.csv")
        if rename_columns:
            df = df.rename(columns=rename_columns)
        for column, mapping in (value_maps or {}).items():
            df[column] = df[column].map(mapping)
        return df
