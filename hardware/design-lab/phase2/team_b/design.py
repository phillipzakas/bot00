"""Team B, phase 1: LOTL. A wide, low floor creature: the phone lies on its long side as a wide face,
nestled between the front wheels, with two frilled gills, a rounded back and a tail hoop.

Robot axes: +x forward, +y left, +z up, floor z = 0.
"Lean" axes (used for everything that touches the phone): a = out of the phone's back toward the screen,
b = up along the phone's back, origin at the phone's lower back edge. lean() turns them into robot axes.
"""
import math

import kit
from kit import box, cyl_x, cyl_y, cyl_z, rounded_rect, union, extrude_xz
from manifold3d import CrossSection, Manifold

# ---- colours ---------------------------------------------------------------------------------
INK = (0.13, 0.18, 0.32)       # chassis: deep ink blue, disappears under the body
PEACH = (1.00, 0.78, 0.68)     # the skin: LEGO stud plate, a lighter tint of the body
CORAL = (0.99, 0.52, 0.44)     # head and back
MINT = (0.30, 0.82, 0.72)      # gills, tail hoop, tail, pillow: everything a hand touches
BLUE, BLACK, RED, PCB = (0.30, 0.42, 0.85), (0.14, 0.14, 0.16), (0.85, 0.30, 0.25), (0.10, 0.42, 0.22)
PINK = (0.85, 0.25, 0.75)

# ---- the drive ---------------------------------------------------------------------------------
WHEELBASE = 136.0
XF, XR = WHEELBASE / 2, -WHEELBASE / 2
AXLE_Z = kit.WHEEL_D / 2
YF = 89.0                       # outer face of the bracket plates = half the deck width
WHEEL_Y = YF + 14.0 + kit.WHEEL_W / 2     # 107: middle of the tread
DECK_UNDER = AXLE_Z + kit.SERVO_W / 2 + 0.75    # 37
DECK_T = 3.0
DECK_TOP = DECK_UNDER + DECK_T                  # 40
SKIN_T = 2.0
SKIN_TOP = DECK_TOP + SKIN_T                    # 42
DECK_LX, DECK_LY, DECK_R = 172.0, 2 * YF, 6.0
NOSE = 10.0                     # the front edge bulges forward this much in the middle, over a width of 2 x NOSE_HALF
NOSE_HALF = 70.0
TAIL_X, TAIL_R = -97.0, 13.0    # the tail stub at the back carries the rear cable passage
LEG_T, LEG_W, LEG_BOTTOM = 5.0, 8.1, AXLE_Z - kit.SERVO_W / 2 + 0.25
GUS_T, GUS_D = 3.5, 10.0
RIM_T, RIM_H = 4.0, 5.0

# ---- the phone, lying on its long side ---------------------------------------------------------
LEAN = 25.0
cL, sL = math.cos(math.radians(LEAN)), math.sin(math.radians(LEAN))
PX, PZ = 27.0, 45.0             # the phone's lower back edge
PH = kit.PHONE_MAX
SLOT = PH["t"] + 0.8            # 21.8 between the back rest and the lip
CHEEK_IN = PH["h"] / 2 + 0.6    # 85.6: inner face of each cheek
CHEEK_OUT = CHEEK_IN + 4.0      # 89.6
REST_T = 6.0
REST_H = 66.0
REST_HALF = 24.0                # the rest is only this wide: the camera bump passes beside it at either end
LIP_T, LIP_H = 3.0, 6.5
TONGUE = (51.0, 3.2, 20.5)      # top of the rest: from this height it is thinned by this much over this half width

# ---- the back ------------------------------------------------------------------------------------
LOAF_X0, LOAF_X1 = -82.0, -13.0
LOAF_W, LOAF_WALL = 34.6, 2.6   # outer half width, wall
LOAF_SHOULDER, LOAF_RISE = 64.0, 34.0       # the arch starts here and rises this much: top at 98
MOUTH_A = -23.5                 # the loaf's mouth is cut parallel to the back rest, this far behind it
BATT_X, BOARD_X, BOARD_Z = -52.0, -46.0, 63.0
HOOP_T = 5.0

