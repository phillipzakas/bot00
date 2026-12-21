# Template for secrets.py — your robot's Wi-Fi, used by relay_chip.py (main.py).
# Copy this file to  secrets.py , fill in your real network, then flash it next
# to the other files. The browser flasher on bot.container23.com/build writes this for
# you — only fill this in by hand if you're using Thonny or mpremote.
#
#   mpremote cp secrets.py :secrets.py
#
# Note: the Pico 2 W joins 2.4 GHz Wi-Fi only (not 5 GHz).

WIFI_SSID = "your-wifi-network-name"
WIFI_PASSWORD = "your-wifi-password"

# NEW (0830): your robot can know SEVERAL networks — home, phone hotspot, workshop.
# It scans and joins the strongest one it recognizes. List them in order of preference:
#
# WIFI_NETWORKS = [
#     ("home-wifi-name", "home-password"),
#     ("my-phone-hotspot", "hotspot-password"),
# ]
#
# (The single WIFI_SSID/WIFI_PASSWORD above still works and is tried too.)

# bot00: your own relay. RELAY_KEY must match RELAY_KEY in the server's .env.
RELAY_HOST = "bot.container23.com"
RELAY_KEY = "paste-your-relay-key-here"

# bot00 DIRECT link: the phone drives the chip itself over your Wi-Fi, no relay. It needs the two
# certificate files install-chip.sh makes (direct_cert.der, direct_key.der), so use that script rather
# than setting this by hand. RELAY_HOST is then the one website allowed to connect; RELAY_KEY is unused.
# DIRECT = True

# bot00 WHEELS: four continuous-rotation servos, one per wheel, in place of the two legs.
# Waveshare sockets: 0 = left front, 1 = right front, 2 = left rear, 3 = right rear.
# Open the app with ?wheels=1. If "forward" rolls backward, also set WHEELS_INVERT = True.
# WHEELS = True
# WHEELS_INVERT = True
