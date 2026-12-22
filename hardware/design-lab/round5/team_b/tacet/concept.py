"""Tacet, round 5, Team B. In a score, "tacet" tells an instrument to stay silent.

One grid: 8 mm (the LEGO stud pitch), half steps allowed. Side view, mm, x from the hull's zero and z from the floor:
wheels 48 across at (-48, 24) and (56, 24), hinge (16, 64), small gear (-16, 40), notch floor 32, prow 52, block 64.
Hinge to small gear is 32 across and 24 down, so 40 apart: a 3-4-5 triangle, and 24 + 16 are the two gear radii.
The big gear's pitch circle is as large as a wheel. Slopes are 45 degrees, except the face that stops the phone at 120.
"""
import math
import kit, sketch
from kit import CrossSection, box, cyl_y, cyl_z

TEAM, NAME, TAGLINE = "Team B", "Tacet", "A hull with one cut in it, and the phone stands in the cut. One tooth of the red gear is ten degrees"
LOOK = "studio"

U = 8.0
R, XF, XR, WY = 3 * U, 7 * U, -6 * U, 51.5         # wheel radius, front and rear axle, middle of the wheels (y)
HX, HZ = 2 * U, 8 * U                              # hinge
PX, PZ = -2 * U, 5 * U                             # small gear
NG, NP = 36, 24                                    # teeth: 3 to 2
MOD = 2 * R / NG                                   # module 1.333
SPLIT, SIDE, CAM = 3 * U, 8 * U, 5 * U             # joint of the two hull halves; half width; where the phone's camera begins (y)
D0, OVER = 4.5, 3 * U                              # phone's back in front of the hinge line; phone below the hinge
GY0, GY1 = -64.0, -58.0                            # the plane the gears run in: the outer skin of the hull
HULL, WORKS, RUBBER, RUST, FELT, STEEL = "#dfd6c2", "#3b3c3e", "#242527", "#98432f", "#8d8a83", "#a4a7aa"


# ---- gears: true involutes, 20 degrees -------------------------------------------------------------
def involute(n, m=MOD, backlash=0.16, add=1.0, ded=1.25, steps=9):
    """Outline (x, z) of a full spur gear, one tooth centred on angle 0."""
    rp, pa = m * n / 2, math.radians(20)
    rb, ra, rf = rp * math.cos(pa), rp + add * m, rp - ded * m
    inv = lambda r: 0.0 if r <= rb else math.tan(math.acos(rb / r)) - math.acos(rb / r)
    half = lambda r: math.pi / (2 * n) - backlash / (2 * rp) + inv(rp) - inv(r)
    rs = [max(rb, rf) + (ra - max(rb, rf)) * k / steps for k in range(steps + 1)]
    pts = []
    for i in range(n):
        c = 2 * math.pi * i / n
        side = [(rf, half(rs[0]) + 0.10 * m / rf)] + [(r, half(r)) for r in rs]
        for r, a in [(r, -a) for r, a in side] + side[::-1]:
            pts.append((r * math.cos(c + a), r * math.sin(c + a)))
    return pts


def turned(m, deg):                                # counter-clockwise in the side view (x right, z up)
    return m.rotate([0, -deg, 0])


BIG, SMALL = involute(NG), involute(NP)
MESH = math.degrees(math.atan2(PZ - HZ, PX - HX)) % 360          # direction from the hinge to where they touch: 216.9

# ---- the hull ---------------------------------------------------------------------------------------
T30 = math.tan(math.radians(30))
SIDEVIEW = [(-72, 12), (80, 12), (92, 24), (92, 28), (68, 52), (44, 52), (24, 32), (HX - 32 * T30, 32), (HX, HZ), (-48, 64), (-80, 32), (-80, 20)]
PLAN = [(-72, -64), (80, -64), (92, -52), (92, 52), (80, 64), (-72, 64), (-80, 56), (-80, -56)]


def form(t=0.0):
    """The outside of the hull, or the same t mm further in."""
    def off(pts):                                  # every outside corner gets a fine flat, 1 mm across
        cs = CrossSection([pts])
        flats = cs.offset(-1.0, kit.JoinType.Miter, 4.0).offset(1.0, kit.JoinType.Round, 2.0, 8) ^ cs
        return cs.offset(-t, kit.JoinType.Miter, 4.0) if t else flats
    s = off(SIDEVIEW).extrude(140).rotate([90, 0, 0]).translate([0, 70, 0]) ^ off(PLAN).extrude(100)
    cam = box(-90, 30, CAM - t, 80, 52 - t, 80) + kit.extrude_xz([[(-7.5 - t, 32 - t), (30, 32 - t), (30, 90), (-7.5 - t, 90)]], CAM - t, 80)     # shelf for the camera end
    return s - (cam ^ box(-90, 20.0 if not t else 20, CAM - t, 80, 32 - t, 90))