# cable passages (x, y, hole diameter, plug diameter)
CABLES = dict(wheel_fl=(66, 64, 10.0, 9.0), wheel_fr=(66, -64, 10.0, 9.0), wheel_rl=(-66, 64, 10.0, 9.0), wheel_rr=(-66, -64, 10.0, 9.0),
              center=(0, 0, 14.0, 13.0), front=(74, 0, 14.0, 13.0), rear=(-97, 0, 14.0, 13.0))
# M3 positions, all on the corners between four studs
HEAD_SCREWS = [(42, 24), (42, -24), (42, 64), (42, -64), (-6, 16), (-6, -16)]     # up from under the deck into the head
LOAF_SCREWS = [(-70, 40), (-70, -40), (-30, 40), (-30, -40)]
SKIN_SCREWS = [(74, 56), (74, -56), (-78, 56), (-78, -56), (2, 80), (2, -80)]
SPARE_HOLES = ([(x, s * 56) for x in (-62, -46, -30, -14) for s in (1, -1)] + [(x, s * 72) for x in (-30, -14) for s in (1, -1)]
               + [(58, y) for y in (0, 24, -24, 48, -48)] + [(74, 24), (74, -24)])


def lean(m):
    return m.rotate([0, -LEAN, 0]).translate([PX, 0, PZ])


def P(a, b):
    """A point given in lean axes, as (x, z) in robot axes."""
    return (PX + a * cL - b * sL, PZ + a * sL + b * cL)


def ccw(poly):
    area = sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1] for i in range(len(poly)))
    return list(poly) if area > 0 else list(reversed(poly))


def prof(polys, y0, y1):
    return extrude_xz([ccw(p) for p in polys], y0, y1)


def along_x(cs, x0, x1):
    """A (y, z) outline pushed along x."""
    return cs.extrude(x1 - x0).transform([[0, 0, 1, x0], [1, 0, 0, 0], [0, 1, 0, 0]])


def place_phone(m):
    return lean(m.rotate([90, 0, 0]).translate([0, PH["h"] / 2, PH["w"] / 2]))


# ---- chassis -------------------------------------------------------------------------------------
def servos():
    out = []
    for shaft_x, case_dir in ((XF, -1), (XR, 1)):          # the cases reach toward the middle
        for sy in (1, -1):
            out.append((shaft_x + case_dir * kit.SERVO_SHAFT_OFF, shaft_x, sy, case_dir))
    return out


def deck_outline():
    nose = CrossSection([[(80.0, -NOSE_HALF)] + [(nose_x(y), y) for y in range(-int(NOSE_HALF), int(NOSE_HALF) + 1, 5)] + [(80.0, NOSE_HALF)]])
    tail = (CrossSection.circle(TAIL_R, 48).translate([TAIL_X, 0]) + CrossSection.square([4.0, 84.0], True).translate([-DECK_LX / 2 + 2.0, 0])).hull()
    return rounded_rect(DECK_LX, DECK_LY, DECK_R) + nose + tail


def nose_x(y):
    return DECK_LX / 2 + NOSE * math.cos(math.pi * y / (2 * NOSE_HALF)) if abs(y) < NOSE_HALF else DECK_LX / 2


def through_holes(z0, z1):
    cuts = [cyl_z(x, y, z0, z1, dh, 32) for x, y, dh, _ in CABLES.values()]
    cuts += [cyl_z(x, y, z0, z1, kit.M3_CLEAR, 16) for x, y in HEAD_SCREWS + LOAF_SCREWS + SKIN_SCREWS + SPARE_HOLES]
    return cuts


