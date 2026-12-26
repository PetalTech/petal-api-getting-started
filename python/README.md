# Python Examples

Scripts written in Python 3 that receive data from Petal Metrics 1.1.0.

## Installation

Python 3. Tested with version 3.10.

```
python -m venv eeg_venv
```

Activate the environment. On Windows:

```
eeg_venv\Scripts\activate
```

On macOS and Linux:

```
source eeg_venv/bin/activate
```

Install the packages.

```
pip install -r requirements.txt
```

`python-osc` serves the OSC scripts. `pylsl` serves the LSL scripts. The webhook script and the recording reader need no packages.

## Scripts

### osc_receive.py

Prints each OSC message. Petal Metrics sends OSC to `127.0.0.1` on port `9000` by default.

```
python osc_receive.py
python osc_receive.py -a /muse/eeg
```

Git Bash on Windows rewrites an argument that starts with a slash. Use PowerShell or the Command Prompt with the `-a` option.

### lsl_receive.py

Prints each sample of one LSL stream. The default stream is `PetalMetrics_EEG`.

```
python lsl_receive.py
python lsl_receive.py -n PetalMetrics_PPG
```

### webhook_receive.py

Prints each webhook batch. Set the webhook URL in Petal Metrics to `http://127.0.0.1:8765/`.

```
python webhook_receive.py
python webhook_receive.py --samples
```

### read_recording.py

Reads a recording's info file and its CSV files. Prints the row count and the row rate of each file.

```
python read_recording.py path/to/Muse-1A2B_2026-01-27_15-30-45_info.json
```

### simulate_metrics.py

Sends random data in the formats and at the rates Petal Metrics uses. It needs no headset.

```
python simulate_metrics.py --osc --lsl
python simulate_metrics.py --webhook http://127.0.0.1:8765/
python simulate_metrics.py --osc -f ../example_data.csv -t 30
```

The formats are in the [main README](../README.md).