def wheel_room(extra=0.0):
    s = kit.Manifold()
    for x in (XR, XF):
        for sy in (-1, 1):
            a, b = sorted((sy * (WY - 5 - extra), sy * (WY + 5 + extra)))
            s += cyl_y(x, R, a, b, 2 * (R + 1.4 + extra), 72) + box(x - R - 1.4 - extra, x + R + 1.4 + extra, a, b, -1, R)
    return s


def bay(extra=0.0):
    """Two round pockets in the skin, one for each gear."""
    b = GY1 + .4 + extra
    return cyl_y(HX, HZ, -70, b, 2 * (R + MOD + 1.2 + extra), 96) + cyl_y(PX, PZ, -70, b, 2 * (2 * U + MOD + 1.2 + extra), 96)


def groove(pts, y0, y1, w=1.2):
    c = CrossSection([pts])
    return (c.offset(w / 2, kit.JoinType.Miter) - c.offset(-w / 2, kit.JoinType.Miter)).extrude(y1 - y0).rotate([90, 0, 0]).translate([0, y1, 0])


OUT, IN = form(), form(2.4)
COVER_F = [(76, 22), (76, 36), (64, 48), (48, 48), (36, 36), (36, 22)]               # the plates that let a wheel go on its shaft
COVER_R = [(-36, 22), (-36, 40), (-44, 48), (-56, 48), (-68, 36), (-68, 22)]
BAY_HATCH = (box(46, 90.5, -48, -8, 28.6, 60), box(45.2, 91.3, -48.8, -7.2, 28.6, 60))      # room for later sensors, in the prow
USB_HATCH = (box(-77.5, -50.5, -48, -8, 34, 70), box(-78.3, -49.7, -48.8, -7.2, 33, 71))     # USB plug and reset, in the stern
SKIN = OUT - form(1.6)


def hull():
    shoes = [kit.extrude_xz([[(x - 14, 6), (x + 14, 6), (x + 24, 12), (x + 23, 14), (x - 23, 14), (x - 24, 12)]], *sorted((sy * 56.5, sy * 64))) for x in (XR, XF) for sy in (-1, 1)]
    s = OUT + kit.union(shoes)                                                      # shoes hide the wheels, and still clear a pencil and a 25 degree ramp
    s = s - (IN - wheel_room(1.6) - bay(1.8)) - wheel_room() - bay()
    s -= cyl_y(PX, PZ, -60, -50, 8, 32) + box(PX - 6.6, PX + 6.6, -55, -30, 28, 61.9)
    s -= cyl_y(HX, HZ, -70, CAM + 1, 9.4, 48)                                       # room for the hinge barrel
    for a, b in ((-48, -40), (32, 40)):                                             # the hull's own two knuckles, 8 wide
        s += (cyl_y(HX, HZ, a + .15, b - .15, 8, 48) + (box(HX - 14, HX, a + .15, b - .15, HZ - 12, HZ) ^ OUT)) - cyl_y(HX, HZ, a - 1, b + 1, 3.1, 24)
    for i in range(5):                                                              # 40 holes over the loudspeaker, 2 mm, every 4 mm
        for j in range(8):
            s -= cyl_z(-24 + 4 * i, -14 + 4 * j, HZ - 5, HZ + 1, 2.0, 16)
    for x in (XR, XF):
        s -= cyl_y(x, R, -47, 47, 4, 24)
        for sy in (-1, 1):
            a, b = sorted((sy * 62.6, sy * 65))
            s -= groove(COVER_F if x > 0 else COVER_R, a, b) ^ box(-99, 99, -99, 99, SPLIT, 99)
            s -= cyl_y(x - (4 if x < 0 else 0), 36, *sorted((sy * 62.8, sy * 65)), 8, 32)     # one quarter-turn fastener each
    for k in range(6):                                                              # vents over the processor board
        s -= box(-66 + 4 * k - 4, -66 + 4 * k - 2, 0, 32, 30, 80) ^ (OUT - form(3.5))
    s -= box(20, 50, -25, 1, 30, 60) ^ (OUT - form(1.4)) ^ box(25, 43.4, -40, 40, 33, 51.6)      # where the lower lip swings through
    s -= BAY_HATCH[1] ^ SKIN
    s -= box(49, 88, -45, -11, 30, 60) - form(9)                                  # the openings under the two red hatches
    s -= box(-74, -53, -45, -11, 38, 70) - form(9)
    s -= USB_HATCH[1] ^ SKIN
    s -= box(-82, -76, 24, 40, 24.6, 30)                                            # slide switch
    for y in (-32, 32):
        s -= box(88, 94, y - 6, y + 6, 24.2, 27.8)                                  # the distance sensors look out of the prow
        s -= (box(-3, 3, -4, 4, -4, 4).rotate([0, 45, 0]).translate([84, y, 16]))
    s -= box(-32.2, 32.2, -32.2, 32.2, 7, 14.6)
    return s


