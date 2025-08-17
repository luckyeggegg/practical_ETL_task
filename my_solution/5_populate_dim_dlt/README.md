# populate_dim_dlt

This folder contains a small Python script that replicates the behaviour of
`4_populate_dim_dlt.sql` by inserting distinct values from `VIDEOSTART_DLT` into
several DIM*_DLT tables.

Files
- `populate_dim_dlt.py`: Connects to Snowflake using the repo's
  `snowflake_connection.py` configuration and runs four INSERT ... SELECT
  statements to populate `DIMDATE_DLT`, `DIMPLATFORM_DLT`, `DIMSITE_DLT`, and
  `DIMVIDEO_DLT`.

Usage
1. Ensure a valid `.env` is present at the repo root with SNOW_* variables.
2. From this directory run:

   python populate_dim_dlt.py

Notes
- The script expects the target tables and `VIDEOSTART_DLT` to already exist.
- The script performs a commit after successfully executing all statements and
  will attempt a rollback on error.
- Requires `python-dotenv` and `snowflake-connector-python` to be installed.
