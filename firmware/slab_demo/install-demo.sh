#!/usr/bin/env bash
# Put the Slab demo on a Pico 2 W or an ESP32-S3 over USB. The chip must already run MicroPython.
#   ./install-demo.sh             install the demo (a different program already there is kept as main_before_demo.py)
#   ./install-demo.sh --restore   put that program back
set -euo pipefail
cd "$(dirname "$0")"
port() { if [ -n "${CHIP_PORT:-}" ]; then echo "$CHIP_PORT"; else ls /dev/cu.usbmodem* /dev/cu.usbserial* /dev/cu.wchusbserial* /dev/ttyACM* /dev/ttyUSB* 2>/dev/null | head -1 || true; fi; }
wait_port() { PORT=""; for _ in $(seq 1 20); do PORT="$(port)"; [ -n "$PORT" ] && return 0; sleep 0.5; done; return 1; }
PORT="$(port)"
[ -n "$PORT" ] || { echo "No chip found on USB. Use a DATA cable. If a drive named RP2350 shows up, drag firmware/micropython-pico2w.uf2 onto it first."; exit 1; }
echo "Chip found at $PORT"
if [ -z "${MPREMOTE:-}" ] && [ ! -x ../.venv-chip/bin/mpremote ]; then
  echo "Setting up the copy tool (mpremote), one time..."
  python3 -m venv ../.venv-chip
  ../.venv-chip/bin/python -m pip install --quiet --disable-pip-version-check mpremote
fi
MP="${MPREMOTE:-../.venv-chip/bin/mpremote}"
# a program already on the chip may restart it in the middle of the copy; a fresh start gives us time
"$MP" connect "$PORT" reset >/dev/null 2>&1 || true
sleep 1.5; wait_port || { echo "The chip did not come back. Unplug it, plug it in again and rerun."; exit 1; }

if [ "${1:-}" = "--restore" ]; then
  "$MP" connect "$PORT" exec "
import os
if 'main_before_demo.py' in os.listdir():
    os.rename('main_before_demo.py', 'main.py'); print('The earlier program is back.')
else:
    print('There is no earlier program on this chip.')"
  "$MP" connect "$PORT" reset >/dev/null 2>&1 || true
  exit 0
fi
"$MP" connect "$PORT" exec "
import os
f = os.listdir()
if 'main.py' in f and 'main_before_demo.py' not in f:
    with open('main.py') as h: head = h.read(40)
    if 'Slab demo' not in head:
        os.rename('main.py', 'main_before_demo.py'); print('Kept the earlier program as main_before_demo.py')"
for f in demo_config.py motion.py web.py drive.html face.html setup.html main.py; do
  echo "  $f"; "$MP" connect "$PORT" cp "$f" ":$f" >/dev/null
done
"$MP" connect "$PORT" reset >/dev/null 2>&1 || true
NAME="$(sed -n 's/^WIFI_NAME = "\([^"]*\)".*/\1/p' demo_config.py)"; PASS="$(sed -n 's/^WIFI_PASSWORD = "\([^"]*\)".*/\1/p' demo_config.py)"
echo
echo "Done. Join the Wi-Fi \"$NAME\" (password: $PASS), then open http://192.168.4.1/setup"