WHOLE_HULL = hull()
TOP = WHOLE_HULL ^ box(-99, 99, -99, 99, SPLIT + .3, 99)
KEEL = WHOLE_HULL ^ box(-99, 99, -99, 99, 0, SPLIT - .3)
NOSE_LID = (BAY_HATCH[0] ^ SKIN) - cyl_z(56, -28, 40, 60, 12, 32)                                 # a finger hole
TAIL_LID = USB_HATCH[0] ^ SKIN


# ---- the part that moves ----------------------------------------------------------------------------
def tray():
    """In its upright position: x out of the screen, z up along the phone, hinge on the origin."""
    top = 78 - OVER
    s = kit.rounded_rect(95.6, 78, 2).extrude(2.5).rotate([90, 0, 90]).translate([2, -8, top - 39])
    for a, b in ((-48, -40), (32, 40)):
        s -= cyl_y(0, 0, a - .15, b + .15, 9.4, 48)
    for a, b in ((-56, -48), (-40, 32)):
        s += cyl_y(0, 0, a, b - .15, 8, 48)
    s -= cyl_y(0, 0, -57, 41, 3.0, 24)
    a, b = -24, 0                                                                   # two lips, 24 wide; the upper one springs
    lip = [(2, -1.4), (2, 0), (13.35, 0), (13.35, 1.8), (14.3, 1.8), (14.3, -.2), (13.1, -1.4)]
    s += kit.extrude_xz([[(x, z - OVER) for x, z in lip]], a, b) + kit.extrude_xz([[(x, top - z) for x, z in lip]], a, b)
    return s


TRAY = tray()
PAD = box(.3, 2, -54, 38, -OVER + 2, 78 - OVER - 2) - cyl_y(0, 0, -60, 60, 11, 32)
QUAD = (turned(kit.extrude_xz([BIG], GY0, GY1), 5) ^ box(-40, 4, -70, -50, -40, 40)) + cyl_y(0, 0, GY0 + 1, -56, 8, 48) - cyl_y(0, 0, GY0 - 1, GY0 + 1.2, 5, 24)
PINION = kit.extrude_xz([SMALL], GY0, GY1) + cyl_y(0, 0, GY1 - .5, -55, 7, 32) - cyl_y(0, 0, GY0 - 1, GY0 + 1.2, 5, 24) - cyl_y(0, 0, -59, -54, 5.2, 24)
TYRE = cyl_y(0, 0, -4, 4, 2 * R, 96)


def pinion_angle(up):
    d = (MESH - (90.0 - up) - 95.0) % 10.0
    return MESH + 180.0 + 1.5 * d + 180.0 / NP


