# ETL Solution — my_solution (Steps 1 → 7)

This folder contains a step-by-step Python implementation of the assignment ETL.
Each numbered subfolder implements one stage of the pipeline and includes a
small README describing usage and key details. This top-level README summarizes
the workflow, the order to run the steps, and useful verification hints.

This ETL task complies the Delta Loading Mode in practice. Besides, the task follows the SCD - type 1.

High-level pipeline order
1. 1_data_preprocessing — clean and stage the raw CSV into `video_data_raw.csv`.
2. 2_create_tables - create all necessary tables in this ETL task.
3. (Optional) 3_clean_delta_table — utilities to truncate `_DLT` tables when needed.
4. 4_wash_data — load staged CSV into `VIDEOSTART_RAW` and transform into `VIDEOSTART_DLT`.
5. 5_populate_dim_dlt — extract distinct keys/values from `VIDEOSTART_DLT` into the `_DLT` dim tables.
6. 6_insert_dim — move new values from `_DLT` dim tables into the canonical `DIM*` tables (uses sequences where required).
7. 7_append_fact — join `VIDEOSTART_DLT` to `DIM*` tables and append rows into `FACTVIDEOSTART` with correct surrogate keys.

Note: Some folders are named to match the original assignment order. Steps that
perform DDL or destructive operations (e.g., truncate) include `--dry` or
`--dry-run` options; use those first.

Per-step summary
- `1_data_preprocessing/` — Normalize and validate the input CSV. Key scripts:
	- `a_preprocess_csv.py`, `a_preprocess_csv_strict.py`, `b_data_length.py`, `c_identify_platform_site.py`.
	- Produces `video_data_raw.csv` used by subsequent steps.

- `2_create_tables/` — create all tables required (raw + delta + dim + fact) in this ETL task.
	- `create_tables.py` to create the tables.

- `3_clean_delta_table/` — Helper to truncate `_DLT` tables (useful between runs). See `truncate_dlt_tables.py`.

- `4_wash_data/` — Load raw CSV into `VIDEOSTART_RAW` and transform into `VIDEOSTART_DLT`.
	- `raw_data_into_videostart_raw.py` and `wash_data_into_dlt.py` handle loading and transformation.
	- The transformation converts DATETIME to TIMESTAMP and extracts PLATFORM/SITE/VIDEO.

- `5_populate_dim_dlt/` — Generate distinct values from `VIDEOSTART_DLT` and insert into `DIMDATE_DLT`, `DIMPLATFORM_DLT`, `DIMSITE_DLT`, `DIMVIDEO_DLT`.
	- `populate_dim_dlt.py` performs the INSERT ... SELECT DISTINCT operations.

- `6_insert_dim/` — Insert new dimension rows from `_DLT` into canon `DIM*` tables.
	- `insert_dim.py` uses sequences `DIMPLATFORM_SEQ`, `DIMSITE_SEQ`, `DIMVIDEO_SEQ` to assign surrogate keys.

- `7_append_fact/` — Append records into `FACTVIDEOSTART` by joining `VIDEOSTART_DLT` to `DIM*` tables.
	- `append_fact.py` builds the FACT records. It converts `DIMDATE.DATETIME_SKEY` to a proper TIMESTAMP before inserting to avoid epoch-misinterpretation.



Prerequisites
- Python 3.8+ (project assumes standard modern Python). The main dependency is `snowflake-connector-python` and optionally `python-dotenv` if you keep credentials in a `.env` file.
- A `.env` file or environment variables with the following keys are expected (see `my_solution/2_create_tables/README.md`):
	- SNOW_USER, SNOW_PASSWORD, SNOW_ACCOUNT, SNOW_WAREHOUSE, SNOW_DATABASE, SNOW_SCHEMA, SNOW_ROLE

Recommended run pattern (safe)
1. Run the preprocessing step and inspect `video_data_raw.csv`.
2. Use `wash_data_into_dlt.py --limit N` to preview the transformation SQL for a small sample.
3. Populate `_DLT` tables with `populate_dim_dlt.py --dry-run` then without `--dry-run`.
4. Run `insert_dim.py --dry-run` to preview inserts into DIM tables, then run for real.
5. Preview the FACT insert with `append_fact.py --dry-run` and then run it.

Verification tips
- After step 5, check `SELECT COUNT(*) FROM DIMPLATFORM_DLT` and `SELECT COUNT(*) FROM DIMPLATFORM` to confirm deltas were applied.
- After step 6, inspect `DIMDATE.DATETIME_SKEY` values to ensure they are in `YYYYMMDDHH24MI` format.
- After step 7, sample rows from `FACTVIDEOSTART` and verify the `DATETIME_SKEY` column is a timestamp (not an incorrectly interpreted integer). If you see 1976 dates, the datetime value was interpreted as an epoch number — run the FACT insert using an explicit TO_TIMESTAMP expression (the provided `append_fact.py` already does this conversion).

Notes & caveats
- Many scripts import `snowflake_connection.py` which prints a masked config and performs a connection check on import; if you prefer to avoid that side-effect, modify `snowflake_connection.py` to only expose `cfg` and not attempt a connection.
- All destructive operations (DDL or TRUNCATE) include safety `--dry` / `--dry-run` options — use them first.

If you want, I can:
- produce a small Makefile or PowerShell script that runs the pipeline end-to-end with safe checkpoints, or
- adjust scripts to avoid executing the Snowflake connection check on import.

---
Generated on 2025-08-17
By Yifan Sun (Aaron)
