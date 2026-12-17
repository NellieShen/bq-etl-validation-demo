# ETL Source-to-Target Validation (Python, pandas, PyTest) on BigQuery

Automated checks that compare a **source CSV file** and **source BigQuery table** against a
**target BigQuery table**, and report the differences in HTML. Built with [pandas](https://pandas.pydata.org/),
[datacompy](https://capitalone.github.io/datacompy/), [pytest](https://docs.pytest.org/) and the
[BigQuery Python client](https://cloud.google.com/python/docs/reference/bigquery/latest).

This is the same framework as the MySQL version. Only the database connection layer
(`shared_steps/db_connection.py`), the setup SQL and the config changed. The tests, `data.yaml` files,
CSV reader and datacompy reports are reused as they are.

```
data.yaml ──> input_data_dict() ──┐
CSV (rename + value maps) ────────┼─> DATACONVERSIONOBJ ─> df_report/<test_file_name>.html
BigQuery (query from data.yaml) ──┘
```

## What the demo shows

The seed data contains deliberate defects, so you can see the tests catch them:

| Defect in `departments_target_table`           | How it shows up in the `test_phase2_source_to_target` report |
|------------------------------------------------|--------------------------------------------------------------|
| `d001` status is `Unknown` (source is Active)  | unequal value in `status`                                    |
| `d002` and `d004` names differ from the source | unequal values in `dept_name`                                |
| `d007` loaded twice (duplicate key)            | extra row only in the target; "duplicates on match values: Yes" |
| `d008` missing from the target                 | row only in the source                                       |

Both tables have 9 rows, so a row count alone would not catch these defects. Comparing values and keys does.
BigQuery does not enforce primary keys, which is why a duplicate key can be loaded at all.

## Expected results (with the demo seed data)

| Test                                   | Expected | Why                                                  |
|----------------------------------------|----------|------------------------------------------------------|
| `test_etl_department`                  | Pass     | CSV matches `departments_simple_target`              |
| `test_phase1_csv_to_source_table`      | Pass     | CSV matches `departments_source_table`               |
| `test_phase2_source_to_target`         | **Fail** | name, status, duplicate, and missing-row defects     |

## Project structure

```
├── .github/workflows/tests.yml # CI: runs the tests on every push and pull request
├── conftest.py                 # --env option, env_name + converter fixtures, pytest report naming
├── config/
│   └── environment.example.yaml  # copy to environment.yaml (git-ignored) and fill in
├── sql/
│   └── setup_departments_tables.sql  # BigQuery SQL that creates and seeds the demo tables
├── scripts/
│   └── setup_bigquery_tables.py      # creates the dataset and runs the SQL above
├── pytest.ini
├── requirements.txt
├── shared_steps/               # reusable steps shared across tests
│   ├── csv_reader.py           #   read CSV, rename columns, map coded values
│   ├── db_connection.py        #   BigQuery client, run query, return DataFrame
│   ├── df_compare.py           #   datacompy comparison + HTML report + fail summary
│   ├── input_data.py           #   input_data_dict(data)
│   └── yaml_reader.py          #   read_yaml(path) -> dict
├── df_report/                  # datacompy comparison reports (generated)
├── test_report/                # pytest HTML reports (generated)
└── tests/
    ├── ETL_Department/                      # CSV -> target table
    └── ETL_Department_E2E/                  # CSV -> source table -> target table
```

## Setup

You need Python 3.10+, a Google account, and a Google Cloud project. The free
[BigQuery sandbox](https://cloud.google.com/bigquery/docs/sandbox) is enough and needs no credit card.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Install the [Google Cloud CLI](https://cloud.google.com/sdk/docs/install) and sign in once.
No passwords are stored in this project:

```bash
gcloud auth application-default login
```

## Configuration

1. Copy `config/environment.example.yaml` to `config/environment.yaml`.
2. Set `project_id` to your Google Cloud **Project ID** (shown in the Cloud console project picker;
   it is not always the same as the project name) for each environment.

```yaml
environments:
  qa:
    project_id: my-project-123456
    location: US
    dataset: employees
```

The real file is git-ignored. A value left out of the YAML falls back to the `BQ_PROJECT_ID` and
`BQ_LOCATION` environment variables, and then to your default gcloud project.

Select an environment with `--env <name>` (the default is `qa`, or the `TEST_ENV` variable if set).

Create the demo dataset and tables (this recreates only the `departments_*` demo tables):

```bash
python scripts/setup_bigquery_tables.py            # or: --env dev
```

The queries in each `data.yaml` read from the `employees` dataset (for example
`employees.departments_source_table`). If you use a different dataset name, change it in `environment.yaml`
and in the queries.

Each test folder has a `data.yaml` with everything specific to that test:

| Section                 | Purpose                                                        |
|-------------------------|----------------------------------------------------------------|
| `source_file_parameter` | CSV name, target table, join column, column renames, value maps |
| `queries`               | BigQuery SQL queries, looked up by key                         |
| `columns`               | Column lists (kept in this order), looked up by key            |

## Running the tests

Run from the project root:

```bash
pytest -v                      # default environment
pytest -v --env dev            # use the `dev` entry in config/environment.yaml
TEST_ENV=dev pytest -v         # same, via environment variable
pytest tests/ETL_Department -v
```

## Output (reports)

Both report folders are created automatically on the first run.

| Folder         | Made by       | Contains                                                                 |
|----------------|---------------|--------------------------------------------------------------------------|
| `df_report/`   | datacompy     | one report per comparison: row/column summary, rows only in each dataset, columns with unequal values, sample rows |
| `test_report/` | pytest-html   | one report per test run: every test passed/failed, with its failure message |

`df_report/` files are named after the test file (for example `test_department_e2e_phase2.html`),
and a report is written even when the comparison fails. `test_report/` files are named after
what you ran (a test file, a test folder, or `pytest_report.html` for everything).

A failed comparison prints a short summary in the console: rows only in the source, rows only in
the target, columns with unequal values, and the path of the datacompy report.

## How a comparison test works

1. The `data` fixture loads `data.yaml` into a dictionary.
2. `input_data_dict(data)` pulls out the values the test needs.
3. `CSVREADER.source_csv_creation_rename_column_name(...)` reads the CSV, renames columns, and maps `status` 1/0 to Active/Inactive.
4. `get_df_db_value(...)` runs the BigQuery query for the chosen environment and returns the listed columns.
5. `converter.compare_and_report_creation(...)` compares on the join column and writes the report to `df_report/`.
6. `converter.fail_if_mismatch(...)` fails the test with a short summary if the data differs.

## What changed from the MySQL version

| File | Change |
|---|---|
| `shared_steps/db_connection.py` | `mysql.connector` replaced by the BigQuery client. Same function names (`read_query`, `get_df_db_value`), so the tests are untouched. BigQuery integer and string types are converted to plain pandas types so they compare cleanly with the CSV. |
| `config/environment.example.yaml` | `host`/`user`/`password`/`database` replaced by `project_id`/`location`/`dataset`. Login comes from `gcloud`. |
| `sql/setup_departments_tables.sql` | MySQL `INSERT` statements replaced by BigQuery `CREATE OR REPLACE TABLE ... AS SELECT`. |
| `scripts/setup_bigquery_tables.py` | New: creates the dataset and runs the SQL. |
| `requirements.txt` | `mysql-connector-python` replaced by `google-cloud-bigquery`, `db-dtypes` and `pyarrow`. |

## Adding a new test

1. Create `tests/ETL_<name>/` with a `data.yaml`, the source CSV, and a `conftest.py` containing the same `data` fixture.
2. Write a test class that reuses `shared_steps/` and takes the `converter` fixture. Give the test file a unique name (for example `test_employee_e2e.py`), since the reports are named after it.
3. Add its `queries` and `columns` entries to its `data.yaml`.

## Troubleshooting

- **`ModuleNotFoundError: shared_steps`**: run `pytest` from the project root.
- **`Project was not passed and could not be determined`**: set `project_id` in `config/environment.yaml`.
- **`Could not automatically determine credentials`**: run `gcloud auth application-default login`.
- **`404 Not found: Dataset ... employees`**: run `python scripts/setup_bigquery_tables.py` first.
- **`403` or access errors**: use the same Google account for the login and for the project, and use the Project ID, not the project name.
- **`Unknown environment`**: the `--env` value must match a key under `environments` in `config/environment.yaml`.
- **`FileNotFoundError` for `environment.yaml`**: copy `config/environment.example.yaml` to `config/environment.yaml`.
- **No `test_report/` folder**: run `pip install pytest-html`, and keep `conftest.py` and `pytest.ini` in the project root.
- **`'PandasCompare'` missing**: run `pip install -U "datacompy>=1.3.0"`.
- **Tables disappeared**: sandbox tables expire after 60 days. Re-run the setup script.