def pose(up=0.0, gaze=(0.0, 0.0), blink=0.0, mood="open", phone=1.0, thing=0.0, seen=(0.0, 0.0), **_):
    """up: 0 flat, 90 upright, 120 leaning forward. thing: a 16 mm cube on the floor; seen: the robot's own (yaw, x), so the cube stays put."""
    p = sketch.Pose()
    p.add("hull", TOP, HULL, grams=TOP.volume() / 1000 * kit.PETG)             # thin walls print solid
    p.add("keel", KEEL, WORKS, grams=KEEL.volume() / 1000 * kit.PETG)
    p.add("sensor hatch", NOSE_LID, RUST)
    p.add("USB hatch", TAIL_LID, RUST)
    p.add("steel hatch", box(-32, 32, -32, 32, 12, 13.2), STEEL, grams=38.6)
    p.add("battery", kit.battery_4aa().translate([0, 0, 13.4]), "#444444", grams=105)
    p.add("board", kit.board_pico().rotate([0, 0, 90]).translate([-46, 4, 31]), "#2f7d4f", grams=45)
    for x in (XR, XF):
        for sy in (1, -1):
            m, _e = kit.n20(x, R, sy, sy * 46.5)
            p.add("motor", m, "#b9b9b9", grams=18)
            p.add("wheel", TYRE.translate([x, sy * WY, R]) - cyl_y(x, R, *sorted((sy * 40, sy * 54)), 3.1, 16), RUBBER)
    p.add("flip servo", sketch.servo().rotate([90, 0, 0]).rotate([0, 90, 0]).translate([PX, -42.4, PZ + 5.6]), "#26282b", grams=13)
    p.add("loudspeaker", box(-31, -1, -15, 15, 56, 61), "#222222", grams=8)
    for y in (8, 31):
        p.add("motor driver", kit.motor_driver().rotate([0, 0, 90]).translate([57, y, 31]), "#2f7d4f", grams=2)
    p.add("switch", box(-81, -76, 25, 32, 25.4, 29.2), RUST, grams=1)
    for y in (-32, 32):
        p.add("distance sensor", box(88.5, 91, y - 5, y + 5, 24.8, 27.2), "#0a0a0c", grams=1)
        p.add("stair sensor", box(-2.9, 2.9, -3.9, 3.9, -1, 1).rotate([0, 135, 0]).translate([82.9, y, 17.1]), "#0a0a0c", grams=1)
    turn = lambda m: m.rotate([0, up - 90.0, 0]).translate([HX, 0, HZ])
    p.add("small gear", turned(PINION, pinion_angle(up)).translate([PX, 0, PZ]), STEEL)
    p.add("half gear", turn(QUAD), RUST)
    p.add("tray", turn(TRAY), WORKS)
    p.add("felt", turn(PAD), FELT, grams=3)
    p.add("hinge rod", cyl_y(HX, HZ, -56, 39.5, 2.9, 16), STEEL, grams=5)
    if phone > 0.5:
        p.phone(lambda m: turn(m.rotate([-90, 0, 0]).translate([D0, -81.7, 39 - OVER])), sideways=True, gaze=gaze, blink=blink, mood=mood, big=1.0)
    if thing > 0.5:
        a, x, y = math.radians(-seen[0]), 20 * U - seen[1], 8 * U
        p.add("cube on the floor", box(-U, U, -U, U, 0, 2 * U).rotate([0, 0, 20 - seen[0]]).translate([x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a), 0]), "#b9b7b1", grams=0)
    p.touch((XF, WY), (XF, -WY), (XR, WY), (XR, -WY))
    return p


ROLE = "both"
DRIVE = dict(motors=4, stall=0.69, rpm=472, radius=R, gear=1.0, load_share=1.0)     # N20 50:1, 80% of the 6 V figures
POSES = dict(travel=dict(up=0), hide=dict(up=0, blink=1), look_down=dict(up=120), low_look=dict(up=84), peek=dict(up=84), high_look=dict(up=70), push=dict(up=0))
LOOKS_WITH = dict(low_look="selfie", peek="selfie", high_look="selfie")
SHOTS = [("Up, 76 degrees", dict(up=76)),
         ("120 degrees: looks at the floor in front", dict(up=120, gaze=(0.8, -0.4), thing=1)),
         ("0 degrees: silent", dict(up=0, blink=1)),
         ("Phone in your hand", dict(up=0, phone=0)),
         ("The back, standing", dict(up=76, yaw=112))]


def key(t, yaw=0.0, x=0.0, **j):
    return (t, dict(j, yaw=yaw, x=x, seen=(yaw, x), thing=1))


CLIP = [key(0.0, up=0, blink=1), key(0.4, up=0, blink=1), key(0.6, up=0, blink=0), key(0.8, up=0),
        key(1.8, up=76), key(2.1, up=76), key(2.6, up=76, yaw=14, gaze=(.6, 0)), key(3.0, up=76, yaw=14, gaze=(.6, 0)),
        key(3.6, up=76, yaw=0, gaze=(.7, -.6)), key(3.9, up=76, gaze=(.7, -.6)),
        key(4.7, up=120, gaze=(.8, -.4)), key(5.1, up=120, gaze=(.8, -.4)), key(5.2, up=120, gaze=(.8, -.4), blink=1), key(5.35, up=120, gaze=(.8, -.4)), key(5.7, up=120, gaze=(.8, -.4)),
        key(6.3, up=76), key(6.6, up=76), key(7.4, up=0), key(7.6, up=0, blink=1), key(8.0, up=0, blink=1)]
VIEW, CLIP_VIEW = (-52, 17), (-62, 14)
