# 4_wash_data

## Loading staged CSV into VIDEOSTART_RAW

Before running `wash_data_into_dlt.py` you must load the staged CSV produced by the preprocessing step into the `VIDEOSTART_RAW` table.

A helper script is provided:

- `raw_data_into_videostart_raw.py` — streams `../1_data_preprocessing/video_data_raw.csv` into the `VIDEOSTART_RAW` table.

Usage example (dry-run):

```powershell
cd my_solution\4_wash_data
python raw_data_into_videostart_raw.py --in ..\1_data_preprocessing\video_data_raw.csv --limit 10
```

To actually insert (careful):

```powershell
python raw_data_into_videostart_raw.py --in ..\1_data_preprocessing\video_data_raw.csv --execute --batch-size 1000
```

Notes
- The CSV is expected to have three logical fields per row: DATETIME, VIDEOTITLE, EVENTS (no header). The loader will pad or join extra columns conservatively.
- Use `--limit` for quick testing before full load.


## WASHING and Loading VIDEOSTART_RAW's data into VIDEOSTART_DLT

This folder implements the instructor's `3_wash_data.sql` step in Python.

What it does
- Reads rows from `VIDEOSTART_RAW` and inserts into `VIDEOSTART_DLT`.
- Converts the DATETIME string into a TIMESTAMP using the same format as the SQL.
- Extracts PLATFORM, SITE, VIDEO from `VIDEOTITLE` using the same regex logic as the provided SQL.
- Filters events where `EVENTS LIKE '%206%'` and only processes rows where `VIDEOTITLE` contains a `|`.

Files
- `wash_data_into_dlt.py` — Python script. By default runs in dry-run (prints the SQL). Use `--execute` to actually perform the insert.

Usage
1. Install dependencies (if not already):

```powershell
python -m pip install -r ..\2_create_tables\requirements.txt
```

2. Ensure your `.env` (or environment variables) are set as described in `my_solution/2_create_tables/README.md`.

3. Preview generated SQL and optionally limit the preview to N rows:

```powershell
cd my_solution\4_wash_data
python wash_data_into_dlt.py --limit 10
```

4. Run the insert (dry-run prints SQL only):

```powershell
python wash_data_into_dlt.py --execute
```

