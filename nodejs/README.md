# Node.js Examples

Scripts written for Node.js that receive data from Petal Metrics 1.1.1.

## Installation

Node.js. Tested with version 23. The scripts need no packages.

## Scripts

### osc_receive.js

Prints each OSC message. Petal Metrics sends OSC to `127.0.0.1` on port `9000` by default.

```
node osc_receive.js
node osc_receive.js --address /muse/eeg
```

Git Bash on Windows rewrites an argument that starts with a slash. Use PowerShell or the Command Prompt with the `--address` option.

### webhook_receive.js

Prints each webhook batch. Set the webhook URL in Petal Metrics to `http://127.0.0.1:8765/`.

```
node webhook_receive.js
node webhook_receive.js --samples
```

## LSL

The LSL example is in the [Python folder](../python/README.md).

The formats are in the [main README](../README.md).
