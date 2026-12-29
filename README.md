# Petal Metrics Examples

Example scripts that receive data from Petal Metrics, the desktop application for Muse headsets.

Petal Metrics 1.1.1 sends EEG, PPG, accelerometer, and gyroscope data over OSC, LSL, and webhook. It records the same data to CSV files. Each script in this repository reads one of those outputs.

Works with the Muse 2 and Muse S. We haven't tested the Muse S Athena yet.

## Scripts

| Output | Python | Node.js |
|--------|--------|---------|
| OSC | `python/osc_receive.py` | `nodejs/osc_receive.js` |
| LSL | `python/lsl_receive.py` | |
| Webhook | `python/webhook_receive.py` | `nodejs/webhook_receive.js` |
| CSV recording | `python/read_recording.py` | |
| Simulated sender, for use with no headset | `python/simulate_metrics.py` | |

Each language folder has a README with installation and usage.

## Output Formats

### OSC

Petal Metrics sends OSC over UDP to `127.0.0.1` on port `9000` by default. Every argument is a 32-bit float.

| Address | Arguments | Messages per second |
|---------|-----------|---------------------|
| `/muse/eeg` | TP9, AF7, AF8, TP10 in microvolts | 256 |
| `/muse/eeg/tp9`, `/muse/eeg/af7`, `/muse/eeg/af8`, `/muse/eeg/tp10` | One channel value | 256 each |
| `/muse/acc` | x, y, z in g | About 52 |
| `/muse/gyro` | x, y, z in degrees per second | About 52 |
| `/muse/ppg` | ambient, ir, red | 64 |
| `/muse/ppg/ambient`, `/muse/ppg/ir`, `/muse/ppg/red` | One channel value | 64 each |

### LSL

The default stream name prefix is `PetalMetrics`. Each sample carries a timestamp from the LSL clock, in seconds.

| Stream | Channels | Nominal rate |
|--------|----------|--------------|
| `PetalMetrics_EEG` | TP9, AF7, AF8, TP10 | 256 Hz |
| `PetalMetrics_Accel` | x, y, z | 52 Hz |
| `PetalMetrics_Gyro` | x, y, z | 52 Hz |
| `PetalMetrics_PPG` | ambient, ir, red | 64 Hz |

### Webhook

Petal Metrics sends batches of samples to a URL as HTTP POST requests with a JSON body. The default batch holds 10 samples.

```json
{
  "timestamp": 1769527845.123,
  "device_id": "",
  "sensor_type": "eeg",
  "samples": [
    { "ts": 1769527845.123, "data": [-12.5, 8.3, -5.1, 15.2] },
    { "ts": 1769527845.127, "data": [-11.8, 9.1, -4.8, 14.9] }
  ]
}
```

| Field | Description |
|-------|-------------|
| `timestamp` | Unix time of the first sample in the batch, in seconds |
| `device_id` | Empty in 1.1.1 |
| `sensor_type` | `eeg`, `accelerometer`, `gyroscope`, or `ppg` |
| `samples` | A list of entries with `ts` and `data` |

### CSV Recording

A recording is one EEG file, up to three sensor files, and one info file. CSV recording requires a Standard or Advanced plan.

| File | Columns |
|------|---------|
| `<device>_<time>.csv` | `sample_id`, `unix_timestamp`, `ms_timestamp`, `TP9`, `AF7`, `AF8`, `TP10`, `lsl_timestamp` |
| `<device>_<time>_ppg.csv` | `sample_id`, `unix_timestamp`, `ambient`, `ir`, `red`, `lsl_timestamp` |
| `<device>_<time>_acc.csv` | `sample_id`, `unix_timestamp`, `x`, `y`, `z`, `lsl_timestamp` |
| `<device>_<time>_gyro.csv` | `sample_id`, `unix_timestamp`, `x`, `y`, `z`, `lsl_timestamp` |
| `<device>_<time>_info.json` | The files, their sample rates, their columns, and the EEG filter settings |

Petal Metrics spreads the samples of each Bluetooth packet evenly between the previous packet's arrival and this packet's arrival. The last sample of each packet carries the packet's arrival time. The first packet after a pause or a reconnect spreads its samples across its nominal duration. The nominal duration is the packet's sample count divided by the sample rate. `unix_timestamp` reads the computer's clock. `lsl_timestamp` reads the LSL clock and equals the timestamp the LSL outlet sends. Neither column steps backward within a file. The `sample_id` column gives the sample order.

## Running With No Headset

`python/simulate_metrics.py` sends random data in the same formats and at the same rates. It can replay `example_data.csv` as the EEG channels.

```
python simulate_metrics.py --osc --lsl --webhook http://127.0.0.1:8765/
```

## Tested

- The OSC, LSL, and webhook scripts were tested on Windows 11 with Python 3.10 and Node.js 23, against `simulate_metrics.py`.
- `read_recording.py` was tested on a recording from Petal Metrics 1.1.1.

## Documentation

- [OSC Streaming](https://docs.petal.tech/features/osc-streaming)
- [LSL Streaming](https://docs.petal.tech/features/lsl-streaming)
- [Webhook Streaming](https://docs.petal.tech/features/webhook-streaming)
- [CSV Export](https://docs.petal.tech/features/csv-export)

## License

MIT. See [LICENSE](LICENSE).
