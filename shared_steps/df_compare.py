"""Reusable step: compare two DataFrames with datacompy and export an HTML report."""
from pathlib import Path

import datacompy
import pandas as pd
import pytest

REPORT_DIR = Path(__file__).resolve().parents[1] / "df_report"


class DATACONVERSIONOBJ:
    def __init__(self):
        self.report_path: Path | None = None

    def compare_and_report_creation(
        self,
        source_df: pd.DataFrame,
        target_df: pd.DataFrame,
        join_columns,
        source_name: str = "Source",
        target_name: str = "Target",
        report_name: str = "comparison_report",
        abs_tol: float = 0,
        rel_tol: float = 0,
        sample_count: int = 200,
        column_count: int = 200,
    ) -> datacompy.PandasCompare:
        """Compare the two DataFrames, write df_report/<report_name>.html, return the comparison."""
        if isinstance(join_columns, str):
            join_columns = [join_columns]

        compare = datacompy.PandasCompare(
            source_df,
            target_df,
            join_columns=join_columns,
            df1_name=source_name,
            df2_name=target_name,
            abs_tol=abs_tol,
            rel_tol=rel_tol,
        )

        REPORT_DIR.mkdir(parents=True, exist_ok=True)
        self.report_path = REPORT_DIR / f"{report_name}.html"
        compare.report(
            sample_count=sample_count,
            column_count=column_count,
            html_file=str(self.report_path),
        )
        return compare

    def mismatch_summary(self, compare: datacompy.PandasCompare) -> str:
        """Short, readable summary of what differs."""
        unequal = [
            f"{stat['column']} ({int(stat['unequal_cnt'])})"
            for stat in compare.column_stats
            if stat["unequal_cnt"]
        ]
        return (
            f"rows only in source: {len(compare.df1_unq_rows)}, "
            f"rows only in target: {len(compare.df2_unq_rows)}, "
            f"columns with unequal values: {', '.join(unequal) or 'none'}"
        )

    def fail_if_mismatch(self, compare: datacompy.PandasCompare, description: str) -> None:
        """Fail the test with a short message (no long traceback) when the data differs."""
        if compare.matches():
            return
        pytest.fail(
            f"{description} differ\n"
            f"  {self.mismatch_summary(compare)}\n"
            f"  datacompy report: {self.report_path}",
            pytrace=False,
        )
