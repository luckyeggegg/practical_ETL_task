# Create Tables (Snowflake)

This folder contains a small Python script to create the tables and sequences in Snowflake that correspond to the original `1_create_tables.sql` (Oracle/MS SQL style).

Files:
- `create_tables.py` : read connection info from `.env`, connect to Snowflake, and run DDL to create tables/sequences and seed the small lookup rows.
- `requirements.txt` : Python dependencies.

.env (place at the project root or in this folder) should contain at least these variables:

- SNOW_USER=your_snowflake_user
- SNOW_PASSWORD=your_password
- SNOW_ACCOUNT=your_account (e.g. xy12345.us-east-1)
- SNOW_WAREHOUSE=COMPUTE_WH
- SNOW_DATABASE=MY_DB
- SNOW_SCHEMA=PUBLIC
- SNOW_ROLE=ACCOUNTADMIN  # optional

Usage (PowerShell) from this directory:

```powershell
pip install -r requirements.txt
# copy credentials into a .env file under this folder (or project root)
python create_tables.py
```

Notes & Differences vs Oracle SQL:
- Oracle `VARCHAR2(n)` is mapped to `VARCHAR(n)` in Snowflake.
- Oracle `TIMESTAMP(6)` is mapped to `TIMESTAMP_NTZ`.
- Oracle triggers are not supported in Snowflake; this script creates sequences and inserts should use `SEQ.nextval` explicitly when needed. The script seeds `DIMPLATFORM` and `DIMSITE` with `-1 / 'Unknown'` as in the original.
- If you want `PLATFORM_SKEY`/`SITE_SKEY`/`VIDEO_SKEY` to auto-increment on insert, use `NEXTVAL` from the created sequences in your insert statements.

Security:
- Keep `.env` out of source control. Add it to `.gitignore` if needed.
