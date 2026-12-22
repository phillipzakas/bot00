"""Hush, compact: the same ship, wide side to the front, drawn in until every part inside touches its neighbour's clearance."""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from common import *
import common as c

TEAM, NAME, TAGLINE = "Team A", "Hush, compact", "The same white ship with the lit room, as small as its parts allow"
LOOK, ROLE = "studio", "both"
DRIVE, POSES, LOOKS_WITH, SHOTS, CLIP = c.DRIVE, c.POSES, c.LOOKS_WITH, c.shots(), c.clip()
VIEW, CLIP_VIEW = (-38, 24), (-36, 22)

H, GAP = 62.0, 2.0
S = Slab(True, 11.0, 5.0)
HX, HZ = -S.cx, H - S.deep
TROUGH = S.inn + GAP
FLOOR = HZ - TROUGH
WB, YF = 73.0, 41.0
WHEELS = [(x, s, YF, True) for x in (WB / 2, -WB / 2) for s in (1, -1)]
HULL = Hull(H, (62.5, 100.0), (60.0, 66.0), (S.lx / 2 + GAP + 2.5, S.ly / 2 + GAP + 2.5, S.corner + GAP + 2.5), 36.5, above=2.15, n=5.5, nf=7.0)


def scoop(g=0.0):
    m = S.plan(GAP + g).extrude(40).translate([0, 0, FLOOR - g])
    return m - (box(HX, 99, -120, 120, 0, HZ) - cyl_y(HX, HZ, -121, 121, 2 * (TROUGH + g), 120))


def shell():
    return HULL.skin([], (-40, 60, 70, 200, 25, 61)) - S.plan(GAP + ROOM).extrude(24).translate([0, 0, H - 20]) - cyl_x(0, HULL.zw, 55, 90, 3.6, 32)


def room():
    return (scoop(ROOM) ^ box(-99, 99, -120, 120, 0, H) ^ HULL.solid(0.05)) - scoop() - lip(lambda g: S.plan(GAP + g), H, down=12) - cyl_y(HX, HZ, -99, 99, 4.2, 32)


def panels():
    return cells(-30.0, 3, 7, 24.0, FLOOR, S.plan(0.5).extrude(9).translate([0, 0, FLOOR - 3]))


def pose(up=0.0, gaze=(0.0, 0.0), blink=0.0, wake=1.0, light=1.0, red=1.0, mood="open", phone=1.0, thing=0.0, inside=0.0, **_):
    """up: 0 flat, 90 upright, 120 leaning forward. wake: eyes. light: the room. red: the point."""
    p = Pose()
    if inside < 0.5:
        p.white(shell, room, panels, light)
    p.point(HULL.waist[0], HULL.zw, red)
    p.add("pan", once("pan", lambda: HULL.pan(WHEELS, [(-30, 30, -32.5, 32.5)])), BLACK)
    p.add("battery lid", kit.slab(59.4, 64.4, 6, 9.0, 10.3), BLACK)
    p.add("battery", kit.battery_4aa().translate([0, 0, 10.8]), "#444444", grams=105)
    p.add("board", kit.board_pico().rotate([0, 0, 90]).translate([0, 0, 28.4]), "#2f7d4f", grams=30)
    p.steel(-55.8, -44.0, -37, 37, 12.4, 27.0)
    p.steel(-18.0, 12.0, -72, -56, 26.0, 38.0)                       # across from the servo
    for s in (1, -1):
        p.steel(44.5, 50.0, *sorted((s * 13, s * 36)), 12.4, 26.4)
        p.add("motor driver", kit.motor_driver().translate([0, s * 40, 12]), PART, grams=2)
        p.add("stairs sensor", box(51.5, 54.5, *sorted((s * 13, s * 26)), 12, 24), PART, grams=2)
    p.add("loudspeaker", box(45, 49, -10, 10, 12.2, 32), "#555555", grams=6)
    p.wheels(WHEELS)
    drive(p, up, (HX, HZ), (-5.0, 38.8), 257, S.ly / 2 + GAP + ROOM + 0.45)
    p.slab(S, (HX, HZ), up, phone, gaze, blink, wake, mood)
    if thing > 0.5:
        p.extra = [(Manifold.sphere(9, 64).translate([140, -30, 9]), "#8d8a84")]
    return p
