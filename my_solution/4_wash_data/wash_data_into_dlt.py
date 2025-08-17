"""Load cleaned rows from VIDEOSTART_RAW into VIDEOSTART_DLT using the instructor's SQL logic.

Behavior:
- Convert DATETIME string to TIMESTAMP using the same format as the SQL: YYYY-MM-DD"T"HH24:MI:SS.FF3"Z".
- Extract PLATFORM, SITE, VIDEO from VIDEOTITLE using the same regex logic.
- Filter rows where EVENTS like '%206%' and there is at least one '|' in VIDEOTITLE.

By default the script runs in dry-run (prints the equivalent INSERT ... SELECT SQL). Use --execute to actually run against Snowflake.

Usage:
  python wash_data_into_dlt.py         # prints SQL and candidate row count
  python wash_data_into_dlt.py --execute  # runs the INSERT into VIDEOSTART_DLT

Safety: Prefer doing a dry-run first. The script supports a --limit N to preview a sample count.
"""

from __future__ import annotations
import os
import sys
from textwrap import dedent
from typing import Optional

try:
    from dotenv import load_dotenv
except Exception:
    load_dotenv = None

try:
    import snowflake.connector
except Exception:
    snowflake = None


def load_env():
    if load_dotenv:
        load_dotenv()
    cfg = {
        'user': os.getenv('SNOW_USER'),
        'password': os.getenv('SNOW_PASSWORD'),
        'account': os.getenv('SNOW_ACCOUNT'),
        'warehouse': os.getenv('SNOW_WAREHOUSE'),
        'database': os.getenv('SNOW_DATABASE'),
        'schema': os.getenv('SNOW_SCHEMA'),
        'role': os.getenv('SNOW_ROLE')
    }
    missing = [k for k, v in cfg.items() if k in ('user','password','account','warehouse','database','schema') and not v]
    if missing:
        raise RuntimeError(f"Missing Snowflake connection environment variables: {missing}")
    return cfg


def get_sql(limit: Optional[int] = None) -> str:
    # reproduces the instructor SQL but adapted for Snowflake's TO_TIMESTAMP function
    # Snowflake TO_TIMESTAMP has different format tokens; use TO_TIMESTAMP( string, 'YYYY-MM-DD"T"HH24:MI:SS.FF3"Z"') works
    # extract first token and remove surrounding double quotes, then evaluate
    base = dedent("""
        INSERT INTO VIDEOSTART_DLT (DATETIME, PLATFORM, SITE, VIDEO)
        SELECT
                TO_TIMESTAMP(DATETIME,'YYYY-MM-DD"T"HH24:MI:SS.FF3"Z"') as DATETIME,
                -- use SPLIT_PART to get first token (before first '|') and normalize
                CASE
                    WHEN REPLACE(UPPER(TRIM(SPLIT_PART(VIDEOTITLE, '|', 1))), '"', '') LIKE '%IPHONE%' THEN REPLACE(TRIM(SPLIT_PART(VIDEOTITLE, '|', 1)), '"', '')
                    WHEN REPLACE(UPPER(TRIM(SPLIT_PART(VIDEOTITLE, '|', 1))), '"', '') LIKE '%ANDROID%' THEN REPLACE(TRIM(SPLIT_PART(VIDEOTITLE, '|', 1)), '"', '')
                    WHEN REPLACE(UPPER(TRIM(SPLIT_PART(VIDEOTITLE, '|', 1))), '"', '') LIKE '%IPAD%' THEN REPLACE(TRIM(SPLIT_PART(VIDEOTITLE, '|', 1)), '"', '')
                    WHEN REPLACE(UPPER(TRIM(SPLIT_PART(VIDEOTITLE, '|', 1))), '"', '') LIKE '%APP%' THEN REPLACE(TRIM(SPLIT_PART(VIDEOTITLE, '|', 1)), '"', '')
                    WHEN REPLACE(UPPER(TRIM(SPLIT_PART(VIDEOTITLE, '|', 1))), '"', '') LIKE '%WEB%' THEN REPLACE(TRIM(SPLIT_PART(VIDEOTITLE, '|', 1)), '"', '')
                    WHEN REPLACE(UPPER(TRIM(SPLIT_PART(VIDEOTITLE, '|', 1))), '"', '') LIKE '%NEWS%' THEN 'Desktop'
                    ELSE 'Unknown'
                END as PLATFORM,
                CASE WHEN REPLACE(UPPER(TRIM(SPLIT_PART(VIDEOTITLE, '|', 1))), '"', '') LIKE '%NEWS%' THEN 'News' ELSE 'Unknown' END as SITE,
                SPLIT_PART(VIDEOTITLE, '|', ARRAY_SIZE(SPLIT(VIDEOTITLE, '|'))) as VIDEO
    FROM VIDEOSTART_RAW
    WHERE EVENTS LIKE '%206%'
      AND REGEXP_COUNT(VIDEOTITLE, '\\|') != 0
    """)
    if limit:
        base += f"LIMIT {int(limit)}\n"
    return base


def run(cfg, execute: bool = False, limit: Optional[int] = None):
    sql = get_sql(limit=limit)
    print('Generated SQL:')
    print('---')
    print(sql)
    if not execute:
        print('\nDry-run mode: not executing. Use --execute to run the INSERT.')
        return
    if not snowflake:
        raise RuntimeError('snowflake-connector-python is not installed. Install requirements from 2_create_tables/requirements.txt')
    conn = snowflake.connector.connect(
        user=cfg['user'],
        password=cfg['password'],
        account=cfg['account'],
        warehouse=cfg['warehouse'],
        database=cfg['database'],
        schema=cfg['schema'],
        role=cfg.get('role')
    )
    cur = conn.cursor()
    try:
        print('Executing insert into VIDEOSTART_DLT...')
        cur.execute(sql)
        print('Rows inserted (per Snowflake, rowcount may be -1 for some drivers):', cur.rowcount)
        conn.commit()
    finally:
        cur.close()
        conn.close()


if __name__ == '__main__':
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument('--execute', action='store_true', help='Execute the INSERT into VIDEOSTART_DLT')
    p.add_argument('--limit', type=int, default=None, help='Add a LIMIT clause to the SELECT for preview')
    args = p.parse_args()
    cfg = load_env()
    run(cfg, execute=args.execute, limit=args.limit)