def make_deck():
    main = rounded_rect(DECK_LX, DECK_LY, DECK_R)
    deck = deck_outline().extrude(DECK_T).translate([0, 0, DECK_UNDER])
    rim = (main.extrude(RIM_H) - rounded_rect(DECK_LX - 2 * RIM_T, DECK_LY - 2 * RIM_T, 2.0).extrude(RIM_H + 2).translate([0, 0, -1])).translate([0, 0, DECK_UNDER - RIM_H])
    adds, cuts = [deck, rim], []
    half = kit.SERVO_GAP / 2 + LEG_W
    for case_x, _sx, sy, _cd in servos():
        ya, yb = sorted((sy * (YF - LEG_T), sy * YF))
        adds.append(box(case_x - half, case_x + half, ya, yb, LEG_BOTTOM, DECK_UNDER + 0.5))
        y_in = sy * (YF - LEG_T)
        for side in (1, -1):
            xa, xb = sorted((case_x + side * (half - GUS_T), case_x + side * half))
            pts = []
            for x in (xa, xb):
                pts += [(x, y_in + sy * 0.5, LEG_BOTTOM), (x, y_in + sy * 0.5, DECK_UNDER + 0.5),
                        (x, y_in - sy * GUS_D, DECK_UNDER + 0.5), (x, y_in - sy * GUS_D, DECK_UNDER - 1.0)]
            adds.append(Manifold.hull_points(pts))
        cuts.append(box(case_x - kit.SERVO_GAP / 2, case_x + kit.SERVO_GAP / 2, ya - 1, yb + 1, LEG_BOTTOM - 1, DECK_UNDER))
        for dx in (-kit.SERVO_SCREW_PITCH / 2, kit.SERVO_SCREW_PITCH / 2):
            cuts.append(cyl_y(case_x + dx, AXLE_Z, ya - 1, yb + 1, kit.PILOT_D, 12))
    cuts += through_holes(DECK_UNDER - 6, DECK_TOP + 1)
    body = union(adds) ^ deck_outline().extrude(DECK_TOP + 2).translate([0, 0, -1])
    return body - union(cuts)


def keep_stud(x, y):
    for cx, cy, dh, _ in CABLES.values():
        if math.hypot(x - cx, y - cy) < dh / 2 + 4.0:
            return False
    if x >= 54:                                   # the porch in front of the face
        return True
    return x <= -2 and abs(y) >= 52               # the two shoulders beside the back


def make_skin():
    plate = deck_outline().extrude(SKIN_T).translate([0, 0, DECK_TOP])
    st, n = kit.studs(21, 22, SKIN_TOP, cx=-2.0, cy=0.0, keep=keep_stud)
    extra = [(86.0, s * (4.0 + 8.0 * j)) for j in range(6) for s in (1, -1)]                   # one more row on the nose
    st += union([kit.stud(x, y, SKIN_TOP) for x, y in extra])
    n += len(extra)
    fence = box(-22.5, -20.5, -20, 20, SKIN_TOP - 0.2, SKIN_TOP + 5.0)       # stops the battery sliding forward
    return plate + st + fence - union(through_holes(DECK_TOP - 1, SKIN_TOP + 1)), n


# ---- head ------------------------------------------------------------------------------------------
def head_side(sy=1):
    """Cheek, hook and gill boss for the left side, in lean axes; mirrored for the right."""
    cheek = prof([[(-REST_T, -2), (SLOT + LIP_T, -2), (SLOT + LIP_T, 80), (19, 86), (0, 86), (-REST_T, 80)]], CHEEK_IN, CHEEK_OUT)
    window = prof([[(-2, 31), (17, 31), (17, 59), (-2, 50)]], CHEEK_IN - 1, CHEEK_OUT + 1)     # for the plug; its top slopes so it prints
    hook = Manifold.hull_points([(a, y, b) for a in (SLOT, SLOT + LIP_T)
                                 for y, b in ((CHEEK_IN + 0.5, 46), (CHEEK_IN + 0.5, 80), (CHEEK_IN - 12, 80), (CHEEK_IN - 12, 64))])
    boss = Manifold.hull_points([(a, y, b) for a in (9, 16) for y, b in ((CHEEK_OUT - 0.3, 44), (CHEEK_OUT - 0.3, 82), (98, 82), (98, 54))])
    boss -= union([cyl_x(93.8, b, 8, 17, kit.M3_TAP, 16) for b in (62, 76)])
    m = cheek - window + hook + boss
    return m if sy > 0 else m.mirror([0, 1, 0])


