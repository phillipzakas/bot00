"""The three versions side by side at one scale, with a mug: python round7/pictures.py"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import numpy as np
from PIL import Image, ImageDraw
import sketch
W, H = 700, 520
ROWS = [("Awake", dict(up=76)), ("Looking down, 120 degrees", dict(up=120, gaze=(.4, -.4))), ("Asleep: face down", dict(up=180, blink=1)), ("From above, asleep", dict(up=180, blink=1))]
SETS = [("phone_mecanum", "iPhone, four mecanum wheels"), ("p4c5_mecanum", "P4C5, four mecanum wheels"), ("p4c5_mini", "P4C5, two servo wheels and a ball")]
img = Image.new("RGB", (3 * (W + 10) - 10, 110 + 4 * (H + 10)), "white"); dr = ImageDraw.Draw(img)
for k, (d, cap) in enumerate(SETS):
    for m in [m for m, v in sys.modules.items() if "round7" in str(getattr(v, "__file__", "")) and m != "__main__"]:
        del sys.modules[m]
    c = sketch.load(os.path.join(HERE, d))
    s = [sketch.shot(c, j) for _, j in ROWS]; lo, hi = sketch.bounds(s[2])
    dr.text((k * (W + 10) + 16, 12), c.NAME, fill=(20, 20, 20), font=sketch.font(42))
    dr.text((k * (W + 10) + 18, 66), "%s.  %d x %d mm, %d high asleep" % (cap, *(hi - lo)), fill=(90, 90, 90), font=sketch.font(23))
    for r, (t, _) in enumerate(ROWS):
        cup = [(sketch.mug(-20, -132), (.75, .74, .72), False)] if r == 0 else []
        q = sketch.render(s[r] + cup, *((-44, 20) if r < 3 else (-90, 88)), W, H, box_=(np.array([-95, -150 if r < 3 else -95, 0]), np.array([95, 95, 140])), margin=1.0)
        ImageDraw.Draw(q).text((14, 10), t, fill=(60, 60, 60), font=sketch.font(22)); img.paste(q, (k * (W + 10), 110 + r * (H + 10)))
img.save(os.path.join(HERE, "all_three.png"))
