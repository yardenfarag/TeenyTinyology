"""Rain built drop by drop (no samples, no hiss).

v1 was filtered noise and sounded like it. Measured against real recordings, what makes rain sound like rain is that
single drops stand out: each is a dry tick that falls 5 dB in the first millisecond, they come in small clusters, and
their loudness varies hugely. So everything here is a sum of separate drops, the far-away rain included.

    rain(dur, kind) -> stereo float array       kind: see KINDS
"""
import math

import numpy as np

from engine.audio.common import SR

KINDS = {
    # near: drops per second that hit close by; spread: how much their loudness varies (lognormal sigma);
    # far: drops per second in the rain behind; far_db: its level against the near drops; body: how much the pane
    # or leaf rings; bright: cutoff range of the ticks (Hz); cluster: 0 even .. 1 strongly in flurries
    # cut: everything above this is softened (the pane of glass between us and the rain)
    "window": dict(near=85, spread=0.80, far=2000, far_db=-4.5, body=0.62, bright=(800, 3400), far_cut=5200, cluster=0.55, room=0.20, cut=2900),
    "window_heavy": dict(near=230, spread=0.72, far=3600, far_db=-2.5, body=0.65, bright=(800, 3800), far_cut=5200, cluster=0.45, room=0.22, cut=3200),
    "leaves": dict(near=130, spread=0.80, far=3600, far_db=2.0, body=0.30, bright=(1500, 5200), far_cut=7000, cluster=0.50, room=0.07, cut=6500),
}


def _shape(x, gain):
    f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(np.fft.rfft(x) * gain(f), len(x))


def _low(fc, order=2):
    return lambda f: 1 / np.sqrt(1 + (f / fc) ** (2 * order))


def _bank(rg, n, bright, body, modes):
    """n different single drops. Small ones are bright and dry, big ones darker with more of the pane in them."""
    out = []
    L = int(0.045 * SR)
    t = np.arange(L) / SR
    for _ in range(n):
        size = rg.random() ** 1.6                                   # 0 small .. 1 fat (rarer)
        fc = math.exp(np.interp(size, [0, 1], [math.log(bright[1]), math.log(bright[0])])) * rg.uniform(0.8, 1.25)
        tick = rg.standard_normal(L) * np.exp(-t / rg.uniform(0.00035, 0.0008 + 0.0009 * size)) * np.clip(t / 0.00012, 0, 1)
        tick = _shape(np.pad(tick, (0, L)), _low(fc, 1))[:L]
        tick /= np.abs(tick).max() + 1e-9
        thud = np.zeros(L)
        for f0 in rg.choice(modes, 6, replace=False):               # the pane answers, damped almost at once
            thud += rg.uniform(0.3, 1) * np.sin(2 * np.pi * f0 * t + rg.uniform(0, 6.3)) * np.exp(-t * rg.uniform(110, 260) * (f0 / 400) ** 0.4)
        thud *= np.clip(t / 0.0007, 0, 1) / (np.abs(thud).max() + 1e-9)
        g = tick + body * (0.45 + 1.0 * size) * thud
        out.append(g * np.clip((L - np.arange(L)) / (0.006 * SR), 0, 1) * (0.6 + 0.9 * size))
    return out


def _curve(rg, n_steps, every, sigma):
    """A slowly wandering positive factor around 1 (one value per 20 ms step, knots `every` seconds apart)."""
    k = int(n_steps * 0.02 / every) + 3
    p = rg.normal(0, sigma, k)
    x = np.linspace(0, n_steps * 0.02 / every, n_steps)
    i = x.astype(int)
    u = x - i
    u = u * u * (3 - 2 * u)
    return np.exp(p[i] * (1 - u) + p[i + 1] * u)


def _scatter(rg, n, bank, rate, spread, width, cluster, gust):
    """Drop the bank's grains at random times; rate wanders with the wind and in flurries."""
    out = np.zeros((n, 2))
    steps = int(n / SR / 0.02) + 1
    r = gust * _curve(rg, steps, 0.35, cluster) * _curve(rg, steps, 0.09, cluster * 0.8)
    counts = rg.poisson(rate * 0.02 * r / r.mean())
    when = np.repeat(np.arange(steps), counts) * 0.02 + rg.random(counts.sum()) * 0.02
    amp = np.minimum(np.exp(rg.normal(0, spread, len(when))), 4.0)       # no drop loud enough to startle a sleeper
    which = rg.integers(len(bank), size=len(when))
    pan = rg.uniform(-width, width, len(when))
    for t, a, w, p in zip(when, amp, which, pan):
        s = bank[w]
        i = int(t * SR)
        d = int(p * 0.0004 * SR)                                    # reaches one ear a touch earlier
        for ch, sg in ((0, -1), (1, 1)):
            j = i + max(0, -sg * d)
            e = min(n, j + len(s))
            if e > j:
                out[j:e, ch] += s[:e - j] * a * math.sqrt(0.5 * (1 + sg * p))
    return out


def _room(rg, x, secs, cut):
    """The little echo of a small room (or, for leaves, of the garden)."""
    m = int(secs * 2.5 * SR)
    t = np.arange(m) / SR
    L = len(x) + m
    out = np.zeros_like(x)
    for ch in range(2):
        ir = _shape(rg.standard_normal(m) * np.exp(-6.9 * t / (2 * secs)) * (t > 0.004), _low(cut, 1))
        ir /= np.sqrt(np.sum(ir ** 2))
        out[:, ch] = np.fft.irfft(np.fft.rfft(x[:, ch], L) * np.fft.rfft(ir, L), L)[:len(x)]
    return out


def rain(dur, kind="window", seed=5):
    k = KINDS[kind]
    rg = np.random.default_rng(seed)
    n = int(dur * SR)
    modes = np.concatenate([rg.uniform(70, 140, 6), rg.uniform(140, 420, 12), rg.uniform(420, 1300, 16)])
    steps = int(dur / 0.02) + 1
    gust = _curve(rg, steps, 7.0, 0.22)
    near = _scatter(rg, n, _bank(rg, 500, k["bright"], k["body"], modes), k["near"], k["spread"], 0.8, k["cluster"], gust)
    far = _scatter(rg, n, _bank(rg, 300, (k["bright"][0] * 0.8, k["bright"][1]), k["body"] * 0.5, modes), k["far"], 0.8, 1.0,
                   k["cluster"] * 0.5, gust)
    far = np.stack([_shape(far[:, ch], _low(k["far_cut"], 1)) for ch in (0, 1)], 1)
    rms = lambda x: np.sqrt(np.mean(x ** 2)) + 1e-12
    x = near / rms(near) + far / rms(far) * 10 ** (k["far_db"] / 20)
    r = _room(rg, x, 0.16 if kind != "leaves" else 0.30, 2200)
    x = x + r / rms(r) * k["room"] * rms(x) * 2
    return np.stack([_shape(x[:, ch], lambda f: f ** 2 / (f ** 2 + 45 ** 2) * _low(k["cut"], 1)(f)) for ch in (0, 1)], 1) * 0.1
