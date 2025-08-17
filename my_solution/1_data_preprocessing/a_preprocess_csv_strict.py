"""Strict-mode CSV prefiltering script
- Same behavior as preprocess_csv.py but marks physical lines with unbalanced double-quotes as bad (to mimic sqlldr's "no terminator found" behavior)
- Writes original physical bad lines for quote-unbalanced reasons; other bads use parsed output like before.
"""
import argparse
import csv
import os
import re
from datetime import datetime
from io import StringIO


def dos2unix_bytes(data: bytes) -> bytes:
    return data.replace(b'\r\n', b'\n').replace(b'\r', b'\n')


def parse_control_skip(control_path: str) -> int:
    skip = 0
    try:
        with open(control_path, 'r', encoding='utf-8') as f:
            for line in f:
                m = re.search(r'OPTIONS\s*\(skip=(\d+)\)', line, re.IGNORECASE)
                if m:
                    skip = int(m.group(1))
                    break
    except Exception:
        pass
    return skip


def process(data_path: str, control_path: str, out_path: str, bad_path: str, log_path: str):
    skip = parse_control_skip(control_path)

    # normalize newlines
    with open(data_path, 'rb') as f:
        raw = f.read()
    raw = dos2unix_bytes(raw)
    tmp = data_path + '.norm'
    with open(tmp, 'wb') as f:
        f.write(raw)

    total = loaded = bad = 0
    start = datetime.utcnow()

    with open(tmp, 'r', encoding='utf-8', newline='') as infile, \
         open(out_path, 'w', encoding='utf-8', newline='') as outfile, \
         open(bad_path, 'w', encoding='utf-8', newline='') as badfile:

        reader_writer = csv.writer(outfile, delimiter=',', quotechar='"', quoting=csv.QUOTE_MINIMAL)
        bad_writer = csv.writer(badfile, delimiter=',', quotechar='"', quoting=csv.QUOTE_MINIMAL)

        for i, raw_line in enumerate(infile):
            if i < skip:
                continue
            total += 1

            # Strict check: if physical line has unbalanced double-quotes, treat the raw physical line as bad
            if raw_line.count('"') % 2 != 0:
                # write original physical line to bad exactly as-is
                try:
                    badfile.write(raw_line)
                except Exception:
                    # fallback: write escaped version
                    badfile.write(raw_line.replace('\n', '\\n'))
                bad += 1
                continue

            # parse the single physical line using csv.reader
            try:
                parsed = next(csv.reader([raw_line], delimiter=',', quotechar='"'))
            except Exception:
                # parsing failed for this physical line -> write raw physical line to bad
                try:
                    badfile.write(raw_line)
                except Exception:
                    badfile.write(raw_line.replace('\n', '\\n'))
                bad += 1
                continue

            row = parsed
            # TRAILING NULLCOLS behavior: accept rows with <= 3 columns, pad with ''
            if len(row) < 3:
                row = row + [''] * (3 - len(row))
            # if more than 3, likely malformed (unquoted comma) -> bad (write parsed form)
            if len(row) > 3:
                bad_writer.writerow(row)
                bad += 1
                continue
            # basic encoding/content check: ensure at least one digit in events
            events = row[2]
            if not re.search(r'\d', events or ''):
                bad_writer.writerow(row)
                bad += 1
                continue
            # passed
            reader_writer.writerow(row)
            loaded += 1

    end = datetime.utcnow()
    with open(log_path, 'w', encoding='utf-8') as lg:
        lg.write('SQL*Loader emulation strict-mode log\n')
        lg.write(f'Start time: {start.isoformat()}\n')
        lg.write(f'End time: {end.isoformat()}\n')
        lg.write(f'Total rows read: {total}\n')
        lg.write(f'Rows loaded: {loaded}\n')
        lg.write(f'Rows bad: {bad}\n')

    try:
        os.remove(tmp)
    except Exception:
        pass
    print(f'Finished. total={total} loaded={loaded} bad={bad}. output={out_path} bad={bad_path} log={log_path}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--control', required=True)
    parser.add_argument('--data', required=True)
    parser.add_argument('--out', required=True)
    parser.add_argument('--bad', required=True)
    parser.add_argument('--log', required=True)
    args = parser.parse_args()
    process(args.data, args.control, args.out, args.bad, args.log)
