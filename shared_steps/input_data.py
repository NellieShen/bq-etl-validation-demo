"""Turn the YAML dictionary into a flat dictionary of test inputs."""


def input_data_dict(data: dict) -> dict:
    params = data["source_file_parameter"]
    return {
        "target_table": params["target_table"],
        "source_file_name": params["source_file_name"],
        "join_column": params["join_column"],
        "rename_columns": params.get("rename_columns", {}),
        "value_maps": params.get("value_maps", {}),
    }
