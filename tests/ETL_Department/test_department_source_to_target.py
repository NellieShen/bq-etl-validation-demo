"""Source (CSV) -> Target (MySQL departments table) comparison test."""
from pathlib import Path

from shared_steps.csv_reader import CSVREADER
from shared_steps.db_connection import get_df_db_value
from shared_steps.input_data import input_data_dict


class TestETLDepartment:
    file_path = Path(__file__).parent                      # folder with data.yaml + CSV
    file_name_without_extension = Path(__file__).stem      # used to name the HTML report

    def test_etl_department(self, data, env_name, converter):
        # Getting input data from data.yaml file
        input_data = input_data_dict(data)

        # Source: CSV with renamed columns and mapped status values
        source_df = CSVREADER.source_csv_creation_rename_column_name(
            self.file_path,
            input_data["source_file_name"],
            input_data["rename_columns"],
            input_data["value_maps"],
        )

        # Target: query from data.yaml, run against the chosen environment
        target_df = get_df_db_value(
            self.file_path,
            env_name,
            "extract_data_from_target_query1",
            "Departments_Columns",
        )

        # Compare and create the HTML report in df_report/
        compare = converter.compare_and_report_creation(
            source_df,
            target_df,
            input_data["join_column"],
            "Source",
            "Target",
            self.file_name_without_extension,
        )

        converter.fail_if_mismatch(
            compare, f"Source CSV and target table {input_data['target_table']}"
        )
