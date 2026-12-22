"""Tacet cross: the slim body, the phone lying crossways through it."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import kit, sketch
import common
from common import *

TEAM, NAME, TAGLINE = "Tacet, round 6", "Tacet cross", "A slim hull with a wing. The wing stands up and has a face"
LOOK = "studio"
r = -108.0
T = Tacet(half=44.0, rear=r, phone="landscape", wheels=[(18, 37.6), (18, -37.6), (-86, 37.6), (-86, -37.6)],
          stern=[(-94, TOP), (r, 59), (r, 18), (r + 8, 10), (-82, 10), (-80, 12), (-6, 12), (-4, 10)], gear_y=-37.0, slot_all=True, lugs=((-30, -20), (28, 38)), tray=(-36, 40), x0=34.0, wall=2.2, corner=(0.01, 1.0), ballast=(-97.5, -80, -25, 25, 23, 41),
          battery=(aa2x2, (-62.8, 0, 14.0)), board=kit.board_pico().translate([-71.8, 4, 43.6]), speaker=cyl_z(-9, 20, 25.4, 30.4, 28, 40),
          drivers=((-34, 12, 16), (-34, 28, 16)), steel=(-78.8, -6, -36, 41, 11.8, 2.0), encoders=(0, 3),
          hatches=(((22, -28, 26), (FRONT + 2, 4, 60)), ((r - 1, -28, 28), (r + 4, 0, 56))),
          vents=[box(x, x + 2, 4, 32, TOP - 3, TOP + 2) for x in range(-92, -72, 4)], switch=(r, 16, 36), lines=([(-109, 47), (-70, 47), (-57.5, 59.5)],))
pose = T.pose
SHOTS = shots(("The back", dict(up=76, yaw=112)))
VIEW, CLIP_VIEW = (-44, 18), (-54, 14)