def make_head():
    lip = prof([[(SLOT, -0.5), (SLOT + LIP_T, -0.5), (SLOT + LIP_T, LIP_H), (SLOT, LIP_H)]], -CHEEK_OUT, CHEEK_OUT)
    back = prof([[(-REST_T, -0.5), (0, -0.5), (0, 3.2), (-REST_T, 3.2)]], -CHEEK_OUT, CHEEK_OUT)    # low wall, under the camera bump
    t0, td, tw = TONGUE
    rest = box(-REST_T, 0, -REST_HALF, REST_HALF, -0.5, REST_H) - box(-td, 1, -tw, tw, t0, REST_H + 1)
    leaned = lean(union([lip, back, rest, head_side(1), head_side(-1)]))
    xb, zb = P(-REST_T, 0)
    jaw = prof([[(xb, SKIN_TOP), (P(SLOT + LIP_T, 0)[0], SKIN_TOP), P(SLOT + LIP_T, 0), (xb, zb)]], -CHEEK_OUT, CHEEK_OUT)
    tongue = box(-12, xb + 0.5, -REST_HALF, REST_HALF, SKIN_TOP, SKIN_TOP + 6)
    webs = [prof([[P(-REST_T + 1, 2), P(-REST_T + 1, 62), (-11, SKIN_TOP + 5), (-11, SKIN_TOP + 2)]], y0, y0 + 3.0) for y0 in (REST_HALF - 3.0, -REST_HALF)]
    cuts = [cyl_z(0, 0, SKIN_TOP - 1, SKIN_TOP + 7, 14.0, 32)]
    for x, y in HEAD_SCREWS:
        cuts.append(cyl_z(x, y, SKIN_TOP - 1, SKIN_TOP + (7 if x < 0 else 6.5), kit.M3_TAP, 16))
    body = union([leaned, jaw, tongue] + webs) ^ box(-200, 200, -200, 200, SKIN_TOP, 400)      # nothing below the skin
    return body - union(cuts)


def make_gill():
    """One gill, in lean axes, on the left side. A flat plate: it prints lying down and bolts to the cheek boss."""
    def lobe(cy, cb, r, base):
        pts = [(cy + r * math.cos(2 * math.pi * k / 28), cb + r * math.sin(2 * math.pi * k / 28)) for k in range(28)] + list(base)
        return Manifold.hull_points([(a, y, b) for a in (16.0, 20.0) for y, b in pts])
    g = union([lobe(106, 70, 8, [(89.9, 44), (89.9, 60)]),
               lobe(106, 90, 9, [(89.9, 56), (89.9, 84)]),
               lobe(101, 108, 12, [(90.4, 78), (90.4, 86)])])
    return g - union([cyl_x(93.8, b, 15, 21, kit.M3_CLEAR, 16) for b in (62, 76)])


def pillow_polys():
    """The pillow's side view, in lean axes, as it is stowed (thick side behind the rest). Flipped round, the
    thick side faces the phone and takes up the 13 mm a thin phone leaves in the slot."""
    t0, td, _ = TONGUE
    return [[(-21.7, 30), (-9.35, 30), (-9.35, 69), (-21.7, 69)],                              # the pad
            [(-9.5, t0 + 0.3), (-REST_T - 0.15, t0 + 0.3), (-REST_T - 0.15, 69), (-9.5, 69)],
            [(-21.7, REST_H + 0.3), (-0.1, REST_H + 0.3), (-0.1, 69), (-21.7, 69)],            # over the top of the rest
            [(-td + 0.15, t0 + 0.3), (-0.1, t0 + 0.3), (-0.1, 69), (-td + 0.15, 69)]]          # the leg in the rest's recess


