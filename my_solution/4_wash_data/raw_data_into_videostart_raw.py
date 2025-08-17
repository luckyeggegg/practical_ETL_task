"""Load staged CSV (video_data_raw.csv) into the VIDEOSTART_RAW table.

This script streams the CSV and performs batched INSERTs into Snowflake.
Defaults:
 - input CSV: ../1_data_preprocessing/video_data_raw.csv
 - batch size: 500
 - dry-run: prints summary and a sample but does not write

Usage:
  python raw_data_into_videostart_raw.py --dry
  python raw_data_into_videostart_raw.py --execute --batch-size 1000

Assumptions:
 - The staged CSV was produced by `my_solution/1_data_preprocessing/a_preprocess_csv.py` and has three logical columns: DATETIME, VIDEOTITLE, EVENTS (no header).
 - If the CSV filename differs from the default, pass `--in` to specify the path.
"""

from __future__ import annotations
import os
import sys
import csv
from typing import Optional, Iterable
from textwrap import dedent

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


def stream_rows(path: str, limit: Optional[int] = None) -> Iterable[tuple]:
    """Yield tuples (DATETIME, VIDEOTITLE, EVENTS) from CSV.
    """
    with open(path, 'r', encoding='utf-8', newline='') as f:
        reader = csv.reader(f, delimiter=',', quotechar='"')
        for i, row in enumerate(reader):
            if limit and i >= limit:
                break
            # pad missing columns
            if len(row) < 3:
                row = row + [''] * (3 - len(row))
            elif len(row) > 3:
                # join extras into the last column
                row = [row[0], row[1], ','.join(row[2:])]
            # apply filter: only rows where EVENTS like '%206%' and VIDEOTITLE contains '|'
            events = row[2] or ''
            videotitle = row[1] or ''
            if '206' in events and '|' in videotitle:
                yield (row[0], row[1], row[2])


def run(cfg, infile: str, execute: bool = False, batch_size: int = 10000, limit: Optional[int] = None):
    print(f'Input CSV: {infile}')
    print(f'Batch size: {batch_size}  execute={execute}  limit={limit}')
    rows = stream_rows(infile, limit=limit)

    if not execute:
        # dry-run: count rows and show a small sample
        sample = []
        cnt = 0
        for r in rows:
            if len(sample) < 5:
                sample.append(r)
            cnt += 1
        print('Dry-run: discovered rows =', cnt)
        if sample:
            print('Sample rows:')
            for s in sample:
                print('  ', s)
        return

    if not snowflake:
        raise RuntimeError('snowflake-connector-python is not installed. Install requirements from my_solution/2_create_tables/requirements.txt')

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
        insert_sql = 'INSERT INTO VIDEOSTART_RAW (DATETIME, VIDEOTITLE, EVENTS) VALUES (%s, %s, %s)'
        batch = []
        total = 0
        for r in stream_rows(infile, limit=limit):
            batch.append(r)
            if len(batch) >= batch_size:
                cur.executemany(insert_sql, batch)
                conn.commit()
                total += len(batch)
                print(f'Inserted {total} rows...')
                batch = []
        if batch:
            cur.executemany(insert_sql, batch)
            conn.commit()
            total += len(batch)
            print(f'Inserted {total} rows (final).')
        print('Done.')
    finally:
        cur.close()
        conn.close()


if __name__ == '__main__':
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument('--in', dest='infile', default='../1_data_preprocessing/video_data_raw.csv', help='staged input CSV path')
    p.add_argument('--batch-size', type=int, default=10000)
    p.add_argument('--limit', type=int, default=None, help='limit rows for preview or small test')
    p.add_argument('--execute', action='store_true', help='perform inserts; otherwise dry-run')
    args = p.parse_args()
    cfg = load_env()
    run(cfg, infile=args.infile, execute=args.execute, batch_size=args.batch_size, limit=args.limit)
