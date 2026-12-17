"""Reusable step: read a YAML config file into a Python dictionary."""
from pathlib import Path

import yaml


def read_yaml(path: str | Path) -> dict:
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"YAML file not found: {path}")
    with path.open(encoding="utf-8") as f:
        return yaml.safe_load(f) or {}
