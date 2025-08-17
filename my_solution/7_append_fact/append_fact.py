"""Append rows to FACTVIDEOSTART by joining VIDEOSTART_DLT to DIM tables.

This script implements the logic in `task1/6_append_fact.sql`:

INSERT INTO FACTVIDEOSTART
SELECT DD.DATETIME_SKEY, DP.PLATFORM_SKEY, DS.SITE_SKEY, DV.VIDEO_SKEY, SYSTIMESTAMP FROM VIDEOSTART_DLT VSD
LEFT JOIN DIMDATE DD ON TO_CHAR(VSD.DATETIME,'YYYYMMDDHH24MI') = DD.DATETIME_SKEY
LEFT JOIN DIMPLATFORM DP ON VSD.PLATFORM = DP.PLATFORM
LEFT JOIN DIMSITE DS ON VSD.SITE = DS.SITE
LEFT JOIN DIMVIDEO DV ON VSD.VIDEO = DV.VIDEO;

Usage:
  python append_fact.py [--dry-run]

Options:
  --dry-run   Print SQL that would be executed without running it.

Requirements:
  - python-dotenv (optional)
  - snowflake-connector-python

The script follows the project's pattern and reads connection `cfg` from
`snowflake_connection.py` (importing it will execute its connection check). If you
prefer not to execute that check on import, modify `snowflake_connection.py` to
only expose `cfg`.
"""
from __future__ import annotations
import os
import sys
import importlib.util
from typing import Iterable

# load snowflake_connection.py for cfg
spec = importlib.util.spec_from_file_location("snow_helper", os.path.join(os.path.dirname(__file__), '..', '..', 'snowflake_connection.py'))
snow = importlib.util.module_from_spec(spec)
spec.loader.exec_module(snow)

try:
    import snowflake.connector
except Exception as exc:
    print('snowflake-connector-python is required:', exc)
    sys.exit(2)


def statement() -> str:
    return (
        "INSERT INTO FACTVIDEOSTART\n"
        "SELECT TO_TIMESTAMP_NTZ(TO_VARCHAR(DD.DATETIME_SKEY),'YYYYMMDDHH24MI') AS DATETIME_SKEY, DP.PLATFORM_SKEY, DS.SITE_SKEY, DV.VIDEO_SKEY, CURRENT_TIMESTAMP()\n"
        "FROM VIDEOSTART_DLT VSD\n"
        "LEFT JOIN DIMDATE DD ON TO_CHAR(VSD.DATETIME,'YYYYMMDDHH24MI') = DD.DATETIME_SKEY\n"
        "LEFT JOIN DIMPLATFORM DP ON VSD.PLATFORM = DP.PLATFORM\n"
        "LEFT JOIN DIMSITE DS ON VSD.SITE = DS.SITE\n"
        "LEFT JOIN DIMVIDEO DV ON VSD.VIDEO = DV.VIDEO;"
    )


def run_sql(conn, stmts: Iterable[str]):
    cur = conn.cursor()
    try:
        for s in stmts:
            print('Executing:')
            print(s)
            cur.execute(s)
    finally:
        cur.close()


def main():
    dry = '--dry-run' in sys.argv
    s = statement()
    if dry:
        print('Dry-run mode. The following statement would be executed:')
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
        run_sql(conn, [s])
        conn.commit()
        print('Successfully appended fact rows and committed.')
    except Exception as exc:
        print('Error while executing statement:', exc)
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
