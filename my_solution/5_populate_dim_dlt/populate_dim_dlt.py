"""Populate DIM*_DLT tables from VIDEOSTART_DLT.

This mirrors the SQL in `4_populate_dim_dlt.sql` by running the equivalent
INSERT ... SELECT DISTINCT queries using the existing `snowflake_connection.py`
for connection configuration.

Behavior:
 - Inserts distinct datetime (formatted YYYYMMDDHH24MI) into DIMDATE_DLT
 - Inserts distinct PLATFORM into DIMPLATFORM_DLT
 - Inserts distinct SITE into DIMSITE_DLT
 - Inserts distinct VIDEO into DIMVIDEO_DLT
 - Commits once all inserts succeed

Usage (from this folder):
  python populate_dim_dlt.py

Requirements: python-dotenv, snowflake-connector-python

"""
from __future__ import annotations
import sys
import os
from textwrap import dedent
from typing import Iterable

# Reuse the project's Snowflake connection helper which prints masked config
# and exposes a connection attempt. We import it as a module to access `cfg`.
# The helper currently closes the connection after checking version, so we'll
# re-create a connection inside this script using the same cfg values.

import importlib.util

# Load cfg from snowflake_connection.py without re-executing its connection logic
spec = importlib.util.spec_from_file_location("snow_helper", os.path.join(os.path.dirname(__file__), '..', '..', 'snowflake_connection.py'))
snow = importlib.util.module_from_spec(spec)
spec.loader.exec_module(snow)  # executes file; it will print and attempt a connection

# Now build a connection using the same cfg dict
try:
    import snowflake.connector
except Exception as exc:
    print('snowflake-connector-python is required:', exc)
    sys.exit(2)


def run_sql_statements(conn, stmts: Iterable[str]):
    cur = conn.cursor()
    try:
        for s in stmts:
            print('Executing:', s.strip().replace('\n', ' '))
            cur.execute(s)
    finally:
        cur.close()


def main():
    conn_args = {k: v for k, v in getattr(snow, 'cfg', {}).items() if v}
    if not conn_args:
        print('No Snowflake connection config (cfg) found in snowflake_connection.py')
        sys.exit(1)
    try:
        conn = snowflake.connector.connect(**conn_args)
    except Exception as exc:
        print('Failed to connect to Snowflake with cfg:', exc)
        sys.exit(1)

    stmts = []
    
    # DIMDATE_DLT: use TO_CHAR(DATETIME,'YYYYMMDDHH24MI') and group by/order by
    stmts.append(dedent("""
    INSERT INTO DIMDATE_DLT (DATETIME)
    SELECT TO_CHAR(DATETIME,'YYYYMMDDHH24MI') FROM VIDEOSTART_DLT
    GROUP BY TO_CHAR(DATETIME,'YYYYMMDDHH24MI')
    ORDER BY TO_CHAR(DATETIME,'YYYYMMDDHH24MI');
    """))

    # DIMPLATFORM_DLT: use PLATFORM and group by/order by
    stmts.append(dedent("""
    INSERT INTO DIMPLATFORM_DLT (PLATFORM)
    SELECT PLATFORM FROM VIDEOSTART_DLT
    GROUP BY PLATFORM
    ORDER BY PLATFORM;
    """))

    # DIMSITE_DLT: use SITE and group by/order by
    stmts.append(dedent("""
    INSERT INTO DIMSITE_DLT (SITE)
    SELECT SITE FROM VIDEOSTART_DLT
    GROUP BY SITE
    ORDER BY SITE;
    """))

    # DIMVIDEO_DLT: use VIDEO and group by/order by
    stmts.append(dedent("""
    INSERT INTO DIMVIDEO_DLT (VIDEO)
    SELECT VIDEO FROM VIDEOSTART_DLT
    GROUP BY VIDEO
    ORDER BY VIDEO;
    """))
    
    try:
        run_sql_statements(conn, stmts)
        conn.commit()
        print('Successfully populated DIM*_DLT tables and committed.')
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
