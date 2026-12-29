'''
Send data in the formats Petal Metrics uses, with no headset.

Use it to try the receive scripts. The values are random, or read from a CSV
file whose first four columns hold four EEG channels.

Usage:
    python simulate_metrics.py --osc --lsl
    python simulate_metrics.py --webhook http://127.0.0.1:8765/
    python simulate_metrics.py --osc -f ../example_data.csv -t 30

Rates match a Muse headset: EEG at 256 Hz, PPG at 64 Hz, and accelerometer
and gyroscope data at 52 Hz.
'''
import argparse
import csv
import json
import random
import time
import urllib.request

parser = argparse.ArgumentParser()
parser.add_argument('--osc', action='store_true', help='send OSC to 127.0.0.1')
parser.add_argument('--osc_port', type=int, default=9000, help='OSC destination port')
parser.add_argument('--lsl', action='store_true', help='open four LSL streams')
parser.add_argument('--webhook', metavar='URL', help='POST batches of 10 samples to this URL')
parser.add_argument('-f', '--eeg_csv_path', help='CSV file to replay as EEG')
parser.add_argument('-t', '--seconds', type=float, default=0, help='stop after this many seconds')
args = parser.parse_args()
if not (args.osc or args.lsl or args.webhook):
    parser.error('choose at least one of --osc, --lsl, and --webhook')

eeg_rows = []
if args.eeg_csv_path:
    with open(args.eeg_csv_path, newline='') as handle:
        reader = csv.reader(handle)
        next(reader)
        eeg_rows = [[float(value) for value in row[:4]] for row in reader if len(row) >= 4]

osc_client = None
if args.osc:
    from pythonosc.udp_client import SimpleUDPClient
    osc_client = SimpleUDPClient('127.0.0.1', args.osc_port)

outlets = {}
if args.lsl:
    import pylsl
    for key, name, kind, channels, rate in (
        ('eeg', 'PetalMetrics_EEG', 'EEG', 4, 256.0),
        ('accelerometer', 'PetalMetrics_Accel', 'Accelerometer', 3, 52.0),
        ('gyroscope', 'PetalMetrics_Gyro', 'Gyroscope', 3, 52.0),
        ('ppg', 'PetalMetrics_PPG', 'PPG', 3, 64.0),
    ):
        stream = pylsl.StreamInfo(name, kind, channels, rate, 'float32', 'petal-metrics-simulator')
        outlets[key] = pylsl.StreamOutlet(stream)

batches = {'eeg': [], 'accelerometer': [], 'gyroscope': [], 'ppg': []}
OSC_ADDRESS = {'eeg': '/muse/eeg', 'accelerometer': '/muse/acc',
               'gyroscope': '/muse/gyro', 'ppg': '/muse/ppg'}
OSC_CHANNELS = {'eeg': ('tp9', 'af7', 'af8', 'tp10'), 'ppg': ('ambient', 'ir', 'red')}


def post(payload):
    request = urllib.request.Request(
        args.webhook, data=json.dumps(payload).encode(),
        headers={'Content-Type': 'application/json'}, method='POST')
    try:
        urllib.request.urlopen(request, timeout=2).read()
    except OSError as error:
        print(f'webhook error: {error}')


def send(sensor, values):
    now = time.time()
    if osc_client:
        osc_client.send_message(OSC_ADDRESS[sensor], values)
        for channel, value in zip(OSC_CHANNELS.get(sensor, ()), values):
            osc_client.send_message(f'{OSC_ADDRESS[sensor]}/{channel}', value)
    if sensor in outlets:
        # Petal Metrics stamps LSL samples with the LSL clock.
        outlets[sensor].push_sample(values, pylsl.local_clock())
    if args.webhook:
        batch = batches[sensor]
        batch.append({'ts': now, 'data': values})
        if len(batch) == 10:
            post({'timestamp': batch[0]['ts'], 'device_id': '',
                  'sensor_type': sensor, 'samples': batch})
            batches[sensor] = []


print('Sending. Press Ctrl+C to stop.')
start = time.perf_counter()
tick = 0
try:
    while not args.seconds or tick / 256.0 < args.seconds:
        due = start + tick / 256.0
        delay = due - time.perf_counter()
        if delay > 0:
            time.sleep(delay)
        if eeg_rows:
            eeg = eeg_rows[tick % len(eeg_rows)]
        else:
            eeg = [random.uniform(-100.0, 100.0) for _ in range(4)]
        send('eeg', eeg)
        if tick % 4 == 0:
            send('ppg', [random.uniform(1000.0, 4000.0) for _ in range(3)])
        if tick % 5 == 0:
            send('accelerometer', [random.uniform(-1.0, 1.0) for _ in range(3)])
            send('gyroscope', [random.uniform(-10.0, 10.0) for _ in range(3)])
        tick += 1
except KeyboardInterrupt:
    pass
print(f'Sent {tick} EEG samples.')
