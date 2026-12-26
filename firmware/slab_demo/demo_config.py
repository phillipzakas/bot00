"""Pins and settings for the Slab demo.

Two CyberBrick receiver boards, each with its ESP32-C3 chip and its own 7.4 V pack: the FRONT board runs the web page, the
front wheels and both flip servos; the BACK board follows it over Wi-Fi and runs the back wheels. The same program also runs
on one Pico 2 W or ESP32-S3 with separate motor drivers."""
import os
import sys

WIFI_NAME = "bot00"
WIFI_PASSWORD = "wakeywakey"          # at least 8 characters. It is public in this repository: change it if you mind

try:
    from board_role import ROLE       # "front" or "back", written by install-demo.sh
except ImportError:
    ROLE = None

CHIP = sys.platform
if CHIP == "esp32":
    CHIP = "c3" if ROLE or "C3" in os.uname().machine else "s3"
TWO_BOARDS = CHIP == "c3"

# Two signal pins per motor. CyberBrick pins are the ones in Bambu Lab's own bbl/motors.py and bbl/servos.py.
if TWO_BOARDS:
    MOTORS = {"fl": (4, 5), "fr": (6, 7)} if ROLE != "back" else {"bl": (4, 5), "br": (6, 7)}     # sockets M1 and M2
    SERVO_LEFT, SERVO_RIGHT = 1, 3    # sockets S3 and S1: on opposite sides of the board, because each side may give its servos only 2 A
    MIN_DUTY, MAX_DUTY = 0.22, 0.70   # the motors are rated 6 V; a full pack gives 8.4 V: never above 70%
elif CHIP == "s3":
    MOTORS = {"fl": (4, 5), "fr": (6, 7), "bl": (15, 16), "br": (17, 18)}
    SERVO_LEFT, SERVO_RIGHT = 8, 9
    MIN_DUTY, MAX_DUTY = 0.35, 1.0    # only with a motor supply of 6 V or less
else:                                 # Pico 2 W: the numbers are GP numbers
    MOTORS = {"fl": (2, 3), "fr": (4, 5), "bl": (6, 7), "br": (8, 9)}
    SERVO_LEFT, SERVO_RIGHT = 14, 15
    MIN_DUTY, MAX_DUTY = 0.35, 1.0

MOTOR_HZ = 1000
RAMP = 3.5                            # full speed changes per second
SIDE_UP = 0.6                         # sideways speed limit while the phone is up: the body is narrow, and a door strip could trip it
CUT_MS = 500                          # no word from the controls for this long: stop
LINK_PORT, LINK_MS = 4210, 300        # the two boards stop if they lose each other for this long

# The phone's angle: 0 asleep, flat with the screen up; 76 awake; 90 upright; 120 looking down
ASLEEP, AWAKE, UPRIGHT, DOWN = 0.0, 76.0, 90.0, 120.0
GEAR = 25 / 20                        # a servo turns this much further than the phone: teeth of the half gear's full circle over the servo gear's
FLIP_SPEED = 75.0                     # degrees per second at the fastest
US_MID, US_PER_DEG = 1500, 11.1       # servo pulse with the phone at 60 degrees, and per degree of the servo (180-degree servos, 500 to 2500)
US_REACH = 900                        # never further than this from the middle: a servo pushed against its own end stop overheats
