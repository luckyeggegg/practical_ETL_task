# insert_dim

This folder contains a Python script that replicates `task1/5_insert_dim.sql`.

What it does
- Inserts new keys/values from the staging DLT dim tables into the canonical DIM tables:
  - `DIMDATE_DLT` -> `DIMDATE` (DATETIME_SKEY)
  - `DIMPLATFORM_DLT` -> `DIMPLATFORM` (PLATFORM_SKEY via `DIMPLATFORM_SEQ`)
  - `DIMSITE_DLT` -> `DIMSITE` (SITE_SKEY via `DIMSITE_SEQ`)
  - `DIMVIDEO_DLT` -> `DIMVIDEO` (VIDEO_SKEY via `DIMVIDEO_SEQ`)

Usage
1. Ensure a valid `.env` with SNOW_* credentials is available at repo root.
2. Ensure the sequences `DIMPLATFORM_SEQ`, `DIMSITE_SEQ`, and `DIMVIDEO_SEQ` exist (created by `my_solution/2_create_tables/create_tables.py`).
3. From this directory run (dry-run will only print SQL):

   python insert_dim.py --dry-run
   python insert_dim.py

Notes
- The script imports `cfg` from the repo's `snowflake_connection.py`. That file prints and attempts a connection when executed; if you prefer to avoid that, adjust `snowflake_connection.py` to only expose `cfg` without side effects or modify this script to read env vars directly.
- On error the script will attempt to rollback before exiting.
