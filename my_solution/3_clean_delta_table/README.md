# 3_clean_delta_table

This folder contains a small helper to perform the equivalent of the instructor's `2_clean_delta_table.sql` step.

What it does
- Connects to Snowflake using environment variables (see the parent `2_create_tables/README.md` for required vars).
- Finds all tables in the current schema whose name ends with `_DLT`.
- Truncates each table.

Files
- `truncate_dlt_tables.py` — Python script. Use `--dry` to list candidate tables without executing.

Usage
1. Install dependencies (if not already):

```powershell
python -m pip install -r ..\2_create_tables\requirements.txt
```

2. Create a `.env` in the `my_solution/2_create_tables/` folder (or set environment vars) with:

```
SNOW_USER=...
SNOW_PASSWORD=...
SNOW_ACCOUNT=...
SNOW_WAREHOUSE=...
SNOW_DATABASE=...
SNOW_SCHEMA=...
SNOW_ROLE=...  # optional
```

3. Run a dry run first to validate targets:

```powershell
cd my_solution\3_wash_data
python truncate_dlt_tables.py --dry
```

4. If targets look correct, run:

```powershell
python truncate_dlt_tables.py
```

Safety notes
- TRUNCATE is irreversible. Use `--dry` first and ensure you are in the intended Snowflake account/schema.
