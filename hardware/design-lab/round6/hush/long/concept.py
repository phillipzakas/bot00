"""Hush, long: a slim ship. The phone lies lengthwise and is the whole top; it stands up tall, like a monolith in its lit pit."""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from common import *
import common as c

TEAM, NAME, TAGLINE = "Team A", "Hush, long", "A slim white ship whose whole top is the phone. It stands up tall out of the light"
LOOK, ROLE = "studio", "both"
DRIVE, POSES, LOOKS_WITH, SHOTS, CLIP = c.DRIVE, c.POSES, c.LOOKS_WITH, c.shots(148), c.clip()
VIEW, CLIP_VIEW = (-40, 20), (-40, 18)

H, GAP = 68.0, 2.0
S = Slab(False, 24.0, 6.0)
HX, HZ = -S.cx, H - S.deep
TROUGH = S.inn + GAP
FLOOR = H - 18.0
# two short motors in front; behind, two long ones with encoders, side by side: their wheels stand 14 mm apart, which nobody sees
WHEELS = [(76.0, 1, 28.0, False), (76.0, -1, 28.0, False), (-38.0, 1, 31.0, True), (-52.0, -1, 31.0, True)]
HULL = Hull(H, (105.0, 54.5), (92.0, 47.5), (S.lx / 2 + GAP + 2.5, S.ly / 2 + GAP + 2.5, S.corner + GAP + 2.5), 46.0, foot_x=8.0, nf=8.0, above=2.0)


def scoop(g=0.0):
    """A level lit floor, and at the front a deeper round pit in which the slab's short end turns."""
    m = S.plan(GAP + g).extrude(40).translate([0, 0, FLOOR - g]) ^ box(-200, HX, -99, 99, 0, 99)
    m += S.plan(GAP + g).extrude(40).translate([0, 0, HZ]) ^ box(HX - 1, 200, -99, 99, 0, 99)
    return m + (cyl_y(HX, HZ, -121, 121, 2 * (TROUGH + g), 140) ^ S.plan(GAP + g).extrude(70) ^ box(-200, 200, -99, 99, 0, HZ + 1))


def shell():
    return HULL.skin(WHEELS, (0, 90, 30, 200, 25, 67)) - S.plan(GAP + ROOM).extrude(24).translate([0, 0, H - 20]) - cyl_x(0, HULL.zw, 90, 130, 3.6, 32)


def room():
    return (scoop(ROOM) ^ box(-120, 120, -99, 99, 0, H) ^ HULL.solid(0.05)) - scoop() - lip(lambda g: S.plan(GAP + g), H, down=12) - cyl_y(HX, HZ, -99, 99, 4.2, 32)


def panels():
    return cells(-72.0, 5, 3, 26.0, FLOOR, S.plan(0.5).extrude(9).translate([0, 0, FLOOR - 3]) - cyl_y(HX, HZ, -99, 99, 2 * TROUGH + 2, 100))


def pose(up=0.0, gaze=(0.0, 0.0), blink=0.0, wake=1.0, light=1.0, red=1.0, mood="open", phone=1.0, thing=0.0, inside=0.0, **_):
    """up: 0 flat, 90 upright, 120 leaning forward. wake: eyes. light: the room. red: the point."""
    p = Pose()
    if inside < 0.5:
        p.white(shell, room, panels, light)
    p.point(HULL.waist[0], HULL.zw, red)
    p.add("pan", once("pan", lambda: HULL.pan(WHEELS, [(-17, 45, -32.5, 32.5)])), BLACK)
    p.add("battery lid", kit.slab(59.4, 64.4, 6, 9.0, 10.3, 14, 0), BLACK)
    p.add("battery", kit.battery_4aa().translate([14, 0, 10.8]), "#444444", grams=105)
    p.add("board", kit.board_pico().translate([4, -15, 28.6]), "#2f7d4f", grams=30)
    p.wheels(WHEELS)
    p.steel(-74.0, -59.5, -26, 26, 12.4, 30.4)
    p.steel(45.0, 56.0, -27, 27, 12.4, 28.4)
    for s in (1, -1):
        p.add("motor driver", kit.motor_driver().translate([-68, s * 10, 32.4]), PART, grams=2)
        p.add("stairs sensor", box(84, 87, *sorted((s * 3, s * 16)), 12, 24), PART, grams=2)
    p.add("loudspeaker", box(-54, -34, -31, -3, 38, 42), "#555555", grams=6)
    drive(p, up, (HX, HZ), (20.0, 43.5), 258, S.ly / 2 + GAP + ROOM + 0.3)
    p.slab(S, (HX, HZ), up, phone, gaze, blink, wake, mood)
    if thing > 0.5:
        p.extra = [(Manifold.sphere(9, 64).translate([200, -30, 9]), "#8d8a84")]
    return p
