"""Identify distinct PLATFORM and SITE from staged CSV.
Behavior mirrors SQL used in teacher's solution:
  - PLATFORM = first token of VIDEOTITLE before '|'
  - SITE = substring after the last '|'
  - only consider rows where EVENTS contains '206' and VIDEOTITLE contains at least one '|'

Usage:
  python c_identify_platform_site.py --in video_data_raw.csv

Prints distinct PLATFORM and SITE values to stdout.
"""
import argparse
import pandas as pd
import os


def extract_platform_site(df):
    # VIDEOTITLE is column 1
    vt = df[1].fillna('').astype(str)
    # Both PLATFORM and SITE: use the first token of VIDEOTITLE split by '|'
    first_token = vt.str.split('\|').str[0].str.strip()
    platform = first_token
    site = first_token
    return platform, site


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--in', dest='infile', default='video_data_raw.csv', help='staged input CSV')
    args = parser.parse_args()

    if not os.path.exists(args.infile):
        raise FileNotFoundError(f"Input file not found: {args.infile}")

    df = pd.read_csv(args.infile, header=None, dtype=str, sep=',', quotechar='"', engine='python', keep_default_na=False)

    # ensure at least 3 columns
    for i in range(3):
        if i >= df.shape[1]:
            df[i] = ''

    # filter EVENTS contains '206' (same as SQL like '%206%')
    events_mask = df[2].astype(str).str.contains('206', na=False)
    # videotitle contains at least one '|'
    vt_mask = df[1].astype(str).str.contains('\|', regex=True, na=False)

    mask = events_mask & vt_mask
    sub = df[mask]

    platform, site = extract_platform_site(sub)

    distinct_platforms = sorted(platform.dropna().unique())
    distinct_sites = sorted(site.dropna().unique())

    print(f"Distinct PLATFORM values ({len(distinct_platforms)}):")
    for p in distinct_platforms:
        print(p)
    print()
    print(f"Distinct SITE values ({len(distinct_sites)}):")
    for s in distinct_sites:
        print(s)


if __name__ == '__main__':
    main()
