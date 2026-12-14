"""Hours of rain from one short real recording.

The recording is made even in level, its few sharp knocks are softened, and then pieces of it (22-45 s) are laid one after
another in an order that never settles, each melting into the next for 5 s. A piece may run a touch slower or faster and may
have left and right swapped. Only one piece is heard at a time apart from the melts: layers pile up into hiss.

    python -m calm.rain_mix recording.wav out.wav 10800 [from to]      # the usable part of the recording, in seconds
"""
import math
import subprocess
import sys
import wave

import numpy as np

from engine.audio.common import ffmpeg_exe

SR = 48000
MELT = 5.0
TARGET = -20.0                # LUFS


def load(path):
    raw = subprocess.run([ffmpeg_exe(), "-v", "error", "-i", path, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True)
    x = np.frombuffer(raw.stdout, np.float32).reshape(-1, 2).astype(np.float64)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(np.fft.rfft(x, axis=0) * (f ** 4 / (f ** 4 + 40.0 ** 4))[:, None], len(x), axis=0)       # no rumble


def _smooth(v, n):
    k = np.hanning(n + 2)[1:-1]
    return np.convolve(np.pad(v, n // 2, mode="edge"), k / k.sum(), "valid")[:len(v)]


def even(x):
    """Same loudness all through (over ~8 s, so single drops keep their life), and no knock more than 8 dB over its surroundings."""
    h = SR // 100
    n = len(x) // h
    x = x[:n * h]
    fr = x.reshape(n, h, 2)
    g = 1 / np.sqrt(_smooth((fr ** 2).mean((1, 2)), 801))
    at = (np.arange(n) + 0.5) * h
    x = x * np.interp(np.arange(len(x)), at, g)[:, None]
    pk = np.abs(x.reshape(n, h, 2)).max((1, 2))
    med = np.median(np.lib.stride_tricks.sliding_window_view(np.pad(pk, 100, mode="edge"), 201), -1)[:n]
    cap = np.minimum(1, med * 10 ** (8 / 20) / pk)
    cap = np.minimum.reduce([np.roll(cap, j) for j in (-1, 0, 1)])
    return x * np.interp(np.arange(len(x)), at, _smooth(cap, 5))[:, None]


def build(x, dur, seed=7):
    """Yield the rain in blocks of float stereo."""
    r, n, m = np.random.default_rng(seed), int(dur * SR), int(MELT * SR)
    up = np.sin(np.linspace(0, math.pi / 2, m))[:, None]
    done, tail, last = 0, None, []
    while done < n:
        ln, sp = r.uniform(22, 45), r.uniform(0.97, 1.03)
        room = len(x) / SR - (ln + MELT) * sp - 0.1
        for _ in range(60):
            a = r.uniform(0, room)
            if all(abs(a - b) > 14 for b in last[-2:]):
                break
        last.append(a)
        at = (a + np.arange(int((ln + MELT) * SR)) / SR * sp) * SR
        i = at.astype(int)
        f = (at - i)[:, None]
        p = x[i] * (1 - f) + x[i + 1] * f
        if r.random() < 0.5:
            p = p[:, ::-1]
        p = p.copy()
        if tail is not None:
            p[:m] = p[:m] * up + tail * up[::-1]
        tail, p = p[-m:].copy(), p[:-m][:n - done]
        t = (done + np.arange(len(p))) / SR                                    # the rain comes and goes a little
        p *= 10 ** ((0.9 * np.sin(math.tau * t / 227) + 0.7 * np.sin(math.tau * t / 611 + 1)) / 20)[:, None]
        p *= np.clip(t / 2.0, 0, 1)[:, None] * (np.clip((dur - t) / 8.0, 0, 1) ** 1.5)[:, None]
        yield p
        done += len(p)


def write(path, x, dur, gain, seed=7):
    with wave.open(path, "wb") as w:
        w.setnchannels(2), w.setsampwidth(2), w.setframerate(SR)
        for p in build(x, dur, seed):
            y = p * gain
            y = np.where(np.abs(y) > 0.4, np.sign(y) * (0.4 + 0.15 * np.tanh((np.abs(y) - 0.4) / 0.15)), y)      # never a hard peak
            w.writeframes((np.clip(y, -1, 1) * 32767 + np.random.default_rng(1).uniform(-0.5, 0.5, y.shape)).round().astype("<i2").tobytes())


def main(src, out, dur, a=0.0, b=None):
    from engine.audio import mix
    x = load(src)
    x = even(x[int(a * SR):int(b * SR) if b else None])
    write(out, x, 240, 0.05)                           # a short one to set the level
    gain = 0.05 * 10 ** ((TARGET - mix.measure_lufs(out)) / 20)
    write(out, x, dur, gain)
    print(out, dur, "s, gain", round(gain, 4))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], float(sys.argv[3]), *map(float, sys.argv[4:6]))
