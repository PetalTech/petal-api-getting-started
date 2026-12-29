'''
Receive one LSL stream from Petal Metrics and print each sample.

Usage:
    python lsl_receive.py
    python lsl_receive.py -n PetalMetrics_PPG

Streams, with the default name prefix PetalMetrics:
    PetalMetrics_EEG      4 channels: TP9, AF7, AF8, TP10    256 Hz
    PetalMetrics_Accel    3 channels: x, y, z                 52 Hz
    PetalMetrics_Gyro     3 channels: x, y, z                 52 Hz
    PetalMetrics_PPG      3 channels: ambient, ir, red        64 Hz

Each sample carries a timestamp from the LSL clock, in seconds.
'''
import argparse

import pylsl

parser = argparse.ArgumentParser()
parser.add_argument('-n', '--stream_name', default='PetalMetrics_EEG',
                    help='name of the LSL stream')
parser.add_argument('-w', '--wait', type=float, default=10.0,
                    help='seconds to wait for the stream')
args = parser.parse_args()

print(f'Looking for an LSL stream named {args.stream_name}...')
streams = pylsl.resolve_byprop('name', args.stream_name, timeout=args.wait)
if not streams:
    found = sorted(info.name() for info in pylsl.resolve_streams(wait_time=2.0))
    raise SystemExit(f'No stream named {args.stream_name}. Streams found: {found}')

info = streams[0]
print(f'Found {info.name()}: {info.channel_count()} channels at {info.nominal_srate():g} Hz')

# processing_flags=0 keeps the timestamps exactly as Petal Metrics sent them.
inlet = pylsl.StreamInlet(info, processing_flags=0)
while True:
    sample, timestamp = inlet.pull_sample()
    print(f'{timestamp:.6f}', ' '.join(f'{value:.3f}' for value in sample))
