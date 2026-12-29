'''
Read one Petal Metrics recording and print a summary of each file.

Usage:
    python read_recording.py path/to/Muse-1A2B_2026-01-27_15-30-45_info.json

A recording is one EEG file, up to three sensor files, and one info file:
    <device>_<time>.csv          sample_id, unix_timestamp, ms_timestamp, TP9, AF7, AF8, TP10, lsl_timestamp
    <device>_<time>_ppg.csv      sample_id, unix_timestamp, ambient, ir, red, lsl_timestamp
    <device>_<time>_acc.csv      sample_id, unix_timestamp, x, y, z, lsl_timestamp
    <device>_<time>_gyro.csv     sample_id, unix_timestamp, x, y, z, lsl_timestamp
    <device>_<time>_info.json    the files, their sample rates, and the EEG filter

The sample_id column gives the sample order. Neither timestamp column steps
backward within a file.
'''
import argparse
import csv
import json
import os

parser = argparse.ArgumentParser()
parser.add_argument('info_file', help='path to a recording info file ending in _info.json')
args = parser.parse_args()

with open(args.info_file, encoding='utf-8') as handle:
    info = json.load(handle)

print(f"Device {info['device']}, Petal Metrics {info['app_version']}")
print(f"Started {info['started_at']}, stopped {info['stopped_at']}")

eeg_filter = info['eeg_filter']
if eeg_filter['enabled']:
    print(f"EEG filter: high-pass {eeg_filter['highpass_hz']} Hz, "
          f"low-pass {eeg_filter['lowpass_hz']} Hz, notch {eeg_filter['notch_hz']} Hz")
else:
    print('EEG filter: off')

folder = os.path.dirname(os.path.abspath(args.info_file))
for entry in info['files']:
    path = os.path.join(folder, entry['file'])
    with open(path, newline='', encoding='utf-8') as handle:
        reader = csv.reader(handle)
        header = next(reader)
        rows = list(reader)
    if len(rows) < 2:
        print(f"{entry['data_type']}: {len(rows)} rows")
        continue
    # Sort by sample_id before using the timestamps.
    rows.sort(key=lambda row: int(row[0]))
    seconds = float(rows[-1][1]) - float(rows[0][1])
    rate = (len(rows) - 1) / seconds if seconds > 0 else 0.0
    print(f"{entry['data_type']}: {len(rows)} rows, {seconds:.1f} s, {rate:.1f} rows per second, "
          f"nominal {entry['sample_rate_hz']} Hz, columns {', '.join(header)}")
