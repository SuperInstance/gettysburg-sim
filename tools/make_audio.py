#!/usr/bin/env python3
"""Procedural soundscape for gettysburg-sim — NO recordings.

Every sound in assets/audio/ is synthesised here from noise and
oscillators with numpy: musket volleys (clustered broadband pops with
a low thump), artillery (swept-sine boom over lowpassed noise), and a
wind bed with distant fire. The script is the asset, after the
mint_assets.py pattern: the WAVs are a cache, this file is the
source. Licence: MIT, same as the repo (see AUDIO.md).

Run on the Thor (or anywhere with numpy):
    python3 tools/make_audio.py
Writes assets/audio/{volley,artillery,ambient_bed,soundscape_mix}.wav
at 22050 Hz, mono, 16-bit — the rate the sim's runtime loader assumes.
"""
import math
import os
import wave

import numpy as np

SR = 22050
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "audio")
rng = np.random.default_rng(18630702)


def lowpass(x: np.ndarray, alpha: float) -> np.ndarray:
    y = np.empty_like(x)
    acc = 0.0
    for i, v in enumerate(x):
        acc += alpha * (v - acc)
        y[i] = acc
    return y


def musket_pop(n: int) -> np.ndarray:
    """One musket: a broadband crack with a fast decay + low thump."""
    t = np.arange(n) / SR
    crack = rng.standard_normal(n) * np.exp(-t * 55.0)
    crack[: int(0.003 * SR)] *= 2.2  # the snap
    thump_f = rng.uniform(90.0, 140.0)
    thump = np.sin(2 * np.pi * thump_f * t) * np.exp(-t * 22.0) * 0.55
    return crack * 0.8 + thump


def volley(dur: float = 2.6, pops: int = 46, gain: float = 1.0) -> np.ndarray:
    out = np.zeros(int(dur * SR))
    pop = musket_pop(int(0.35 * SR))
    for k in range(pops):
        if k < pops * 0.6:  # the volley proper — one ragged instant
            onset = abs(rng.normal(0.16, 0.055))
        else:  # stragglers and file fire
            onset = rng.uniform(0.3, dur - 0.4)
        i = int(onset * SR)
        g = gain * rng.uniform(0.3, 1.0)
        out[i : i + pop.size] += pop * g
    # powder crackle tail
    tail = rng.standard_normal(out.size) * np.exp(-np.arange(out.size) / SR * 1.4) * 0.05
    return out + tail


def artillery(dur: float = 4.0, gain: float = 1.0, distant: bool = False) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n) / SR
    sweep = np.sin(2 * np.pi * (95.0 - 57.0 * (1 - np.exp(-t * 1.5))) * t)
    boom = sweep * np.exp(-t * (1.1 if distant else 1.7)) * 0.9
    rumble = lowpass(rng.standard_normal(n), 0.012 if distant else 0.03)
    rumble *= np.exp(-t * (0.8 if distant else 1.2)) * (1.4 if distant else 1.0)
    crack = rng.standard_normal(int(0.05 * SR)) * np.exp(-np.arange(int(0.05 * SR)) / SR * 90.0) * (0.1 if distant else 0.4)
    out = boom + rumble
    out[: crack.size] += crack
    return out * gain


def wind_bed(dur: float) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n) / SR
    base = lowpass(rng.standard_normal(n), 0.004)
    gust = 0.65 + 0.35 * np.sin(2 * np.pi * 0.07 * t + 1.0) * np.sin(2 * np.pi * 0.013 * t)
    leaves = lowpass(rng.standard_normal(n), 0.11) * 0.16 * (0.7 + 0.3 * np.sin(2 * np.pi * 0.11 * t + 3.0))
    return base * gust * 1.5 + leaves


def loop_crossfade(x: np.ndarray, fade_s: float = 2.0) -> np.ndarray:
    n = int(fade_s * SR)
    head = x[:n].copy()
    # Blend the tail into the head so the bed loops without a click.
    x[-n:] = x[-n:] * np.linspace(1.0, 0.0, n) + head * np.linspace(0.0, 1.0, n)
    return x


def ambient_bed(dur: float = 60.0) -> np.ndarray:
    out = wind_bed(dur)
    for t0 in (6.0, 19.0, 33.0, 47.0):  # distant guns
        b = artillery(4.0, gain=0.22, distant=True)
        i = int(t0 * SR)
        out[i : i + b.size] += b[: out.size - i]
    for t0 in (12.0, 27.5, 44.0):  # far volley crackle
        v = volley(2.2, pops=22, gain=0.10)
        i = int(t0 * SR)
        out[i : i + v.size] += v[: out.size - i]
    return loop_crossfade(out)


def soundscape_mix(dur: float = 48.0) -> np.ndarray:
    """The capture track: a battle minute, mixed for the dressed tapes."""
    out = wind_bed(dur) * 0.8
    schedule = [
        (2.0, "volley", 0.85), (7.5, "arty", 0.8), (11.0, "volley", 0.55),
        (16.5, "arty", 1.0), (20.0, "volley", 0.95), (26.0, "arty", 0.6),
        (29.5, "volley", 0.7), (35.0, "arty", 0.9), (38.5, "volley", 1.0),
        (43.0, "arty", 0.7),
    ]
    for t0, kind, g in schedule:
        seg = volley(2.6, gain=g) if kind == "volley" else artillery(4.0, gain=g, distant=g < 0.75)
        i = int(t0 * SR)
        out[i : i + seg.size] += seg[: out.size - i]
    return out


def write_wav(name: str, x: np.ndarray) -> None:
    peak = np.max(np.abs(x))
    if peak > 0:
        x = x / peak * 0.89
    pcm = (x * 32767).astype(np.int16)
    path = os.path.join(OUT, name)
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    print(f"{name}: {len(pcm) / SR:.1f}s, {os.path.getsize(path)} bytes")


def main() -> None:
    os.makedirs(OUT, exist_ok=True)
    write_wav("volley.wav", volley())
    write_wav("artillery.wav", artillery())
    write_wav("ambient_bed.wav", ambient_bed())
    write_wav("soundscape_mix.wav", soundscape_mix())
    print("procedural soundscape written to", OUT)


if __name__ == "__main__":
    main()
