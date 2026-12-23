"""Pins and settings for the Slab demo. The same program runs on a Pico 2 W and on an ESP32-S3."""
import sys

WIFI_NAME = "bot00"
WIFI_PASSWORD = "wakeywakey"          # at least 8 characters. It is public in this repository: change it if you mind

# Two signal pins per motor, for DRV8833, L9110S, L298N (jumpers on) or TB6612 (its PWM pins tied to 3.3 V)
if sys.platform == "esp32":           # ESP32-S3 development board
    MOTORS = {"fl": (4, 5), "fr": (6, 7), "bl": (15, 16), "br": (17, 18)}
    SERVO_LEFT, SERVO_RIGHT = 8, 9
else:                                 # Pico 2 W: the numbers are GP numbers
    MOTORS = {"fl": (2, 3), "fr": (4, 5), "bl": (6, 7), "br": (8, 9)}
    SERVO_LEFT, SERVO_RIGHT = 14, 15

MOTOR_HZ = 1000
MIN_DUTY, MAX_DUTY = 0.35, 1.0        # below MIN_DUTY these motors only hum. The driver's supply must be 6 V or less for 1.0
RAMP = 3.5                            # full speed changes per second
CUT_MS = 500                          # no word from the controls for this long: stop

# The phone's angle: 180 asleep, face down; 120 looking down; 90 upright; 76 awake
ASLEEP, DOWN, UPRIGHT, AWAKE = 180.0, 120.0, 90.0, 76.0
FLIP_SPEED = 75.0                     # degrees per second at the fastest
US_MID, US_PER_DEG = 1500, 11.1       # servo pulse at angle 128, and per degree (180-degree servos, 500 to 2500)
