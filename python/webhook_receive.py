'''
Receive the webhook output of Petal Metrics and print each batch.

Usage:
    python webhook_receive.py
    python webhook_receive.py -p 8765 --samples

Set the webhook URL in Petal Metrics to http://127.0.0.1:8765/

Petal Metrics sends each batch as an HTTP POST with a JSON body:
    {
      "timestamp": 1769527845.123,
      "device_id": "",
      "sensor_type": "eeg",
      "samples": [
        {"ts": 1769527845.123, "data": [-12.5, 8.3, -5.1, 15.2]},
        {"ts": 1769527845.127, "data": [-11.8, 9.1, -4.8, 14.9]}
      ]
    }

sensor_type is eeg, accelerometer, gyroscope, or ppg. Times are Unix seconds.
The default batch holds 10 samples. A reply with a 2xx status marks a batch
as delivered.
'''
import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

parser = argparse.ArgumentParser()
parser.add_argument('-i', '--ip', default='127.0.0.1', help='address to listen on')
parser.add_argument('-p', '--port', type=int, default=8765, help='TCP port to listen on')
parser.add_argument('--samples', action='store_true', help='print every sample in each batch')
args = parser.parse_args()


class Handler(BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'

    def do_POST(self):
        length = int(self.headers.get('Content-Length', '0'))
        body = self.rfile.read(length)
        self.send_response(200)
        self.send_header('Content-Length', '0')
        self.end_headers()
        try:
            batch = json.loads(body)
        except json.JSONDecodeError:
            print('Received a body that is not JSON')
            return
        samples = batch.get('samples', [])
        print(f"{batch.get('sensor_type')}: {len(samples)} samples, "
              f"first ts {batch.get('timestamp')}")
        if args.samples:
            for sample in samples:
                print('   ', sample.get('ts'), sample.get('data'))

    def log_message(self, *unused):
        pass


server = ThreadingHTTPServer((args.ip, args.port), Handler)
print(f'Listening for webhook batches on http://{args.ip}:{args.port}/')
server.serve_forever()
