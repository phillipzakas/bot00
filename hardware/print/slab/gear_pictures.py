"""Pictures for gen_gears.py."""
import os
import gen_gears as t
from gen_gears import g, kit, union, place
import sketch
from PIL import Image, ImageDraw

BONE, BLACK, WINE, SILVER = "#e6dfce", "#2b2c2e", "#7a1f2b", "#b9bcc0"
TINT = (("wheel", "#d2652c"), ("motor", "#3a3b3e"), ("hood", BONE), ("post", BONE), ("cradle", BLACK), ("gear", WINE), ("arm", WINE), ("cap", SILVER), ("sg", SILVER),
        ("phone", "#0c0c0e"), ("battery", "#3f6fae"), ("board", "#2f7d4f"), ("switch", "#55575a"), ("servo", "#6f7f98"))
R = lambda n: sketch.rgb(next((v for k, v in TINT if n.startswith(k)), BLACK))
sketch.LOOK["now"] = "studio"


def scene(a, eyes=True, hide=(), body=True, parts=None):
    A, (F, L) = parts or PARTS
    s = t.servo_gear(a); E = {**A, **F, "sg L": s, "sg R": s.mirror([0, 1, 0]), **{n: place(m, a) for n, m in {**L, "phone": t.phone()}.items()}}
    drop = tuple(hide) + (() if body else ("hood", "nose", "tail", "panel")) or ("-",)
    r = [(m, R(n), False) for n, m in E.items() if not n.startswith(drop)]
    if eyes and "phone" not in hide:
        e = union([kit.rounded_rect(13, 24, 6.4).extrude(.6).rotate([90, 0, 90]).translate([t.BACK + 8.8, y, t.ZC + 1]) for y in (-20, 20)])
        r.append((place(e, a), sketch.rgb("#ffffff"), True))
    return r


def sheet(name, views, w=600, h=640, cols=3, size=25):
    W = Image.new("RGB", (cols * (w + 5) - 5, -(-len(views) // cols) * (h + 55)), "white")
    for i, (s, az, el, title, k) in enumerate(views):
        x, y = (i % cols) * (w + 5), (i // cols) * (h + 55)
        W.paste(sketch.render(s, az, el, w, h, **k), (x, y + 50)); ImageDraw.Draw(W).text((x + 12, y + 10), title, fill=(40, 40, 40), font=sketch.font(size))
    W.save(os.path.join(g.HERE, name))


def steps():
    """How the flip goes together. Left side; the right one is its mirror image."""
    A, (F, L) = PARTS; c = lambda h: sketch.rgb(h); box, cyl_x, cyl_y = g.box, g.cyl_x, g.cyl_y; HX, HZ = t.HX, t.HZ
    pill = g.pill; Y = t.ARM_OUT
    horn = pill([cyl_y(HX, HZ, Y - 2.2, Y, 6.7, 48), cyl_y(HX, HZ - 16.3, Y - 2.2, Y, 3.9, 32)]) + cyl_y(HX, HZ, Y - 4, t.HUB_OUT, 6.7, 48) - cyl_y(HX, HZ, 0, 99, 3.5, 24)
    for d in (4.9, 6.8, 8.8, 10.8, 12.8, 14.7, 16.7):
        horn -= cyl_y(HX, HZ - d, 0, 99, 1.0, 12)
    m3 = lambda x, z, y, l: cyl_y(x, z, y - l, y, 3, 20) + cyl_y(x, z, y, y + 2, 5.5, 24)
    sg = t.servo_gear(76); b = place(L["gear L"], 76); steel = c("#a4a7aa"); dark = c("#1c1c1e"); servo = [(A["servo L"], c("#6f7f98"), False)]
    plate = [(A["side L"], c("#55585c"), False), (A["tray"], c("#55585c"), False)]
    small = lambda y, l: [(cyl_y(HX, HZ - d, y - l, y, 1.8, 16) + cyl_y(HX, HZ - d, y, y + 1.4, 3.8, 20), steel, False) for d in (8.8, 16.7)]
    one = [(sg, c(SILVER), False), (horn.translate([0, -16, 0]), dark, False)] + small(t.SEAT_Y + 14, 7)
    post = [(F["post L"], c(BONE), False)]; fr = [(F["post L"].translate([0, 16, 0]), c(BONE), False)] + [(m3(x, z, g.OUT + 32, 10), steel, False) for x, z in g.FRAME]
    done = plate + servo + post + [(sg, c(SILVER), False)]
    half = [(b.translate([0, 18, 0]), c(WINE), False), (sg.translate([0, 18, 0]), c(SILVER), False), (F["cap L"].translate([0, 27, 0]), c(SILVER), False), (m3(t.PX, t.PZ, t.GY1 + 44, 10), steel, False)]
    both = [(m, col, e) for m, col, e in done + [(b, c(WINE), False), (F["cap L"], c(SILVER), False), (m3(t.PX, t.PZ, t.GY1 + 2, 9), steel, False)]]
    both += [(m.mirror([0, 1, 0]), col, e) for m, col, e in both if m is not A["tray"]]
    off = lambda m, d: place(m.translate([d, 0, 0]), 76)
    m8 = [(off(cyl_x(e * y, z, t.BACK + 30, t.BACK + 38, 3, 20) + cyl_x(e * y, z, t.BACK + 38, t.BACK + 40, 5.5, 24), 0), steel, False) for y, z in t.SCREWS for e in (1, -1)]
    flat = lambda m: place(m, 0); ph = t.phone().translate([-t.BACK, 0, 0]).rotate([0, 0, 0])
    tilt = t.phone().translate([-t.BACK, 0, -t.LOW]).rotate([0, 14, 0]).translate([t.BACK + 1, 0, t.LOW + 1.5])
    aside = lambda y: t.arm(y).translate([0, -y, -t.PEG]).rotate([180, 0, 0]).translate([0, y, t.PEG])
    rest = both + [(flat(L["cradle"]), c("#3b3d41"), False)]
    asleep = [(m, col, e) for m, col, e in rest if m is not b]
    near = {"box_": ((-34, 30, 48), (46, 78, 104))}
    sheet("gear_mount.png", [
        (one, -128, 14, "1. Horn into the gear's pocket", {}), (plate + servo + fr, 58, 14, "2. New frame, same screws", near), (done, 70, 8, "3. Press Awake: gear's arm straight down", near),
        (plate + servo + post + half, 60, 14, "4. Both gears on together, dot to dot", near), (both + [(off(L["cradle"], 26), c("#3b3d41"), False)] + m8, 28, 22, "5. Cradle on the feet: four M3 x 8", {}),
        ([(L["cradle"].rotate([0, -90, 0]), c("#4a4d52"), False), (tilt.rotate([0, -90, 0]), c("#0c0c0e"), False)] + [(aside(y).rotate([0, -90, 0]), c(WINE), False) for y in (-50, 50)], 208, 34, "6. Phone under the lips, then the arms", {})], size=23)


def main():
    global PARTS
    PARTS = (t.old(), t.new()); near = {"box_": ((-30, 40, 50), (52, 60, 100))}
    sheet("gears.png", [(scene(0, False), 48, 26, "Asleep: flat, screen up", {}), (scene(76), 42, 14, "Awake", {}), (scene(120), 42, 14, "Looking down", {}),
                        (scene(0, False, ("wheel",)), 62, 8, "The gears asleep (wheels hidden)", near), (scene(76, True, ("wheel",)), 62, 8, "Awake: the two dots meet", near), (scene(76), 142, 24, "From behind", {})])
    steps()


if __name__ == "__main__":
    main()
