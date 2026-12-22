"""Dusk: a black prism with one line of light. The phone is its lid, and stands up by itself. Units mm, g. See NOTES.md."""
import math
import sketch, kit
from kit import box, cyl_y, cyl_z
TEAM, NAME, TAGLINE = "Team C", "Dusk", "A black slab stands up by itself behind one thin line of light"
LOOK = "studio"

U = 57.0                                           # the unit: 1U high, 3U wide
L, H, GAP = 3 * U, U, U / 6                        # GAP: daylight under the body
WAKE, LOOKDOWN = 76.0, 120.0                       # the two poses of the phone; the two ends of the body are cut at these angles
WALL = 2.5
R, WF, WR = 20.5, 33.0, -48.3                      # wheels, hidden: radius, front and rear axle
YF = 61.5                                          # wheels stand 10 mm in from the sides, in the shadow: outer face of the motor wall
BR = 3.5                                           # radius of the hinge barrel
PHX = 24.8                                         # front edge of the flat phone
HX, HZ = PHX + 5.5, H - BR                         # hinge line, its barrel flush with the top
ZB = H - 1.0 - 8.75                                # back of the phone when flat (a 1 mm lip stands over the glass)
ZL = ZB - 2.75                                     # underside of the slab
ZBED = ZL - 1.0                                    # the bed it closes on
SILL = HX + 6.6                                    # where the fixed strip starts
M, NS, NP = 1.0, 28, 20                            # gear: 1.4 to 1
RS, RP, AG = M * NS / 2, M * NP / 2, 238.0
PX, PZ = HX + (RS + RP) * math.cos(math.radians(AG)), HZ + (RS + RP) * math.sin(math.radians(AG))
GY0, GY1 = -3.0, 3.0                               # the gear stands on the centre line
COVER, SLAB, INNER, RUBBER, STEEL = "#303236", "#141518", "#44474c", "#0e0f10", "#b4b8bd"

fx = lambda z: 61.0 - (z - GAP) / math.tan(math.radians(WAKE))                  # front face, parallel to the phone when it wakes
rx = lambda z: -55.5 - (H - z) / math.tan(math.radians(180 - LOOKDOWN))         # tail, parallel to the phone when it looks down
SIDE = [(rx(H), H), (rx(15.95), 15.95), (-68.0, GAP), (55.5, GAP), (fx(12.3), 12.3), (fx(H), H)]


def prism(inset, y, edge=0.8):
    """The whole body as one solid, or the same with its faces moved inward."""
    c = kit.CrossSection([SIDE])
    if c.area() < 1:
        c = kit.CrossSection([SIDE[::-1]])
    put = lambda q, y0, y1: q.extrude(y1 - y0).rotate([90, 0, 0]).translate([0, y1, 0])
    if inset:
        return put(c.offset(-inset, kit.JoinType.Miter, 4.0), -y, y)
    s = c.offset(-edge, kit.JoinType.Miter, 4.0)
    return kit.Manifold.batch_hull([put(s, -y, y), put(c, -y + edge, y - edge)])


def gear(r, n, y0, y1, turn=0.0):
    g = cyl_y(0, 0, y0, y1, 2 * r - 2.4 * M, 72)
    k = M / 1.5
    t = kit.CrossSection([[(-1.15 * k, -2.2 * k), (1.15 * k, -2.2 * k), (0.6 * k, 1.4 * k), (-0.6 * k, 1.4 * k)]]).extrude(y1 - y0).rotate([90, 0, 0]).translate([0, y1, r])
    for i in range(n):
        g += t.rotate([0, 360.0 * i / n + turn, 0])
    return g


