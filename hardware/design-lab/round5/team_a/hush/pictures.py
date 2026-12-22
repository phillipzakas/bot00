"""Two extras for Hush. Run after sketch.py --clip, from the design-lab folder:  python round5/team_a/hush/pictures.py
clip.gif again, with a palette that keeps the small red point (sketch.py's 96 colours drop it), and dim_room.png: the same model in a dim room."""
import math
import os
import sys
import mujoco
import numpy as np
from PIL import Image, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".."))
import sketch
c = sketch.load(HERE)


def clip():
    plain = Image.Image.quantize

    def keep_red(im, colors=256, **k):
        pal = plain(im, 90).getpalette()[:270] + [255, 40, 20, 235, 50, 35, 200, 70, 55, 160, 80, 70, 60, 14, 12, 120, 30, 25]
        p = Image.new("P", (1, 1))
        p.putpalette(pal + pal[:3] * (256 - len(pal) // 3))
        return plain(im, palette=p, dither=0)
    Image.Image.quantize = keep_red
    sketch.clip(c, HERE)
    Image.Image.quantize = plain


def dusk(joints, azim, elev, w, h, look, dist):
    scene = c.pose(**joints).moved({})
    xml = sketch._studio_xml([(s, tuple(min(1, 1.42 * v) for v in col) if g else col, g) for s, col, g in scene], w, h)
    xml = xml.replace('ambient="0.10 0.10 0.10" diffuse="0.05 0.05 0.05"', 'ambient="0.02 0.02 0.025" diffuse="0.01 0.01 0.01"').replace('rgba="0.90 0.90 0.895 1"', 'rgba="0.55 0.56 0.60 1"')
    m = mujoco.MjModel.from_xml_string(xml)
    d = mujoco.MjData(m)
    cam = mujoco.MjvCamera()
    cam.lookat[:] = np.array(look) / 100
    cam.distance, cam.azimuth, cam.elevation = dist, azim + 180, -elev
    r = mujoco.Renderer(m, h, w)
    acc = np.zeros((h, w, 3))
    lamps = sketch._lamps(40, 24, azim)
    for e, k in lamps:
        m.light_pos[0], m.light_dir[0] = e * 9.0, -e
        m.light_diffuse[0] = np.array([0.80, 0.86, 1.0]) * 0.42 * k * len(lamps) / 1.12
        mujoco.mj_forward(m, d)
        r.update_scene(d, cam)
        acc += r.render().astype(float) / len(lamps)
    r.enable_segmentation_rendering()
    r.update_scene(d, cam)
    seg = r.render()[..., 0]
    r.close()
    wall = np.median(acc[np.roll(seg < 0, 12, axis=0) & (seg >= 0)], axis=0) if (seg < 0).any() else acc[0, 0]
    acc[seg < 0] = wall
    img = Image.fromarray(np.clip(acc, 0, 255).astype(np.uint8))
    hot = Image.fromarray(np.where(acc.max(axis=2, keepdims=True) > 140, acc, 0).clip(0, 255).astype(np.uint8))
    out = np.asarray(img, float)
    for s, k in ((5, 0.10), (30, 0.16)):                            # a little glare, as a camera would show
        out = out + k * np.asarray(hot.filter(ImageFilter.GaussianBlur(s)), float)
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


if __name__ == "__main__":
    if "--dusk" not in sys.argv:
        clip()
    a = dusk(dict(up=76), -38, 22, 1100, 800, (0, 0, 58), 8.6)
    b = dusk(dict(up=48, wake=0.0, blink=1.0), 142, 26, 1100, 800, (0, 0, 50), 8.6)
    im = Image.new("RGB", (2210, 800), "white")
    im.paste(a, (0, 0)); im.paste(b, (1110, 0))
    im.save(os.path.join(HERE, "dim_room.png"))
