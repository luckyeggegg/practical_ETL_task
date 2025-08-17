from dotenv import load_dotenv
import os
load_dotenv()
import snowflake.connector
def _clean_env_value(v: str | None) -> str | None:
  if v is None:
    return None
  v = v.strip()
  # remove inline comments like "# comment" or "; comment"
  if "#" in v:
    v = v.split("#", 1)[0].strip()
  if ";" in v:
    v = v.split(";", 1)[0].strip()
  # strip surrounding quotes
  if (v.startswith('"') and v.endswith('"')) or (v.startswith("'") and v.endswith("'")):
    v = v[1:-1]
  return v

cfg = dict(
  user=_clean_env_value(os.getenv('SNOW_USER')),
  password=_clean_env_value(os.getenv('SNOW_PASSWORD')),
  account=_clean_env_value(os.getenv('SNOW_ACCOUNT')),
  warehouse=_clean_env_value(os.getenv('SNOW_WAREHOUSE')),
  database=_clean_env_value(os.getenv('SNOW_DATABASE')),
  schema=_clean_env_value(os.getenv('SNOW_SCHEMA')),
  role=_clean_env_value(os.getenv('SNOW_ROLE')),
)

# Mask password when printing for debugging
display_cfg = cfg.copy()
if display_cfg.get('password'):
  display_cfg['password'] = '***REDACTED***'

print('Connecting with Snowflake config (masked):', display_cfg)

try:
  conn_args = {k: v for k, v in cfg.items() if v}
  con = snowflake.connector.connect(**conn_args)
  cur = con.cursor()
  cur.execute("select current_version()")
  print("Snowflake version:", cur.fetchone()[0])
  cur.close()
  con.close()
except Exception as exc:
  # If role looks wrong, show a hint
  role_val = cfg.get('role')
  if role_val and ("\"" in role_val or "#" in role_val or "'" in role_val):
    print(f"Detected suspicious SNOW_ROLE value: {role_val!r}")
    print("Hint: remove surrounding quotes and any inline comments from your .env, e.g. SNOW_ROLE=ACCOUNTADMIN")
  print('Connection failed — exception follows:')
  raise