from pathlib import Path

import pytest

from shared_steps.yaml_reader import read_yaml


@pytest.fixture(scope="module")
def data() -> dict:
    """Load data.yaml once for all tests in this folder."""
    return read_yaml(Path(__file__).parent / "data.yaml")