# ---- back, tail ------------------------------------------------------------------------------------
def arch(w, shoulder, rise, z0):
    pts = [(-w, z0), (w, z0), (w, shoulder)]
    pts += [(w * math.cos(math.radians(t)), shoulder + rise * math.sin(math.radians(t))) for t in range(6, 180, 6)]
    pts += [(-w, shoulder)]
    return CrossSection([pts])


def make_loaf():
    outer = arch(LOAF_W, LOAF_SHOULDER, LOAF_RISE, SKIN_TOP)
    inner = arch(LOAF_W - LOAF_WALL, LOAF_SHOULDER, LOAF_RISE - LOAF_WALL, SKIN_TOP - 1)
    ring = outer - inner
    for s in (1, -1):
        ring += CrossSection([ccw([(s * 26.5, 60.5), (s * 32.5, 60.5), (s * 32.5, BOARD_Z), (s * 26.5, BOARD_Z)])])       # rails under the board
        ring += CrossSection([ccw([(s * 27.2, 65.0), (s * 32.5, 65.0), (s * 32.5, 66.5), (s * 27.2, 66.5)])])            # lips over it
        ring += CrossSection([ccw([(s * (LOAF_W - 0.5), SKIN_TOP), (s * 47, SKIN_TOP), (s * 47, SKIN_TOP + 3), (s * (LOAF_W - 0.5), SKIN_TOP + 3)])])   # feet
    shell = along_x(ring, LOAF_X0, LOAF_X1)
    wall = along_x(outer, LOAF_X0, LOAF_X0 + 2.4)
    adds = [shell, wall, box(LOAF_X0 + 2.4 - 0.2, LOAF_X0 + 6.5, -5, 5, 78, 86)]                # boss for the tail's pivot screw
    for s in (1, -1):
        ya, yb = sorted((s * 33.0, s * 44.0))
        adds.append(box(LOAF_X0, LOAF_X0 + 6.0, ya, yb, SKIN_TOP, 72))                           # flanges the hoop bolts to
    cuts = [box(LOAF_X0 - 1, LOAF_X0 + 2.6, -32.3, 32.3, SKIN_TOP - 1, 59.5),                     # battery door
            box(LOAF_X0 - 1, LOAF_X0 + 2.6, -8, 8, 66.6, 76),                                    # USB window
            cyl_x(0, 82, LOAF_X0 - 1, LOAF_X0 + 7, kit.M3_TAP, 16)]
    for s in (1, -1):
        cuts += [cyl_x(s * 38.5, z, LOAF_X0 - 1, LOAF_X0 + 7, kit.M3_TAP, 16) for z in (52, 66)]
    cuts += [cyl_z(x, y, SKIN_TOP - 1, SKIN_TOP + 4, kit.M3_CLEAR, 16) for x, y in LOAF_SCREWS]
    p0, p1 = P(MOUTH_A, (PX + MOUTH_A * cL - LOAF_X1) / sL), P(MOUTH_A, 95.0)
    cuts.append(prof([[p0, (20, p0[1]), (20, p1[1]), p1]], -60, 60))                             # the mouth, parallel to the back rest
    return union(adds) - union(cuts)


def hoop_outline():
    cs = rounded_rect(88, 88, 20).translate([0, 90]) - rounded_rect(66, 100, 12).translate([0, 72])
    for s in (1, -1):
        for z in (52, 66):
            cs -= CrossSection.circle(kit.M3_CLEAR / 2, 16).translate([s * 38.5, z])
    return cs


def tail_outline():
    return rounded_rect(10, 44, 4.9).translate([0, 67]) - CrossSection.circle(kit.M3_CLEAR / 2, 16).translate([0, 82])


