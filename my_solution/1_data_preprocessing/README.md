# Data Preprocessing
## a. first-round data check
Minimal data processing to emulate sqlldr initial screening

Files:
- a_preprocess_csv.py  : compact script that normalizes newlines, parses CSV according to `video_data.ctl`, writes passed rows to `video_data_raw.csv`, failed rows to `video_data.csv.bad`, and a simple `video_data.log`.

Usage (PowerShell):
Suppose the PWD is: "./my_solution/1_data_preprocessing/"
python a_preprocess_csv.py --control ../video_data.ctl --data ../../video_data.csv --out video_data_raw.csv --bad video_data.csv.bad --log video_data.log
(Linux / macOS / WSL / Git-Bash)
Suppose the PWD is: "./my_solution/1_data_preprocessing/"
python3 a_preprocess_csv.py --control video_data.ctl --data ../../video_data.csv --out video_data_raw.csv --bad video_data.csv.bad --log video_data.log


Notes:
- Script performs a lightweight emulation of sqlldr parsing rules from the control file: skip header, comma-delimited, optionally enclosed by quotes, trailing null cols treated as missing.
- Bad file contains original rows that failed parsing or simple validation.
- a_preprocess_csv_strict.py applies a more strict rule to filter out those BAD rows (check the number of double quote ", if the number is even, then it will be regarded as BAD since it indicates the lack of closed double quote). You can choose to apply which rule to apply in the data preprocessing stage.

## b. data_audit

Purpose: compute the maximum character length per column from the staged CSV produced by step (a). This mirrors the SQL:

```sql
select max(length(DATETIME)), max(length(VIDEOTITLE)), max(length(EVENTS)) from videostart_raw;
```


Usage (PowerShell):
```powershell
python b_data_length.py --in video_data_raw.csv
```
```Linux / macOS / WSL / Git-Bash
python3 b_data_length.py --in video_data_raw.csv
```

Notes:
- Script pads rows with missing trailing columns (TRAILING NULLCOLS semantics) before measuring lengths.
- If you used the strict prefilter, point `--in` at `video_data_raw.strict.csv` instead.

## c. Identify the type of PLATFORM and SITE

Purpose: extract distinct PLATFORM and SITE values from the staged CSV. This mirrors the teacher's SQL which splits `VIDEOTITLE` into PLATFORM (text before the first `|`) and SITE (text after the last `|`) and filters rows where `EVENTS` contains '206'.

Files:
- `c_identify_platform_site.py` : prints distinct PLATFORM and SITE values to stdout. Uses pandas and `engine='python'` for tolerant CSV parsing.

Usage (PowerShell):
```powershell
python c_identify_platform_site.py --in video_data_raw.csv
```
```Linux / macOS / WSL / Git-Bash
python3 c_identify_platform_site.py --in video_data_raw.csv
```

Notes:
- If you prefer to run the query against the strict prefiltered output, set `--in` to your strict CSV file.

