"""Export cast members as see-through looping WebP animations (plus a still PNG-quality WebP) for the website.

Usage: python -m website.export_cast [--only mochi,pip]
Each loop eases forward and back through the pose time, so it never jumps. Output: website/mockup/assets/cast/
"""
import argparse
import math
import os

import cairo
import numpy as np
from PIL import Image

from characters import (biscuit, button, cashew, clover, dilly, dumpling, lime, mochi, nacho, noodle, pancake, peanut, penny, pesto, pip,
                        popcorn, poppy, sprinkle, sprout, teddy, twinkle, waffle, walnut, willow)
from engine import style as styles

OUT = os.path.join(os.path.dirname(__file__), "mockup", "assets", "cast")
C = 1400            # drawing canvas; cropped to what was drawn
FRAMES, FPS = 36, 11
S = math.sin
TAU = math.tau


def _noodle(c, st, t, bl):
    noodle.draw(c, st, noodle.worm_curve((200, 640), (1230, 760), t, amp=230, waves=2.7), 15, 1.0, size=2.3, happy=0.7, blink=bl)


def _noodle_head(c, st, t, bl):
    """The detailed head (three rows of hooks) with Noodle's usual small face on it."""
    ang = math.pi / 2 + 0.08 * S(t * 1.6)
    noodle.draw_scolex(c, st, 700, 700, ang, 7.0, detail=True)
    c.save()
    c.translate(700, 700)
    c.rotate(ang)
    c.scale(7.0, 7.0)
    c.translate(5, 0)
    c.rotate(-ang)
    st.eye(c, -6, -3, 3.6, 0.1 if bl else 1.0)
    st.eye(c, 7, -3, 3.6, 0.1 if bl else 1.0)
    st.blush(c, -10, 5, 3.2, 0.35)
    st.blush(c, 11, 5, 3.2, 0.35)
    st.smile(c, 0.5, 4, 7, k=1.7)
    c.restore()


def _dilly(c, st, t, bl):
    pts = [(300 + 800 * k / 160, 700 + 150 * S(k / 160 * 8.5 - t * 1.5) * min(1, 0.35 + k / 60)) for k in range(161)]
    dilly.draw_along(c, st, pts, 26, happy=0.7, blink=bl, t=t)


# name: (draw(c, st, t, blink), longest side in px)
CAST = {
    "mochi-asleep": (lambda c, st, t, bl: mochi.draw(c, st, 700, 1000, 1.75, eyes=0.0, rest=1.0, breathe=S(t * 1.8), tail=t * 0.8, happy=0.5), 1500),
    "mochi": (lambda c, st, t, bl: mochi.draw(c, st, 700, 1000, 1.6, eyes=0.0 if bl else 1.0, happy=1.0, breathe=S(t * 2), tail=t), 760),
    "biscuit": (lambda c, st, t, bl: biscuit.draw(c, st, 700, 1000, 1.3), 760),
    "pip": (lambda c, st, t, bl: pip.draw(c, st, 700, 900, 2.6, phase=t * 2, happy=0.7, blink=bl, crouch=0.12 + 0.12 * S(t * 2)), 460),
    "pip-larva": (lambda c, st, t, bl: pip.draw_larva(c, st, 1050, 700, 2.2, t * 2, blink=bl), 460),
    "noodle": (_noodle, 760),
    "noodle-head": (_noodle_head, 420),
    "noodle-eggs": (lambda c, st, t, bl: noodle.draw_egg_packet(c, st, 700, 700 + 8 * S(t * 1.6), 150, seed=3), 300),
    "noodle-grain": (lambda c, st, t, bl: noodle.draw_grain(c, st, 700, 700, 6.0, 0.15 * S(t), t * 2), 300),
    "noodle-young": (lambda c, st, t, bl: noodle.draw_cyst(c, st, 700, 700 + 8 * S(t * 1.6), 150, blink=bl), 300),
    "teddy": (lambda c, st, t, bl: teddy.draw(c, st, 700, 900, 2.9, phase=t * 2, walking=True, blink=bl, happy=0.5), 620),
    "teddy-tun": (lambda c, st, t, bl: teddy.draw(c, st, 700, 900, 2.9, tun=1.0), 320),
    "cashew": (lambda c, st, t, bl: cashew.draw(c, st, 700, 700, 6.0, ang=-0.18 + 0.1 * S(t), phase=t * 1.5, happy=0.7, blink=bl), 480),
    "nacho": (lambda c, st, t, bl: nacho.draw(c, st, 760, 700, 3.0, ang=-0.12, phase=t * 1.4, blink=bl, happy=0.8), 520),
    "pesto": (lambda c, st, t, bl: pesto.draw(c, st, 560, 700, 1.9, phase=t * 1.5, blink=bl, happy=0.8, friends=3, squash=0.05 * S(t * 2)), 560),
    "twinkle": (lambda c, st, t, bl: twinkle.draw(c, st, 760, 700, 2.7, ang=-0.15, phase=t, glow=0.55 + 0.45 * S(t * 1.4), blink=bl), 560),
    "popcorn": (lambda c, st, t, bl: popcorn.draw(c, st, 700, 700, 2.4, ang=0.12 * S(t), phase=t * 1.4, blink=bl), 480),
    "lime": (lambda c, st, t, bl: lime.draw(c, st, 700, 700, 2.0, t=t, eyes=0.0 if bl else 1.0), 620),
    "waffle": (lambda c, st, t, bl: waffle.draw(c, st, 700, 700, 2.4, phase=t * 1.5, walk=0.5, blink=bl, happy=0.7), 480),
    "sprinkle": (lambda c, st, t, bl: sprinkle.draw_top(c, st, 700, 700, 3.4, phase=t * 1.6, run=0.4, feel=t * 2, blink=bl, happy=0.6), 480),
    "poppy": (lambda c, st, t, bl: poppy.draw(c, st, 700, 700, 2.3, fly=1.0, phase=t * 3, blink=bl, happy=0.6), 560),
    "peanut": (lambda c, st, t, bl: peanut.draw(c, st, 700, 900, 3.2, phase=t * 2, wiggle=t * 2.4, happy=0.7, walking=False, blink=bl, shadow=False), 560),
    "button": (lambda c, st, t, bl: button.draw(c, st, 700, 900, 2.6, phase=t * 1.4, blink=bl, happy=0.6), 520),
    "willow": (lambda c, st, t, bl: willow.draw(c, st, 700, 700, 3.0, ang=-math.pi / 2 + 0.15, grown=0.15, phase=t * 1.4, blink=bl, happy=0.7), 420),
    "dilly": (_dilly, 680),
    "penny": (lambda c, st, t, bl: penny.draw(c, st, 700, 700, 3.4, threads=0.9, t=t, blink=1.0 if bl else 0.0), 560),
    "dumpling": (lambda c, st, t, bl: dumpling.draw(c, st, 700, 700, 2.0, phase=t * 1.3, flap=0.8, eye=0.0 if bl else 1.0), 720),
    "clover": (lambda c, st, t, bl: clover.draw(c, st, 660, 1150, 1.5, graze=0.0, chew=t * 2.4, tail=t * 1.4, ear=0.3 * S(t * 2), blink=bl, happy=0.6, breathe=S(t * 2)), 900),
    "pancake": (lambda c, st, t, bl: pancake.draw(c, st, 700, 1250, 1.0, chew=t * 2.2, blink=1.0 if bl else 0.0, tail=0.3 * S(t * 2), breathe=S(t * 1.8)), 820),
    "penny-cut": (lambda c, st, t, bl: penny.draw(c, st, 700, 700, 3.4, cut=1.0, t=t, blink=1.0 if bl else 0.0), 620),
    "penny-pile": (lambda c, st, t, bl: penny.draw_pile(c, st, 700, 1000, 1.3), 1100),
    "squid-below-dark": (lambda c, st, t, bl: dumpling.draw_below(c, st, 700, 700, 2.0, phase=t * 1.3, glow=0.0), 620),
    "squid-below-lit": (lambda c, st, t, bl: dumpling.draw_below(c, st, 700, 700, 2.0, phase=t * 1.3, glow=1.0), 620),
    "sprout": (lambda c, st, t, bl: sprout.draw(c, st, 700, 700, 2.2, phase=t * 3, blink=bl, happy=0.6), 620),
    "walnut-asleep": (lambda c, st, t, bl: walnut.draw(c, st, 700, 900, 1.8, pose=walnut.POSES.get("curl") or walnut.POSES.get("ball") or list(walnut.POSES.values())[-1], fat=0.9, sleepy=1.0, breathe=S(t * 1.5)), 520),
}


