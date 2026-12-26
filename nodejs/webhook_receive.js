/*
 * Receive the webhook output of Petal Metrics and print each batch.
 *
 * Usage:
 *   node webhook_receive.js
 *   node webhook_receive.js --port 8765 --samples
 *
 * Set the webhook URL in Petal Metrics to http://127.0.0.1:8765/
 *
 * Petal Metrics sends each batch as an HTTP POST with a JSON body:
 *   {
 *     "timestamp": 1769527845.123,
 *     "device_id": "",
 *     "sensor_type": "eeg",
 *     "samples": [
 *       {"ts": 1769527845.123, "data": [-12.5, 8.3, -5.1, 15.2]},
 *       {"ts": 1769527845.127, "data": [-11.8, 9.1, -4.8, 14.9]}
 *     ]
 *   }
 *
 * sensor_type is eeg, accelerometer, gyroscope, or ppg. Times are Unix seconds.
 * The default batch holds 10 samples. A reply with a 2xx status marks a batch
 * as delivered.
 *
 * This script needs no packages.
 */
const http = require('http');

function option(name, fallback) {
  const index = process.argv.indexOf(`--${name}`);
  return index > -1 ? process.argv[index + 1] : fallback;
}

const ip = option('ip', '127.0.0.1');
const port = Number(option('port', 8765));
const printSamples = process.argv.includes('--samples');

const server = http.createServer((request, response) => {
  if (request.method !== 'POST') {
    response.writeHead(405).end();
    return;
  }
  const chunks = [];
  request.on('data', (chunk) => chunks.push(chunk));
  request.on('end', () => {
    response.writeHead(200, { 'Content-Length': 0 }).end();
    let batch;
    try {
      batch = JSON.parse(Buffer.concat(chunks).toString('utf8'));
    } catch (error) {
      console.log('Received a body that is not JSON');
      return;
    }
    const samples = batch.samples || [];
    console.log(`${batch.sensor_type}: ${samples.length} samples, first ts ${batch.timestamp}`);
    if (printSamples) {
      for (const sample of samples) console.log('   ', sample.ts, sample.data);
    }
  });
});

server.listen(port, ip, () => {
  console.log(`Listening for webhook batches on http://${ip}:${port}/`);
});
