"""End-to-end department ETL checks.

Phase 1: CSV file                        vs departments_source_table
Phase 2: departments_source_table (SQL-transformed) vs departments_target_table
"""
from pathlib import Path

from shared_steps.csv_reader import CSVREADER
from shared_steps.db_connection import get_df_db_value
from shared_steps.input_data import input_data_dict


class TestETLDepartmentE2E:
    file_path = Path(__file__).parent                      # folder with data.yaml + CSV
    file_name_without_extension = Path(__file__).stem      # used to name the HTML reports

    def test_phase1_csv_to_source_table(self, data, env_name, converter):
        input_data = input_data_dict(data)

        # CSV with renamed columns; status stays as raw 0/1 integers
        csv_df = CSVREADER.source_csv_creation_rename_column_name(
            self.file_path,
            input_data["source_file_name"],
            input_data["rename_columns"],
        )
        source_df = get_df_db_value(
            self.file_path, env_name, "extract_source_table_raw", "Departments_Columns"
        )

        compare = converter.compare_and_report_creation(
            csv_df, source_df, input_data["join_column"],
            "csv_df", "source_df", f"{self.file_name_without_extension}_phase1",
        )
        converter.fail_if_mismatch(compare, "CSV and departments_source_table")

    def test_phase2_source_to_target(self, data, env_name, converter):
        input_data = input_data_dict(data)

        # Status is converted to 'Active'/'Inactive' in SQL so both sides use text labels
        source_df2 = get_df_db_value(
            self.file_path, env_name, "extract_source_table_transformed", "Departments_Columns"
        )
        target_df2 = get_df_db_value(
            self.file_path, env_name, "extract_target_table", "Departments_Columns"
        )

        compare = converter.compare_and_report_creation(
            source_df2, target_df2, input_data["join_column"],
            "source_df2", "target_df2", f"{self.file_name_without_extension}_phase2",
        )
        converter.fail_if_mismatch(
            compare, f"departments_source_table and {input_data['target_table']}"
        )
