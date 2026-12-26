'''
Receive the OSC output of Petal Metrics and print each message.

Usage:
    python osc_receive.py
    python osc_receive.py -a /muse/eeg -p 9000

Petal Metrics sends OSC over UDP to 127.0.0.1 on port 9000 by default.

Addresses and arguments, all 32-bit floats:
    /muse/eeg            TP9, AF7, AF8, TP10 in microvolts, 256 messages per second
    /muse/eeg/tp9        one channel value. Also /af7, /af8, and /tp10
    /muse/acc            x, y, z in g, about 52 messages per second
    /muse/gyro           x, y, z in degrees per second, about 52 messages per second
    /muse/ppg            ambient, ir, red, 64 messages per second
    /muse/ppg/ambient    one channel value. Also /ir and /red
'''
import argparse

from pythonosc.dispatcher import Dispatcher
from pythonosc.osc_server import BlockingOSCUDPServer

parser = argparse.ArgumentParser()
parser.add_argument('-i', '--ip', default='127.0.0.1', help='address to listen on')
parser.add_argument('-p', '--port', type=int, default=9000, help='UDP port to listen on')
parser.add_argument('-a', '--address', default='/muse/*',
                    help='OSC address pattern to print, such as /muse/eeg')
args = parser.parse_args()


def print_message(address, *values):
    print(address, ' '.join(f'{value:.3f}' for value in values))


dispatcher = Dispatcher()
dispatcher.map(args.address, print_message)

server = BlockingOSCUDPServer((args.ip, args.port), dispatcher)
print(f'Listening for OSC on {args.ip}:{args.port}, printing {args.address}')
server.serve_forever()
