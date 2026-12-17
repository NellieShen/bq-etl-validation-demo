-- Demo data for the department ETL tests (BigQuery SQL).
-- Safe to re-run: it recreates only the demo tables below.
-- Run it with:  python scripts/setup_bigquery_tables.py
-- It uses CREATE OR REPLACE TABLE ... AS SELECT (DDL) instead of INSERT, so it also works in the
-- free BigQuery sandbox. Table names are unqualified; the script supplies the default dataset.

-- 1. Simple target table (used by tests/ETL_Department): the CSV rows, loaded correctly.
-- The CSV holds raw status codes (1 = Active, 0 = Inactive); this table holds the converted labels,
-- which is what the test expects after it applies the value_maps from data.yaml.
CREATE OR REPLACE TABLE departments_simple_target AS
SELECT * FROM UNNEST([
  STRUCT('d001' AS dept_no, 'Marketing' AS dept_name, 'Active' AS status),
  STRUCT('d002', 'Finance1', 'Inactive'),
  STRUCT('d003', 'Human Resources', 'Inactive'),
  STRUCT('d004', 'Production1', 'Active'),
  STRUCT('d005', 'Development', 'Active'),
  STRUCT('d006', 'Quality Management', 'Inactive'),
  STRUCT('d007', 'Sales', 'Active'),
  STRUCT('d008', 'Research', 'Active'),
  STRUCT('d009', 'Customer Service', 'Active')
]);

-- 2. Source table (used by tests/ETL_Department_E2E): raw integer status codes (0 = Inactive, 1 = Active)
CREATE OR REPLACE TABLE departments_source_table AS
SELECT * FROM UNNEST([
  STRUCT('d001' AS dept_no, 'Marketing' AS dept_name, 1 AS status),
  STRUCT('d002', 'Finance1', 0),
  STRUCT('d003', 'Human Resources', 0),
  STRUCT('d004', 'Production1', 1),
  STRUCT('d005', 'Development', 1),
  STRUCT('d006', 'Quality Management', 0),
  STRUCT('d007', 'Sales', 1),
  STRUCT('d008', 'Research', 1),
  STRUCT('d009', 'Customer Service', 1)
]);

-- 3. Target table (used by tests/ETL_Department_E2E). BigQuery does not enforce primary keys,
-- so duplicate keys can be loaded. The seed data contains deliberate defects for the tests to find:
--   d001 status is 'Unknown' (source is 1 = Active)
--   d002 dept_name is 'Finance' (source is 'Finance1')
--   d004 dept_name is 'Production' (source is 'Production1')
--   d007 appears twice (duplicate key)
--   d008 is missing (row dropped)
CREATE OR REPLACE TABLE departments_target_table AS
SELECT * FROM UNNEST([
  STRUCT('d001' AS dept_no, 'Marketing' AS dept_name, 'Unknown' AS status),
  STRUCT('d002', 'Finance', 'Inactive'),
  STRUCT('d003', 'Human Resources', 'Inactive'),
  STRUCT('d004', 'Production', 'Active'),
  STRUCT('d005', 'Development', 'Active'),
  STRUCT('d006', 'Quality Management', 'Inactive'),
  STRUCT('d007', 'Sales', 'Active'),
  STRUCT('d009', 'Customer Service', 'Active'),
  STRUCT('d007', 'Sales', 'Active')
]);
