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
    drop = tuple(hide) + (() if body else ("hood", "middle", "nose", "tail", "panel")) or ("-",)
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
    m8 = [(off(cyl_x(e * y, z, t.BACK + 32, t.BACK + 38, 3, 20) + cyl_x(e * y, z, t.BACK + 38, t.BACK + 40, 5.5, 24), 0), steel, False) for y, z in t.SCREWS for e in (1, -1)]
    lie = lambda m: m.rotate([0, -90, 0])
    drop = [(lie(L["cradle"]), c("#4a4d52"), False), (lie(t.phone().translate([24, 0, 0])), c("#0c0c0e"), False)] + [(lie(m), c(WINE), False) for m in t.clips(turned=(180, 180)).values()]
    near = {"box_": ((-34, 30, 48), (46, 78, 104))}
    sheet("gear_mount.png", [
        (one, -128, 14, "1. Horn into the gear's pocket", {}), (plate + servo + fr, 58, 14, "2. New frame, same screws", near), (done, 70, 8, "3. Press Awake: gear's arm straight down", near),
        (plate + servo + post + half, 60, 14, "4. Both gears on together, dot to dot", near), (both + [(off(L["cradle"], 26), c("#3b3d41"), False)] + m8, 28, 22, "5. Cradle on the feet: four M3 x 6", {}),
        (drop, 208, 34, "6. Phone in, then turn the four clips", {})], size=23)


def phones():
    """The same cradle with three phones and the piece each one needs, seen from the front."""
    c = lambda h: sketch.rgb(h); (F, L) = PARTS[1]; v = []; lie = lambda m: m.rotate([0, -90, 0])
    screw = lambda y, e: g.cyl_x(y, t.ZC + e * t.PEG, t.TOP + 3.3, t.TOP + 5.3, 5.5, 24)
    for n, title in (("iPhone 17 Pro Max", "iPhone 17 Pro Max: with its end piece"), (t.MOTO, "Moto G Power 5G (2024): with the strip above it"), ("iPhone 14", "iPhone 14: with its spacer, upper clips straight")):
        r = [(lie(L["cradle"]), c("#55585d"), False), (lie(t.phone(n)), c("#0b0b0d"), False)] + [(lie(m), c(WINE), False) for m in t.clips(n).values()] + [(lie(screw(y, e)), c(SILVER), False) for y, e in t.CLIPS]
        v.append((r + [(lie(t.EXTRA[n]()), c("#c9452c"), False)], 0, 62, title, {}))
    sheet("phones.png", v, w=900, h=470, cols=1, size=28)


def main():
    global PARTS
    PARTS = (t.old(), t.new()); near = {"box_": ((-30, 40, 50), (52, 60, 100))}
    sheet("gears.png", [(scene(0, False), 48, 26, "Asleep: flat, screen up", {}), (scene(76), 42, 14, "Awake", {}), (scene(120), 42, 14, "Looking down", {}),
                        (scene(0, False, ("wheel",)), 62, 8, "The gears asleep (wheels hidden)", near), (scene(76, True, ("wheel",)), 62, 8, "Awake: the two dots meet", near), (scene(76), 142, 24, "From behind", {})])
    steps()
    phones()


if __name__ == "__main__":
    main()
