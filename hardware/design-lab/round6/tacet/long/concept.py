"""Tacet long: narrow end to the front, the phone lengthwise, standing tall."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import kit, sketch
import common
from common import *

TEAM, NAME, TAGLINE = "Tacet, round 6", "Tacet long", "One slim bar that sits up and looks at you"
LOOK = "studio"
r = -148.0
T = Tacet(half=44.0, rear=r, phone="portrait", wheels=[(18, 37.6), (18, -37.6), (-102, 37.6), (-102, -37.6)],
          stern=[(r, TOP), (r, 32), (r + 22, 10), (-86, 10), (-82, 14), (-20, 14), (-16, 10)], gear_y=-37.0, big=True, lugs=((-30, -20), (24, 34)), tray=(-36, 37), x0=42.0, wall=2.2,
          battery=(kit.battery_4aa(), (-93, 0, 36.5)), board=kit.board_pico().translate([-96, 0, 23]), speaker=box(-58, -30, 11, 39, 50, 55), holes=(-44, 25),
          drivers=((-50, 32, 19), (-50, 32, 26)), steel=(-82, -28, -36, 41, 14, 3.2), encoders=(0, 3),
          hatches=(((22, -28, 26), (FRONT + 2, 4, 60)), ((-125, -48, 34), (-61, -30, 55.5))),
          vents=[box(r - 1, r + 3, -16, 16, z, z + 2) for z in range(43, 54, 4)], switch=(r, 16, 36), lines=([(-52, 75), (-52, 31), (-45, 24)], [(-134, 75), (-134, 40), (-149, 25)]), plate=31.0)
T.cube = (330, 0)
pose = T.pose
SHOTS = shots(("The back", dict(up=76, yaw=112)))
VIEW, CLIP_VIEW = (-44, 18), (-54, 14)
