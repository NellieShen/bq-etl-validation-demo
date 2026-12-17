"""Root conftest: shared command-line option and fixture for all tests."""
import os
from pathlib import Path

import pytest

from shared_steps.df_compare import DATACONVERSIONOBJ


def pytest_addoption(parser):
    parser.addoption(
        "--env",
        action="store",
        default=os.getenv("TEST_ENV", "qa"),
        help="Environment name defined in config/environment.yaml (e.g. dev, qa). Default: dev",
    )


def _report_name(config) -> str:
    """Name the pytest HTML report after what is being run.

    - one test file (or one class/test in it)  -> the file name, e.g. test_department_e2e
    - one test folder                          -> the folder name, e.g. ETL_Department_E2E
    - the whole project / several files        -> pytest_report
    """
    base = Path(config.invocation_params.dir)
    root = config.rootpath.resolve()
    names = set()
    for arg in config.args:
        path = (base / str(arg).split("::")[0]).resolve()
        if path in (root, root / "tests"):
            return "pytest_report"
        names.add(path.stem if path.is_file() else path.name)
    return names.pop() if len(names) == 1 else "pytest_report"


@pytest.hookimpl(tryfirst=True)
def pytest_configure(config):
    """Always write the pytest HTML report to <project root>/test_report/<name>.html.

    pytest-html resolves a relative path from the folder pytest was started in
    (PyCharm starts it in the test's own folder), so we set an absolute path.
    Pass --html=<path> yourself to override.
    """
    if hasattr(config.option, "htmlpath") and not config.option.htmlpath:
        config.option.htmlpath = str(config.rootpath / "test_report" / f"{_report_name(config)}.html")
        config.option.self_contained_html = True


def pytest_terminal_summary(terminalreporter, config):
    """Say so clearly when the HTML report cannot be created."""
    if not hasattr(config.option, "htmlpath"):
        terminalreporter.write_line(
            "WARNING: pytest-html is not installed in this Python environment, so no "
            "HTML report was created. Run: pip install pytest-html",
            yellow=True,
        )


@pytest.fixture(scope="session")
def env_name(request) -> str:
    return request.config.getoption("--env")


@pytest.fixture
def converter() -> DATACONVERSIONOBJ:
    """A fresh DATACONVERSIONOBJ for every test (so report_path is never shared)."""
    return DATACONVERSIONOBJ()
