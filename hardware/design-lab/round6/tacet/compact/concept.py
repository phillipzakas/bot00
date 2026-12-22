"""Tacet compact: wide side to the front, as small as battery and board, end to end, allow."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import kit, sketch
import common
from common import *

TEAM, NAME, TAGLINE = "Tacet, round 6", "Tacet compact", "The phone is the deck. A drum turns in the cut and keeps it closed"
LOOK = "studio"
r = -60.0
T = Tacet(half=84.0, rear=r, phone="landscape", wheels=[(18, 78), (18, -73), (-42, 78), (-42, -73)], stern=[(r, TOP), (r, 14), (r + 4, 9)],
          gear_y=-77.0, lugs=((-60, -50), (28, 38)), tray=(-72, 40), x0=12.0, reach=6.9,
          battery=(aa2x2, (-41.2, 2.5, 13.2)), board=kit.board_pico().rotate([0, 0, 90]).translate([3.8, 2.5, 14.5]), speaker=cyl_z(-42.6, 3, 49.6, 54.6, 28, 40), holes=(-42.6, 3),
          drivers=((-42, 42, 30), (-42, 58, 30)), steel=(-56.9, 31, -66, 71, 8.8, 2.0), encoders=(2, 3),
          hatches=(((r - 1, -28, 14.5 + 10), (r + 4, 33, 48)), ((22, -72, 26), (FRONT + 2, -32, 60))),
          vents=[box(r - 1, r + 3, 44, 68, z, z + 2) for z in range(32, 52, 4)], switch=(r, 60, 19.5), lines=([(-43, 75), (-43, 47), (-61, 47)],))
pose = T.pose
SHOTS = shots(("The back", dict(up=76, yaw=112)))
VIEW, CLIP_VIEW = (-48, 18), (-56, 15)