def frame(fn, st, t, bl):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, C, C)
    c = cairo.Context(surf)
    fn(c, st, t, bl)
    surf.flush()
    a = np.ndarray((C, C, 4), np.uint8, surf.get_data()).copy()
    al = a[..., 3:4].astype(np.float32)
    rgb = np.where(al > 0, a[..., :3][..., ::-1] * 255.0 / np.maximum(al, 1), 0).clip(0, 255).astype(np.uint8)
    return Image.fromarray(np.dstack([rgb, a[..., 3]]), "RGBA")


def export(name):
    fn, side = CAST[name]
    st = styles.get("illustrated")
    span = 2.6
    frames = []
    for i in range(FRAMES):
        t = 1.0 + span * 0.5 * (1 - math.cos(TAU * i / FRAMES))
        frames.append(frame(fn, st, t, i == 25))
    boxes = [f.getchannel("A").point(lambda v: 255 if v > 6 else 0).getbbox() for f in frames]
    box = (max(0, min(b[0] for b in boxes) - 6), max(0, min(b[1] for b in boxes) - 6),
           min(C, max(b[2] for b in boxes) + 6), min(C, max(b[3] for b in boxes) + 6))
    k = min(1.0, side / max(box[2] - box[0], box[3] - box[1]))
    size = (round((box[2] - box[0]) * k), round((box[3] - box[1]) * k))
    frames = [f.crop(box).resize(size, Image.LANCZOS) for f in frames]
    frames[0].save(os.path.join(OUT, f"{name}-still.webp"), quality=90, method=6)
    path = os.path.join(OUT, f"{name}.webp")
    frames[0].save(path, save_all=True, append_images=frames[1:], duration=round(1000 / FPS), loop=0, quality=62, alpha_quality=60, method=4)
    edge = [s for s, hit in zip("left top right bottom".split(), (box[0] == 0, box[1] == 0, box[2] == C, box[3] == C)) if hit]
    print(f"{name:14s} {size[0]}x{size[1]}  {os.path.getsize(path) // 1024} KB {'CUT OFF: ' + ','.join(edge) if edge else ''}", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--only")
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    for n in (a.only.split(",") if a.only else CAST):
        try:
            export(n)
        except Exception as e:  # keep going: one bad pose shouldn't stop the rest
            print(f"{n}: FAILED {type(e).__name__}: {e}", flush=True)
