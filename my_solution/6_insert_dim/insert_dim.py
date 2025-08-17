"""Insert data from DIM*_DLT into canonical DIM tables, using sequences where needed.

This replicates the logic in `task1/5_insert_dim.sql`:
 - insert new DATETIME keys from DIMDATE_DLT into DIMDATE
 - insert new PLATFORM values from DIMPLATFORM_DLT into DIMPLATFORM, assigning PLATFORM_SKEY via DIMPLATFORM_SEQ
 - insert new SITE values from DIMSITE_DLT into DIMSITE, assigning SITE_SKEY via DIMSITE_SEQ
 - insert new VIDEO values from DIMVIDEO_DLT into DIMVIDEO, assigning VIDEO_SKEY via DIMVIDEO_SEQ

Usage:
  python insert_dim.py [--dry-run]

Options:
  --dry-run   Print SQL that would be executed without running it.

Requirements:
 - python-dotenv (optional, for .env)
 - snowflake-connector-python

Notes:
 - Script reads Snowflake connection settings from the project's `snowflake_connection.py` `cfg`.
 - Assumes sequences `DIMPLATFORM_SEQ`, `DIMSITE_SEQ`, `DIMVIDEO_SEQ` exist (created by `create_tables.py`).
"""
from __future__ import annotations
import os
import sys
from typing import Iterable
import importlib.util

# load snowflake_connection.py for cfg (may execute its check on import)
spec = importlib.util.spec_from_file_location("snow_helper", os.path.join(os.path.dirname(__file__), '..', '..', 'snowflake_connection.py'))
snow = importlib.util.module_from_spec(spec)
spec.loader.exec_module(snow)

try:
    import snowflake.connector
except Exception as exc:
    print('snowflake-connector-python is required:', exc)
    sys.exit(2)


def statements_for_inserts() -> list:
    stmts = []
    # DATETIME: note the DDL uses DATETIME_SKEY type as VARCHAR(12) in DIMDATE
    stmts.append(
        "INSERT INTO DIMDATE (DATETIME_SKEY)\nSELECT f.DATETIME\nFROM DIMDATE_DLT f\nLEFT JOIN DIMDATE t\n  ON f.DATETIME = t.DATETIME_SKEY\nWHERE t.DATETIME_SKEY IS NULL;"
    )

    # PLATFORM: use sequence DIMPLATFORM_SEQ for PLATFORM_SKEY
    stmts.append(
        "INSERT INTO DIMPLATFORM (PLATFORM_SKEY, PLATFORM)\nSELECT DIMPLATFORM_SEQ.nextval, f.PLATFORM\nFROM DIMPLATFORM_DLT f\nLEFT JOIN DIMPLATFORM t\n  ON f.PLATFORM = t.PLATFORM\nWHERE t.PLATFORM IS NULL;"
    )

    # SITE: use DIMSITE_SEQ for SITE_SKEY
    stmts.append(
        "INSERT INTO DIMSITE (SITE_SKEY, SITE)\nSELECT DIMSITE_SEQ.nextval, f.SITE\nFROM DIMSITE_DLT f\nLEFT JOIN DIMSITE t\n  ON f.SITE = t.SITE\nWHERE t.SITE IS NULL;"
    )

    # VIDEO: use DIMVIDEO_SEQ for VIDEO_SKEY
    stmts.append(
        "INSERT INTO DIMVIDEO (VIDEO_SKEY, VIDEO)\nSELECT DIMVIDEO_SEQ.nextval, f.VIDEO\nFROM DIMVIDEO_DLT f\nLEFT JOIN DIMVIDEO t\n  ON f.VIDEO = t.VIDEO\nWHERE t.VIDEO IS NULL;"
    )

    return stmts


def run_sql(conn, stmts: Iterable[str]):
    cur = conn.cursor()
    try:
        for s in stmts:
            print('Executing SQL:')
            print(s)
            cur.execute(s)
    finally:
        cur.close()


def main():
    dry = '--dry-run' in sys.argv
    stmts = statements_for_inserts()

    if dry:
        print('Dry-run mode. The following statements would be executed:')
        for s in stmts:
            print('---')
            print(s)
        return

    conn_args = {k: v for k, v in getattr(snow, 'cfg', {}).items() if v}
    if not conn_args:
        print('No Snowflake connection config (cfg) found in snowflake_connection.py')
        sys.exit(1)
    try:
        conn = snowflake.connector.connect(**conn_args)
    except Exception as exc:
        print('Failed to connect to Snowflake with cfg:', exc)
        sys.exit(1)

    try:
        run_sql(conn, stmts)
        conn.commit()
        print('Successfully inserted new dim rows and committed.')
    except Exception as exc:
        print('Error while executing statements:', exc)
        try:
            conn.rollback()
            print('Rolled back changes.')
        except Exception:
            pass
        sys.exit(1)
    finally:
        conn.close()


if __name__ == '__main__':
    main()
