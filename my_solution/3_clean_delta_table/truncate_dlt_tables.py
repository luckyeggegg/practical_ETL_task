"""Truncate all tables in the current schema that end with _DLT.

Reads Snowflake connection info from environment (.env via python-dotenv) and then
lists tables in the active schema whose names end with '_DLT', and issues TRUNCATE
commands for each.

Usage:
  python truncate_dlt_tables.py        # runs in live mode (will execute truncates)
  python truncate_dlt_tables.py --dry  # list candidate tables but do not execute

Be careful: TRUNCATE is irreversible. Use --dry first to inspect targets.
"""

from __future__ import annotations
import os
import sys
from textwrap import dedent
from typing import Iterable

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


def list_dlt_tables(cur) -> Iterable[str]:
    # Use INFORMATION_SCHEMA.TABLES to list tables in current database/schema
    cur.execute("SELECT table_name FROM information_schema.tables WHERE table_schema = current_schema() AND table_type = 'BASE TABLE'")
    for (name,) in cur.fetchall():
        if name.upper().endswith('_DLT'):
            yield name


def run_truncate(cfg, dry_run: bool = False):
    if not snowflake:
        raise RuntimeError("snowflake-connector-python is not installed. Install the packages in requirements.txt")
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
        tables = list(list_dlt_tables(cur))
        if not tables:
            print('No _DLT tables found in current schema.')
            return
        print('Found _DLT tables:')
        for t in tables:
            print(' -', t)
        if dry_run:
            print('\nDry run mode; no TRUNCATE statements executed.')
            return
        print('\nTruncating tables...')
        for t in tables:
            sql = f"TRUNCATE TABLE {t};"
            print('Executing:', sql)
            cur.execute(sql)
        print('Truncate completed.')
    finally:
        cur.close()
        conn.close()


if __name__ == '__main__':
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument('--dry', action='store_true', help='List candidate tables but do not execute')
    args = p.parse_args()
    cfg = load_env()
    run_truncate(cfg, dry_run=args.dry)
