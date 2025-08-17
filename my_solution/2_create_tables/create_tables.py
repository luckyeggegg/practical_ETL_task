"""Create tables and sequences in Snowflake based on the provided DDL mapping.
Reads connection info from environment (or .env via python-dotenv).
"""
import os
import sys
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
    # attempt to load .env if python-dotenv is available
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


def get_ddl_statements():
    # Snowflake DDL mapping from the provided Oracle/MS SQL DDL.
    # Types adjusted: VARCHAR2 -> VARCHAR, TIMESTAMP(6) -> TIMESTAMP_NTZ, NUMBER -> NUMBER
    stmts = []

    stmts.append(dedent("""
    CREATE OR REPLACE TABLE VIDEOSTART_RAW (
      DATETIME VARCHAR(30),
      VIDEOTITLE VARCHAR(200),
      EVENTS VARCHAR(150)
    );
    """))

    stmts.append(dedent("""
    CREATE OR REPLACE TABLE VIDEOSTART_DLT (
      DATETIME TIMESTAMP_NTZ NOT NULL,
      PLATFORM VARCHAR(200) NOT NULL,
      SITE VARCHAR(200) NOT NULL,
      VIDEO VARCHAR(200) NOT NULL
    );
    """))

    stmts.append(dedent("""
    CREATE OR REPLACE TABLE FACTVIDEOSTART (
      DATETIME_SKEY TIMESTAMP_NTZ NOT NULL,
      PLATFORM_SKEY NUMBER(38,0) NOT NULL,
      SITE_SKEY NUMBER(38,0) NOT NULL,
      VIDEO_SKEY NUMBER(38,0) NOT NULL,
      DB_INSERT_TIMESTAMP TIMESTAMP_NTZ NOT NULL
    );
    """))

    stmts.append(dedent("""
    CREATE OR REPLACE TABLE DIMDATE_DLT (
      DATETIME VARCHAR(12) NOT NULL,
      CONSTRAINT dimdate_dlt_pk PRIMARY KEY (DATETIME)
    );
    """))

    stmts.append(dedent("""
    CREATE OR REPLACE TABLE DIMPLATFORM_DLT (
      PLATFORM VARCHAR(200) NOT NULL,
      CONSTRAINT dimplatform_dlt_pk PRIMARY KEY (PLATFORM)
    );
    """))

    stmts.append(dedent("""
    CREATE OR REPLACE TABLE DIMSITE_DLT (
      SITE VARCHAR(200) NOT NULL,
      CONSTRAINT dimsite_dlt_pk PRIMARY KEY (SITE)
    );
    """))

    stmts.append(dedent("""
    CREATE OR REPLACE TABLE DIMVIDEO_DLT (
      VIDEO VARCHAR(200) NOT NULL,
      CONSTRAINT dimvideo_dlt_pk PRIMARY KEY (VIDEO)
    );
    """))

    stmts.append(dedent("""
    CREATE OR REPLACE TABLE DIMDATE (
      DATETIME_SKEY VARCHAR(12) NOT NULL,
      CONSTRAINT dimdate_pk PRIMARY KEY (DATETIME_SKEY)
    );
    """))

    stmts.append(dedent("""
    CREATE OR REPLACE TABLE DIMPLATFORM (
      PLATFORM_SKEY NUMBER NOT NULL,
      PLATFORM VARCHAR(200) NOT NULL,
      CONSTRAINT dimplatform_pk PRIMARY KEY (PLATFORM_SKEY)
    );
    """))

    stmts.append(dedent("""
    CREATE OR REPLACE TABLE DIMSITE (
      SITE_SKEY NUMBER NOT NULL,
      SITE VARCHAR(200) NOT NULL,
      CONSTRAINT dimsite_pk PRIMARY KEY (SITE_SKEY)
    );
    """))

    stmts.append(dedent("""
    CREATE OR REPLACE TABLE DIMVIDEO (
      VIDEO_SKEY NUMBER NOT NULL,
      VIDEO VARCHAR(200) NOT NULL,
      CONSTRAINT dimvideo_pk PRIMARY KEY (VIDEO_SKEY)
    );
    """))

    # sequences
    stmts.append("CREATE OR REPLACE SEQUENCE DIMPLATFORM_SEQ START = 1;")
    stmts.append("CREATE OR REPLACE SEQUENCE DIMSITE_SEQ START = 1;")
    stmts.append("CREATE OR REPLACE SEQUENCE DIMVIDEO_SEQ START = 1;")

    # seed initial rows (use -1 as in original)
    # Snowflake doesn't support Postgres-style ON CONFLICT; use INSERT ... SELECT ... WHERE NOT EXISTS
    stmts.append(dedent("""
    INSERT INTO DIMPLATFORM (PLATFORM_SKEY, PLATFORM)
    SELECT -1, 'Unknown'
    WHERE NOT EXISTS (SELECT 1 FROM DIMPLATFORM WHERE PLATFORM_SKEY = -1);
    """))
    stmts.append(dedent("""
    INSERT INTO DIMSITE (SITE_SKEY, SITE)
    SELECT -1, 'Unknown'
    WHERE NOT EXISTS (SELECT 1 FROM DIMSITE WHERE SITE_SKEY = -1);
    """))

    return stmts


def run_create(cfg):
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
        print('Running DDL statements...')
        for s in get_ddl_statements():
            print('---')
            print(s)
            cur.execute(s)
        print('Done creating objects in Snowflake.')
    finally:
        cur.close()
        conn.close()


if __name__ == '__main__':
    cfg = load_env()
    run_create(cfg)
