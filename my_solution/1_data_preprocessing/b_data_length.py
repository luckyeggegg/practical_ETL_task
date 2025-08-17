"""Compute max string length per column from a staged CSV (video_data_raw.csv)
Uses pandas for a concise implementation.

Usage:
  python b_data_length.py --in video_data_raw.csv --out video_data_lengths.txt

This mirrors:
  select max(length(DATETIME)), max(length(VIDEOTITLE)), max(length(EVENTS)) from videostart_raw;
"""
import argparse
import pandas as pd
import os


def compute_max_lengths_pandas(in_path):
    if not os.path.exists(in_path):
        raise FileNotFoundError(f"Input file not found: {in_path}")

    # Read with pandas. engine='python' is more tolerant with mixed quoted fields.
    df = pd.read_csv(in_path, header=None, dtype=str, sep=',', quotechar='"', engine='python', keep_default_na=False)

    # Ensure at least 3 columns (TRAILING NULLCOLS semantics)
    for i in range(3):
        if i >= df.shape[1]:
            df[i] = ''

    # Fill NaN/None with empty string and compute max lengths
    max_lens = []
    for i in range(3):
        s = df[i].fillna('').astype(str)
        max_lens.append(int(s.str.len().max()) if not s.empty else 0)
    return max_lens


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--in', dest='infile', default='video_data_raw.csv', help='staged input CSV')
    args = parser.parse_args()

    max_lens = compute_max_lengths_pandas(args.infile)
    # print results to stdout (one line per metric)
    print(f"max_length_datetime={max_lens[0]}")
    print(f"max_length_videotitle={max_lens[1]}")
    print(f"max_length_events={max_lens[2]}")


if __name__ == '__main__':
    main()
