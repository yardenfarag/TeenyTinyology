"""Wolf howls for this episode, synthesised (engine/audio is shared and has none).

A howl is one long clear note: it slides up, holds with a slight waver, then sinks. Real ones sit around 150-800 Hz with a
few overtones. Importing this module adds "howl" and "howl_pair" to the shared sound library for this run only.
"""
import numpy as np

from engine.audio import sfx
from engine.audio.common import SR, tv


def _voice(d, top, seed):
    t = tv(d)
    r = np.random.default_rng(seed)
    f = np.interp(t / d, [0, .10, .22, .55, .80, 1], [.55, .80, 1.0, .97, .88, .62]) * top
    f = np.convolve(np.pad(f, 2000, mode="edge"), np.ones(4001) / 4001, "valid")[:len(t)]
    f = f * (1 + 0.006 * np.sin(2 * np.pi * 4.6 * t + r.uniform(0, 6)) * np.clip(t / d * 2, 0, 1))
    ph = 2 * np.pi * np.cumsum(f) / SR
    tone = sum(a * np.sin(k * ph) for k, a in ((1, 1.0), (2, .34), (3, .13), (4, .04)))
    breath = r.standard_normal(len(t))
    breath = np.convolve(breath, np.ones(24) / 24, "same") * 0.10
    env = np.interp(t / d, [0, .12, .5, .8, 1], [0, .75, 1, .6, 0]) ** 1.3
    return (tone + breath) * env


def _open_air(x, tail=1.0):
    """A few soft, late, duller echoes: a wide valley at night."""
    out = np.concatenate([x, np.zeros(int(tail * SR))])
    for delay, g, n in ((.23, .22, 30), (.47, .13, 60), (.81, .07, 90)):
        k = int(delay * SR)
        e = np.convolve(x, np.ones(n) / n, "same") * g
        out[k:k + len(e)] += e[:len(out) - k]
    return out / (np.abs(out).max() + 1e-9)


def howl(d=2.6, top=430.0):
    return _open_air(_voice(d, top, 3))


def howl_pair():
    """Barley calls; a second wolf, far off and higher, answers. Quiet, because a silent beat plays at gain 0.5."""
    a, b = howl(2.0, 420.0), howl(1.35, 560.0) * 0.45
    i, k = int(0.45 * SR), int(1.80 * SR)                    # he breathes in and lifts his head first (s_howl)
    out = np.zeros(max(i + len(a), k + len(b)))
    out[i:i + len(a)] += a
    out[k:k + len(b)] += b
    return 0.22 * out / np.abs(out).max()


sfx.LIB["howl"] = howl
sfx.LIB["howl_pair"] = howl_pair