# ---- the whole creature ----------------------------------------------------------------------------
def build():
    d = kit.Design("Team B", "LOTL", "A wide-faced floor creature: phone on its side between the paws, frilled gills, round back, tail hoop")

    deck = make_deck()
    d.add_print("chassis", deck, deck.rotate([180, 0, 0]).translate([0, 0, DECK_TOP]), INK)
    skin, n_studs = make_skin()
    d.add_print("skin", skin, skin.translate([0, 0, -DECK_TOP]), PEACH)
    head = make_head()
    d.add_print("head", head, head.translate([0, 0, -SKIN_TOP]), CORAL)
    gill = make_gill()
    d.add_print("gill", [lean(gill), lean(gill.mirror([0, 1, 0]))], gill.rotate([0, -90, 0]).translate([0, 0, -16.0]), MINT)
    polys = pillow_polys()
    pil_cs = CrossSection([ccw(polys[0])])
    for p in polys[1:]:
        pil_cs += CrossSection([ccw(p)])
    d.add_print("pillow", lean(prof(polys, -20, 20)), pil_cs.extrude(40.0), MINT)
    loaf = make_loaf()
    d.add_print("back", loaf, loaf.translate([-LOAF_X0, 0, 0]).rotate([0, -90, 0]), CORAL)
    hoop = hoop_outline()
    d.add_print("tail hoop", along_x(hoop, LOAF_X0 - HOOP_T, LOAF_X0), hoop.extrude(HOOP_T), MINT)
    tail = tail_outline()
    d.add_print("tail", along_x(tail, LOAF_X0 - 4.0, LOAF_X0), tail.extrude(4.0), MINT)

    for case_x, shaft_x, sy, case_dir in servos():
        servo, wheel, _ = kit.servo_and_wheel(shaft_x, AXLE_Z, sy, sy * YF, case_dir)
        d.add_bought("servo", servo, kit.SERVO_G, BLUE, "servo")
        d.add_bought("wheel", wheel, kit.WHEEL_G, BLACK, "wheel")
        d.add_wheel(shaft_x, sy * WHEEL_Y)
    d.add_bought("battery 4xAA", kit.battery_4aa().translate([BATT_X, 0, SKIN_TOP]), 105, RED, "battery")
    d.add_bought("board", kit.board_pico().translate([BOARD_X, 0, BOARD_Z]), 45, PCB, "board")

    d.set_phone(place_phone, sideways=True)

    for name, (x, y, dh, dp) in CABLES.items():
        d.add_cable_hole(name, kit.cable_probe_z(x, y, 30.0, 60.0 if name == "center" else 50.0, dp))

    # ---- room for later
    d.add_future("power bank keel (150x70x16)", box(-75, 75, -35, 35, DECK_UNDER - 16, DECK_UNDER), PINK, 200)
    d.add_future("lidar LD19 on the tail hoop", box(-104, -65, -19.5, 19.5, 140, 174), PINK, 47)
    d.add_future("mmWave radar behind the left gill", lean(box(11.0, 15.0, 87, 117, 86.5, 121.5)), PINK, 8)
    d.add_future("ToF front left (floor edge)", box(87, 91, 33.5, 46.5, 19, 37), PINK, 2)
    d.add_future("ToF front right (floor edge)", box(87, 91, -46.5, -33.5, 19, 37), PINK, 2)
    d.add_future("ToF rear on the hoop", box(-90, -87, -9, 9, 121, 134), PINK, 2)
    d.add_future("ultrasound under the porch", box(52, 67, -22.5, 22.5, 17, 37), PINK, 9)
    d.add_future("Raspberry Pi 5 saddlebag (left)", box(-88, -3, 48, 65, 45, 101), PINK, 60)
    d.add_future("SSD (right shoulder)", box(-84, -4, -82, -52, 45, 55), PINK, 40)

    d.notes = dict(studs=n_studs, lean_deg=LEAN, phone_low_edge_mm=PZ, wheel_track_mm=2 * WHEEL_Y,
                   rig_axes_for_a_sideways_phone="the rig moves the phone along its own axes: 'left' is up out of the trough (the free way), "
                   "'right' is down onto the floor, 'down' and 'up_and_out' are toward the left and right cheeks")
    return d
