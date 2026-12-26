/*
 * Receive the OSC output of Petal Metrics and print each message.
 *
 * Usage:
 *   node osc_receive.js
 *   node osc_receive.js --port 9000 --address /muse/eeg
 *
 * Petal Metrics sends OSC over UDP to 127.0.0.1 on port 9000 by default.
 *
 * Addresses and arguments, all 32-bit floats:
 *   /muse/eeg            TP9, AF7, AF8, TP10 in microvolts, 256 messages per second
 *   /muse/eeg/tp9        one channel value. Also /af7, /af8, and /tp10
 *   /muse/acc            x, y, z in g, about 52 messages per second
 *   /muse/gyro           x, y, z in degrees per second, about 52 messages per second
 *   /muse/ppg            ambient, ir, red, 64 messages per second
 *   /muse/ppg/ambient    one channel value. Also /ir and /red
 *
 * This script needs no packages. It reads the OSC message format directly.
 */
const dgram = require('dgram');

function option(name, fallback) {
  const index = process.argv.indexOf(`--${name}`);
  return index > -1 ? process.argv[index + 1] : fallback;
}

const ip = option('ip', '127.0.0.1');
const port = Number(option('port', 9000));
const prefix = option('address', '/muse');

// An OSC string ends with a zero byte and is padded to a multiple of four bytes.
function readString(buffer, offset) {
  const end = buffer.indexOf(0, offset);
  const text = buffer.toString('ascii', offset, end);
  return { text, next: (end + 4) & ~3 };
}

function parseMessage(buffer) {
  const address = readString(buffer, 0);
  const tags = readString(buffer, address.next);
  let offset = tags.next;
  const values = [];
  for (const tag of tags.text.slice(1)) {
    if (tag === 'f') values.push(buffer.readFloatBE(offset));
    else if (tag === 'i') values.push(buffer.readInt32BE(offset));
    else return { address: address.text, values, unknownTag: tag };
    offset += 4;
  }
  return { address: address.text, values };
}

const socket = dgram.createSocket('udp4');
socket.on('message', (buffer) => {
  const message = parseMessage(buffer);
  if (!message.address.startsWith(prefix)) return;
  console.log(message.address, message.values.map((value) => value.toFixed(3)).join(' '));
});
socket.bind(port, ip, () => {
  console.log(`Listening for OSC on ${ip}:${port}, printing ${prefix}`);
});