def pie(r, a0, a1, y0, y1):
    return kit.extrude_xz([[(0, 0)] + [(r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in [a0 + (a1 - a0) * k / 24 for k in range(25)]]], y0, y1)


T = 1.0                                            # the line of light: the front top edge itself
LINE = [(fx(H) - 1.0, H), (fx(H - T - .8) - 1.0, H - T - .8), (fx(H - T - .8), H - T - .8), (fx(H), H)]


def light():
    return kit.extrude_xz([LINE], -L / 2, L / 2) ^ prism(0, L / 2)


def cover():
    """One black cover: the four faces, and the strip in front of the slab."""
    s = prism(0, L / 2) - prism(WALL, L / 2 - WALL) - box(-66, 53.4, -L / 2 + WALL, L / 2 - WALL, 0, 12.2)
    for y in (YF + .5, -YF - 10.5):
        s -= box(WR - 21.5, WR, y, y + 10, 0, 30)
    s -= box(-99, SILL, -99, 99, ZL - 0.4, 99)                              # the slab's place
    lean = [(SILL, H), (HX + 4.0, HZ - 1.2), (HX + 4.0, ZL - 2.5), (HX + 5.6, ZL - 2.5), (HX + 5.6, HZ - 1.8), (SILL + 2.4, H - .8), (SILL + 2.4, H)]
    s += kit.extrude_xz([lean], -L / 2 + 1, L / 2 - 1)
    cheek = cyl_y(HX, HZ, -99, 99, 12.2, 64) + kit.extrude_xz([[(HX - 6.1, ZL - .5), (SILL + 1, ZL - .5), (SILL + 1, H), (SILL, H), (HX + 3.03, HZ - 1.75), (HX - 6.1, HZ - 1.75)]], -99, 99) - (box(-99, HX - 4.9, -99, 99, ZL - 1, HZ) - cyl_y(HX, HZ, -99, 99, 12.2, 64))
    s += (cheek - box(-99, 99, -82.2, 82.2, 0, 99)) ^ prism(0, L / 2)
    s -= box(HX - 1, HX + 16.2, GY0 - 1, GY1 + 1, ZL - 9, H - 1.4)          # room for the gear inside the strip
    s -= kit.cyl_x(0, 18.5, 52, 62, 3.0)                                      # one pinhole: the distance sensor looks ahead through it
    return s - kit.extrude_xz([LINE], -L / 2 - 1, L / 2 + 1)


def bed():
    """What the slab closes on; seen only when it is open."""
    b = (prism(WALL + .2, L / 2 - WALL - .2) ^ box(-99, HX + 3.8, -99, 99, ZBED - 1.9, ZBED))
    b -= box(-54, 24, -78.7, -36.7, ZBED - 1.0, 99)                         # the phone's camera bump
    b -= box(PX - 12, 99, GY0 - .8, GY1 + .8, 0, 99)                        # slot for the gear
    hair = box(-60.6, -1.4, -31.3, 31.3, 0, 99) - box(-60.1, -1.9, -30.8, 30.8, -1, 100)
    return b - hair.translate([0, 0, ZBED - .8])                            # the battery hatch, a hairline


def phone_shape(grow, z0, z1):
    return kit.rounded_rect(78 + 2 * grow, 163.4 + 2 * grow, 12 + grow).extrude(z1 - z0).translate([PHX - 39, 0, z0])


def slab():
    """The lid, drawn flat and in place: the top of the same prism, hollowed for the phone."""
    s = prism(0, L / 2) ^ box(-99, HX - 5.2, -99, 99, ZL, 99)
    s += prism(WALL + .5, L / 2 - WALL - .5) ^ (box(-99, HX - 9, -99, 99, ZL - .8, ZL + .1) - box(PX - 12, 99, GY0 - 1, GY1 + 1, 0, 99))       # sinks a hair into the body: no light through the seam
    s -= cyl_y(HX, HZ, -99, 99, 13.2, 64) - box(-99, 99, -81.8, 81.8, 0, 99)                       # clears the two hinge cheeks
    s = s - phone_shape(.15, ZB - .3, H - 1) - phone_shape(-1.8, H - 1.1, 99) - box(PHX - 39 - 36, PHX - 39 + 36, -78.7, -36.7, 0, ZB + 1)
    return s + (cyl_y(HX, HZ, -81.7, 81.7, 2 * BR, 40) + box(HX - 5.4, HX, -81.7, 81.7, HZ - 3, H)) - cyl_y(HX, HZ, -90, 90, 4.0, 24)


def pose(up=0.0, gaze=(0.0, 0.0), blink=0.0, mood="open", phone=1.0, glow=1.0, coin=0.0, **_):
    """up: 0 flat, 90 upright, 120 leaning forward to look at the floor in front. glow: the line of light, 0 to 1."""
    p = sketch.Pose()
    turn = lambda m: m.translate([-HX, 0, -HZ]).rotate([0, up, 0]).translate([HX, 0, HZ])
    p.add("cover", cover(), COVER)
    p.add("bed", bed(), INNER)
    base = box(-65.5, 53, -82.5, 82.5, GAP, GAP + 1.5)
    for x in (WF, WR):
        for sy in (1, -1):
            base -= box(x - 20, x + 20, *sorted((sy * YF, sy * (YF + 11))), 0, 20)
    base -= cyl_z(48, 35, 0, 20, 4) + cyl_z(48, -35, 0, 20, 4)              # two more look down, for stairs
    p.add("steel base", base, STEEL, grams=base.volume() / 1000 * 7.85)
    for x in (WF, WR):
        for sy in (1, -1):
            m, e = kit.n20(x, R, sy, sy * YF)
            p.add("motor", m, "#b9b9b9", grams=18)
            ya, yb = sorted((sy * (YF - 13.5), sy * YF))
            p.add("motor block", box(x - 8, x + 8, ya, yb, GAP + 1.5, 25.5) - box(x - 6.1, x + 6.1, *sorted((sy * (YF - 22), sy * (YF - 3))), R - 5.1, 40) - cyl_y(x, R, ya - 1, yb + 1, 7, 24), RUBBER)
            p.add("tyre", cyl_y(x, R, *sorted((sy * (YF + 1), sy * (YF + 10))), 2 * R, 72) - cyl_y(x, R, *sorted((sy * (YF + .5), sy * (YF + 10.5))), 2 * R - 7, 48), RUBBER, grams=8)
            p.add("hub", cyl_y(x, R, *sorted((sy * (YF + 1.2), sy * (YF + 9.8))), 2 * R - 7, 48) - cyl_y(x, R, -90, 90, 3.0, 16), RUBBER, grams=6)
    p.add("board", kit.board_pico().rotate([0, 0, 90]).translate([-21, 0, GAP + 3.5]), "#2f7d4f", grams=45)
    p.add("battery", kit.battery_4aa().translate([-31, 0, 25.6]), "#444444", grams=105)
    p.add("drivers", kit.motor_driver().rotate([0, 0, 90]).translate([-30, 46, 13]) + kit.motor_driver().rotate([0, 0, 90]).translate([-14, 46, 13]), "#2f7d4f", grams=4)
    p.add("sensors", box(50, 53.5, -9, 9, 12.5, 24.5) + box(43, 53, -44, -26, 11, 14) + box(43, 53, 26, 44, 11, 14), RUBBER, grams=6)
    p.add("speaker and amplifier", cyl_z(-8, -52, 11.5, 17, 28) + box(3, 21, 36, 54, 11.5, 15), "#444444", grams=9)
    p.add("servo", sketch.servo().rotate([0, 0, 180]).rotate([90, 0, 0]).translate([PX + 5.6, 15, PZ]), "#33363c", grams=14)
    small = gear(RP, NP, GY0, GY1) - cyl_y(0, 0, -9, 90, 5.2, 20)
    p.add("small gear", small.rotate([0, -up * NS / NP + MESH, 0]).translate([PX, 0, PZ]), STEEL)
    web = cyl_y(0, 0, GY0, GY1, 2 * RS - 2.4 * M, 72) ^ pie(40, 200, AG + 8, GY0 - 1, GY1 + 1)
    sector = (gear(RS, NS, GY0, GY1) ^ pie(40, AG - 5, AG + 121, GY0 - 1, GY1 + 1)) + web
    sector = sector.translate([HX, 0, HZ]) - box(-99, HX - 5.2, -9, 9, ZL, 90) - cyl_y(HX, HZ, -9, 9, 2 * BR, 40)
    p.add("quarter gear", turn(sector), STEEL)
    p.add("slab", turn(slab()), SLAB)
    felt = phone_shape(0, ZB - .3, ZB) - box(-99, PHX - 39 + 36, -78.7, -36.7, 0, 99)
    p.add("felt", turn(felt), INNER, grams=2)
    p.add("hinge rod", cyl_y(HX, HZ, -82, 82, 3.9, 24), STEEL, grams=16)
    p.add("light", light(), tuple(a + (b - a) * glow for a, b in zip(sketch.rgb("#1d1e21"), sketch.rgb("#ffffff"))), grams=4)
    p.parts[-1]["glow"] = glow > .02
    if phone > 0.5:
        p.phone(lambda m: turn(m.rotate([90, 0, 0]).translate([ZB, 81.7, 0]).rotate([0, -90, 0]).translate([PHX - 39, 0, 0])), sideways=True, gaze=gaze, blink=min(blink, .97), mood=mood, big=1.0)
        if blink > .98:                                                     # asleep or hiding: no light at all
            p.parts.pop()
    p.touch(*[(x, y) for x in (WF, WR) for y in (YF + 5.5, -YF - 5.5)])
    if coin:                                                                # only in pictures; never weighed or measured
        whole = p.moved
        p.moved = lambda j: whole(j) + [(cyl_z(205, 0, 0, 2, 23, 48), sketch.rgb("#b08d4c"), False)]
    return p


MESH = 13.0                                        # degrees that bring the small gear's teeth into the gaps
ROLE = "both"
DRIVE = dict(motors=4, stall=0.69, rpm=472, radius=R, gear=1.0, load_share=1.0)      # 50:1 N20 at 4.8 V
DARK = dict(up=0, blink=1, glow=0)
POSES = dict(travel=dict(up=0, blink=1), hide=DARK, look_down=dict(up=120), low_look=dict(up=84), peek=dict(up=84, glow=0), high_look=dict(up=70), push=dict(up=0, blink=1))
LOOKS_WITH = dict(low_look="selfie", peek="selfie", high_look="selfie")
SHOTS = [("Awake, 76 degrees", dict(up=76)), ("120 degrees: it has seen a coin", dict(up=120, coin=1)), ("Hiding: completely flat, no light", DARK),
         ("Phone in your hand", dict(up=0, phone=0)), ("The back: the one gear you ever see", dict(up=76, yaw=180))]
K = dict(coin=1)
CLIP = [(0.0, dict(up=0, blink=1, glow=0, **K)), (0.5, dict(up=0, blink=1, glow=0, **K)), (1.1, dict(up=0, blink=1, glow=1, **K)), (2.3, dict(up=76, blink=1, **K)), (2.55, dict(up=76, blink=0, **K)), (2.8, dict(up=76, **K)),
        (3.3, dict(up=76, yaw=16, gaze=(.6, 0), **K)), (3.6, dict(up=76, yaw=16, gaze=(.6, 0), **K)), (4.2, dict(up=76, yaw=0, gaze=(0, 0), **K)), (4.35, dict(up=76, **K)),
        (5.1, dict(up=120, **K)), (5.4, dict(up=120, **K)), (5.5, dict(up=120, blink=.9, **K)), (5.65, dict(up=120, blink=0, **K)), (5.85, dict(up=120, **K)),
        (6.4, dict(up=76, **K)), (6.55, dict(up=76, blink=1, **K)), (7.4, dict(up=0, blink=1, glow=1, **K)), (7.8, dict(up=0, blink=1, glow=0, **K)), (8.0, dict(up=0, blink=1, glow=0, **K))]
VIEW, CLIP_VIEW = (-34, 14), (-34, 13)
