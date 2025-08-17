# append_fact

This folder contains `append_fact.py`, a script that appends rows to
`FACTVIDEOSTART` by joining `VIDEOSTART_DLT` to the dimension tables
(`DIMDATE`, `DIMPLATFORM`, `DIMSITE`, `DIMVIDEO`) and inserting the
corresponding surrogate keys. It mirrors `task1/6_append_fact.sql`.

Usage
1. Ensure a valid `.env` exists at the repo root with SNOW_* variables.
2. From this directory run:

   python append_fact.py

Options
- `--dry-run` — print the SQL statement to be executed and exit without
  connecting to the database.

Notes
- The script reads Snowflake config from `snowflake_connection.py` `cfg`.
- The target tables (`VIDEOSTART_DLT`, `DIM*`) must already exist and be
  populated appropriately.
- The script commits after successful execution and attempts rollback on error.
