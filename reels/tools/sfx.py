#!/usr/bin/env python3
"""
Reels Studio - synthesized sound-effect library + cue mixer.

Every sound is generated from scratch (no samples), so there are no
licensing issues and the library can be regenerated anytime.

Usage:
  python3 tools/sfx.py                      # (re)build the SFX library into sfx/
  python3 tools/sfx.py mix cues.json out.wav DURATION
      cues.json = [{"t": 1.25, "sfx": "whoosh", "gain": 0.8, "pan": 0}, ...]
"""
import json
import os
import sys

import numpy as np
from scipy import signal
from scipy.io import wavfile

SR = 48000
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SFX_DIR = os.path.join(ROOT, "sfx")
rng = np.random.default_rng(7)


# ---------------------------------------------------------------- helpers
def t_axis(dur):
    return np.arange(int(SR * dur)) / SR


def env_adsr(n, a=0.005, d=0.1, s=0.0, r=0.05, curve=3.0):
    """Exponential-ish envelope of length n samples."""
    out = np.zeros(n)
    A, D, R = int(a * SR), int(d * SR), int(r * SR)
    A = max(A, 1)
    out[:A] = np.linspace(0, 1, A) ** 0.5
    end_d = min(n, A + D)
    if end_d > A:
        x = np.linspace(0, 1, end_d - A)
        out[A:end_d] = s + (1 - s) * (1 - x) ** curve
    if end_d < n:
        out[end_d:] = s
    if R > 0 and s > 0:
        out[-R:] *= np.linspace(1, 0, R)
    return out


def bandpass_sweep(noise, f_start, f_end, q=2.0, steps=64):
    """Time-varying band-pass on noise (block-wise, crossfaded)."""
    n = len(noise)
    out = np.zeros(n)
    block = n // steps + 1
    freqs = np.geomspace(f_start, f_end, steps)
    win = np.hanning(block * 2)
    for i, f in enumerate(freqs):
        lo = max(20, f / (1 + 1 / q))
        hi = min(SR / 2 - 100, f * (1 + 1 / q))
        sos = signal.butter(2, [lo, hi], btype="band", fs=SR, output="sos")
        s0 = max(0, i * block - block // 2)
        s1 = min(n, s0 + block * 2)
        seg = signal.sosfilt(sos, noise[s0:s1])
        out[s0:s1] += seg * win[: s1 - s0]
    return out


def lowpass(x, f, order=4):
    return signal.sosfilt(signal.butter(order, f, btype="low", fs=SR, output="sos"), x)


def highpass(x, f, order=2):
    return signal.sosfilt(signal.butter(order, f, btype="high", fs=SR, output="sos"), x)


def norm(x, peak=0.9):
    m = np.max(np.abs(x)) or 1
    return x / m * peak


def reverb(x, decay=1.2, mix=0.25):
    """Cheap algorithmic reverb: convolve with decaying noise tail."""
    n = int(SR * decay)
    ir = rng.standard_normal(n) * np.exp(-np.linspace(0, 6, n))
    ir = lowpass(ir, 6000)
    ir /= np.sum(np.abs(ir)) / 8
    wet = signal.fftconvolve(x, ir)
    wet = np.pad(wet, (0, max(0, len(x) + n - len(wet))))[: len(x) + n]
    dry = np.concatenate([x, np.zeros(n)])
    return dry * (1 - mix) + norm(wet, np.max(np.abs(x))) * mix


def stereo(x, width=0.0):
    """Mono -> stereo with optional Haas widening."""
    d = int(0.012 * SR * width)
    l = x
    r = np.concatenate([np.zeros(d), x])[: len(x)] if d else x
    return np.stack([l, r], axis=1)


# ---------------------------------------------------------------- sounds
def whoosh(dur=0.45, f0=300, f1=5000):
    n = int(SR * dur)
    x = bandpass_sweep(rng.standard_normal(n), f0, f1, q=1.6)
    e = np.sin(np.linspace(0, np.pi, n)) ** 2.2
    return norm(reverb(x * e, 0.6, 0.2), 0.8)


def whoosh_down(dur=0.5):
    return whoosh(dur, 6000, 250)


def swish(dur=0.18):
    n = int(SR * dur)
    x = bandpass_sweep(rng.standard_normal(n), 1500, 9000, q=2.5, steps=24)
    e = np.sin(np.linspace(0, np.pi, n)) ** 3
    return norm(x * e, 0.7)


def pop(f=900):
    t = t_axis(0.12)
    freq = f * np.exp(-t * 30) + f * 0.45
    ph = 2 * np.pi * np.cumsum(freq) / SR
    x = np.sin(ph) * np.exp(-t * 45)
    click = rng.standard_normal(len(t)) * np.exp(-t * 900) * 0.3
    return norm(x + click, 0.75)


def tick():
    t = t_axis(0.04)
    x = highpass(rng.standard_normal(len(t)), 3000) * np.exp(-t * 300)
    x += np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 200) * 0.5
    return norm(x, 0.55)


def hit():
    """Cinematic impact: sub thump + noise crack + tail."""
    t = t_axis(1.6)
    freq = 140 * np.exp(-t * 18) + 42
    sub = np.sin(2 * np.pi * np.cumsum(freq) / SR) * np.exp(-t * 3.2)
    crack = lowpass(rng.standard_normal(len(t)), 3500) * np.exp(-t * 28)
    body = np.tanh(sub * 2.2) * 0.9 + crack * 0.6
    return norm(reverb(body, 1.4, 0.3), 0.95)


def boom():
    """Deep sub drop for the big reveal."""
    t = t_axis(2.4)
    freq = 90 * np.exp(-t * 2.5) + 30
    sub = np.sin(2 * np.pi * np.cumsum(freq) / SR) * np.exp(-t * 1.6)
    return norm(np.tanh(sub * 3), 0.95)


def riser(dur=1.6):
    n = int(SR * dur)
    t = np.arange(n) / SR
    noise = bandpass_sweep(rng.standard_normal(n), 400, 9000, q=3, steps=80)
    freq = np.geomspace(180, 1400, n)
    tone = signal.sawtooth(2 * np.pi * np.cumsum(freq) / SR) * 0.15
    tone = lowpass(tone, 5000)
    e = (t / dur) ** 2.5
    return norm((noise + tone) * e, 0.8)


def glitch(dur=0.35):
    n = int(SR * dur)
    x = np.zeros(n)
    i = 0
    while i < n:
        seg = int(SR * rng.uniform(0.01, 0.045))
        kind = rng.integers(0, 3)
        tt = np.arange(seg) / SR
        if kind == 0:
            s = signal.square(2 * np.pi * rng.uniform(80, 900) * tt) * 0.5
        elif kind == 1:
            s = rng.standard_normal(seg) * 0.6
        else:
            s = np.zeros(seg)
        x[i : i + seg] = s[: max(0, min(seg, n - i))]
        i += seg
    x = np.round(x * 6) / 6  # bitcrush
    return norm(highpass(x, 120), 0.6)


def ding():
    """Generic phone notification chime (original, two-tone)."""
    t = t_axis(0.9)
    a = np.sin(2 * np.pi * 1318.5 * t) * np.exp(-t * 6)
    b = np.zeros_like(t)
    off = int(0.11 * SR)
    tb = t[: len(t) - off]
    b[off:] = np.sin(2 * np.pi * 1760 * tb) * np.exp(-tb * 5)
    x = a + b + 0.25 * np.sin(2 * np.pi * 2637 * t) * np.exp(-t * 12)
    return norm(reverb(x, 0.8, 0.2), 0.6)


def buzz():
    """Phone vibration buzz."""
    t = t_axis(0.42)
    x = signal.square(2 * np.pi * 150 * t) * (0.6 + 0.4 * np.sin(2 * np.pi * 25 * t))
    x = lowpass(x, 900)
    e = np.ones_like(t)
    e[: int(0.01 * SR)] = np.linspace(0, 1, int(0.01 * SR))
    e[-int(0.04 * SR):] = np.linspace(1, 0, int(0.04 * SR))
    return norm(x * e, 0.6)


def heartbeat():
    t = t_axis(0.9)
    def thump(d):
        tt = np.clip(t - d, 0, None)
        return np.sin(2 * np.pi * 55 * tt) * np.exp(-tt * 18) * (t >= d)
    return norm(lowpass(thump(0) + 0.7 * thump(0.22), 200), 0.9)


def type_key():
    t = t_axis(0.05)
    x = highpass(rng.standard_normal(len(t)), 1800) * np.exp(-t * 160)
    return norm(x, 0.4)


def shutter():
    t = t_axis(0.18)
    a = highpass(rng.standard_normal(len(t)), 2000) * np.exp(-t * 120)
    b = np.roll(a, int(0.07 * SR)) * 0.8
    return norm(a + b, 0.6)


def counter_tick():
    t = t_axis(0.03)
    return norm(np.sin(2 * np.pi * 3200 * t) * np.exp(-t * 260), 0.35)


def drone(dur=30.0):
    """Dark tension bed (very low in the mix)."""
    t = t_axis(dur)
    x = sum(
        np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) * a
        for f, a in [(55, 1), (55.4, 0.7), (82.4, 0.35), (110.3, 0.2)]
    )
    x *= 0.75 + 0.25 * np.sin(2 * np.pi * 0.25 * t)
    air = lowpass(rng.standard_normal(len(t)), 600) * 0.15
    return norm(x + air, 0.5)


def warm_pad(dur=10.0):
    """Hopeful major pad for the turn/CTA."""
    t = t_axis(dur)
    notes = [261.63, 329.63, 392.0, 523.25]
    x = sum(np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 2.003 * t) for f in notes)
    x = lowpass(x, 2500)
    e = np.minimum(1, t / 1.2) * np.minimum(1, (dur - t) / 1.5)
    return norm(reverb(x * e, 2.0, 0.35), 0.45)


# ---------------------------------------------------------------- recharge-card sounds
def scratch(dur=3.2, strokes=14):
    """Coin scraping a latex scratch panel: grainy, gritty strokes."""
    n = int(SR * dur)
    t = t_axis(dur)
    noise = rng.standard_normal(n)
    grit = highpass(noise, 1800) * (rng.random(n) < 0.18)  # crackly flakes
    body = bandpass_sweep(noise, 2400, 3600, q=1.4, steps=32)
    # back-and-forth stroke envelope
    stroke = 0.5 - 0.5 * np.cos(2 * np.pi * strokes / dur * t)
    stroke = stroke ** 0.7 * (0.75 + 0.25 * rng.random(n))
    e = np.minimum(1, t / 0.05) * np.minimum(1, (dur - t) / 0.15)
    return norm((body * 1.2 + grit * 0.5) * stroke * e, 0.7)


def phone_key(f=1350.0):
    """Short square-ish beep of a 2000s keypad phone."""
    t = t_axis(0.09)
    x = np.sign(np.sin(2 * np.pi * f * t)) * 0.6 + np.sin(2 * np.pi * f * t) * 0.4
    x = lowpass(x, 5000) * env_adsr(len(t), 0.002, 0.07, 0, 0)
    click = highpass(rng.standard_normal(len(t)), 3000) * np.exp(-t * 900) * 0.4
    return norm(x + click, 0.45)


def loading_blip():
    t = t_axis(0.06)
    return norm(np.sin(2 * np.pi * 2200 * t) * np.exp(-t * 80), 0.3)


def success_chime():
    """Original 4-note rising chime (not any brand's jingle)."""
    notes = [784, 988, 1175, 1568]
    out = np.zeros(int(SR * 1.2))
    for i, f in enumerate(notes):
        t = t_axis(0.5)
        tone = (np.sign(np.sin(2 * np.pi * f * t)) * 0.35 + np.sin(2 * np.pi * f * t)) * np.exp(-t * 7)
        s = int(SR * 0.085 * i)
        out[s:s + len(t)] += lowpass(tone, 4500)
    return norm(reverb(out, 0.7, 0.15), 0.55)


def sms_tone():
    out = np.zeros(int(SR * 0.5))
    for s in (0, 0.16):
        t = t_axis(0.11)
        tone = np.sin(2 * np.pi * 1900 * t) + 0.5 * np.sin(2 * np.pi * 3800 * t)
        i = int(SR * s)
        out[i:i + len(t)] += tone * env_adsr(len(t), 0.003, 0.1, 0, 0, 1.5)
    return norm(out, 0.45)


def projector(dur=4.0):
    """16mm projector rattle under the title card."""
    t = t_axis(dur)
    clicks = (np.sin(2 * np.pi * 24 * t) > 0.92).astype(float)
    x = lowpass(clicks * rng.standard_normal(len(t)), 3000) + 0.15 * lowpass(rng.standard_normal(len(t)), 400)
    e = np.minimum(1, t / 0.4) * np.minimum(1, (dur - t) / 0.6)
    return norm(x * e, 0.35)


def room_tone(dur=15.0):
    """Afternoon room: soft air + a distant ceiling fan wobble."""
    t = t_axis(dur)
    air = lowpass(rng.standard_normal(len(t)), 900) * (0.8 + 0.2 * np.sin(2 * np.pi * 2.1 * t))
    e = np.minimum(1, t / 1.0) * np.minimum(1, (dur - t) / 1.5)
    return norm(air * e, 0.25)


def _piano(f, dur=2.6):
    t = t_axis(dur)
    x = np.zeros(len(t))
    for h, a in enumerate([1, 0.45, 0.22, 0.12, 0.06], start=1):
        x += a * np.sin(2 * np.pi * f * h * (1 + 0.0004 * h * h) * t) * np.exp(-t * (1.6 + h * 0.9))
    hammer = lowpass(rng.standard_normal(len(t)), 2500) * np.exp(-t * 120) * 0.05
    return lowpass(x + hammer, 4200) * np.minimum(1, t / 0.004)


def score_nostalgia(dur=70.0, bpm=76, full_from=14.5):
    """Original felt-piano + pad score for 'The ₹10 Ritual'.
    0-15 s sparse (hook), 15 s+ full (documentary), last bars ring out."""
    n = int(SR * dur)
    out = np.zeros(n + SR * 4)
    pad_bus = np.zeros_like(out)
    beat = 60 / bpm
    bar = beat * 4
    mid = lambda m: 440 * 2 ** ((m - 69) / 12)
    # D  A  Bm  G   (I V vi IV) - voicings as MIDI notes
    chords = [[50, 62, 66, 69], [45, 61, 64, 69], [47, 62, 66, 71], [43, 62, 67, 71]]
    arp_pat = [1, 2, 3, 2, 1, 3, 2, 3]
    melody = {4: [78, 76, 74], 5: [73, 76], 6: [74, 78, 81], 7: [79, 78, 74],
              8: [78, 76, 74], 9: [73, 69], 10: [74, 76, 78], 11: [79, 74],
              12: [81, 78, 76], 13: [76, 73], 14: [78, 74, 71], 15: [74],
              16: [78, 76, 74], 17: [73, 76], 18: [74]}
    nbars = int(dur / bar) + 1
    for b in range(nbars):
        t0 = b * bar
        ch = chords[b % 4]
        full = t0 >= full_from - 0.01
        end = t0 >= dur - bar * 1.5
        # piano arpeggio (8ths); sparse in hook = quarter notes, softer
        step = beat / 2
        for k in range(8):
            if not full and k % 2:
                continue
            if end and k > 0:
                break
            note = ch[arp_pat[k]] + (12 if full and k in (3, 6) else 0)
            s = int(SR * (t0 + k * step))
            if s >= n:
                break
            p = _piano(mid(note)) * (0.33 if full else 0.24) * (1.15 if k == 0 else 1)
            out[s:s + len(p)] += p[: len(out) - s]
        # bass note
        s = int(SR * t0)
        if s < n:
            p = _piano(mid(ch[0]), 3.5) * (0.5 if full else 0.3)
            out[s:s + len(p)] += p[: len(out) - s]
        # melody line (top), only in the documentary part
        if full and b in melody:
            notes = melody[b]
            for j, m in enumerate(notes):
                s = int(SR * (t0 + j * bar / len(notes)))
                if s < n:
                    p = _piano(mid(m), 3.0) * 0.36
                    out[s:s + len(p)] += p[: len(out) - s]
        # pad
        if full:
            tt = t_axis(bar + 0.6)
            pad = sum(np.sin(2 * np.pi * mid(m) * tt) + 0.5 * np.sin(2 * np.pi * mid(m) * 1.003 * tt) for m in ch[1:])
            pad *= np.minimum(1, tt / 0.6) * np.minimum(1, (bar + 0.6 - tt) / 0.6) * 0.06
            s = int(SR * t0)
            if s < n:
                pad_bus[s:s + len(pad)] += lowpass(pad, 1800)[: len(out) - s]
    x = out + pad_bus
    x = reverb(x, 2.4, 0.35)[:n]
    fade = int(SR * 3)
    x[-fade:] *= np.linspace(1, 0, fade)
    return norm(x, 0.8)



# ---------------------------------------------------------------- documentary (recharge-doc) sounds
def scratch_long():
    return scratch(5.4, 22)


def shimmer(dur=1.6):
    """Sparkling grains as the digit turns into light."""
    n = int(SR * dur)
    out = np.zeros(n)
    for _ in range(90):
        f = rng.uniform(2500, 7000)
        t0 = rng.uniform(0, dur - 0.2)
        t = t_axis(0.18)
        g = np.sin(2 * np.pi * f * t) * np.exp(-t * rng.uniform(18, 40))
        i = int(SR * t0)
        out[i:i + len(g)] += g * rng.uniform(0.2, 1)
    e = np.minimum(1, t_axis(dur) / 0.3)
    return norm(reverb(out * e, 1.2, 0.35), 0.5)


def server_hum(dur=13.0):
    t = t_axis(dur)
    hum = sum(np.sin(2 * np.pi * f * t) * a for f, a in ((100, 0.5), (200, 0.25), (300, 0.12), (1200, 0.02)))
    fans = lowpass(rng.standard_normal(len(t)), 1800) * 0.35
    ticks = (rng.random(len(t)) < 0.0008) * rng.standard_normal(len(t)) * 0.4
    e = np.minimum(1, t / 0.8) * np.minimum(1, (dur - t) / 0.8)
    return norm((hum * 0.3 + fans + highpass(ticks, 4000)) * e, 0.45)


def press_loop(dur=10.0, bpm=152):
    """Rotary press: rhythmic roller thumps + metallic clatter + motor whine."""
    t = t_axis(dur)
    out = 0.15 * np.sin(2 * np.pi * 55 * t) + 0.06 * np.sin(2 * np.pi * 220 * t + 2 * np.sin(2 * np.pi * 3 * t))
    beat = 60 / bpm
    k = 0
    while k * beat < dur:
        i = int(SR * k * beat)
        tt = t_axis(0.12)
        thump = np.sin(2 * np.pi * 90 * tt) * np.exp(-tt * 40) * (1.0 if k % 2 == 0 else 0.6)
        clank = highpass(rng.standard_normal(len(tt)), 2500) * np.exp(-tt * 60) * 0.5
        out[i:i + len(tt)] += (thump + clank)[: len(out) - i]
        k += 1
    e = np.minimum(1, t / 0.5) * np.minimum(1, (dur - t) / 0.6)
    return norm(lowpass(out, 6000) * e, 0.6)


def printhead(dur=2.4):
    t = t_axis(dur)
    x = np.sign(np.sin(2 * np.pi * 38 * t)) * highpass(rng.standard_normal(len(t)), 3000) * 0.4 + 0.2 * np.sin(2 * np.pi * 2400 * t) * (np.sin(2 * np.pi * 19 * t) > 0)
    e = np.minimum(1, t / 0.1) * np.minimum(1, (dur - t) / 0.2)
    return norm(x * e, 0.4)


def chop():
    t = t_axis(0.6)
    swish = bandpass_sweep(rng.standard_normal(len(t)), 5000, 900, q=1.5, steps=24) * np.exp(-t * 6) * 0.5
    thud = np.sin(2 * np.pi * 70 * t) * np.exp(-t * 18)
    clank = highpass(rng.standard_normal(len(t)), 1500) * np.exp(-t * 30) * 0.6
    return norm(reverb(swish + thud + clank, 0.5, 0.15), 0.85)


def truck(dur=4.0):
    t = t_axis(dur)
    eng = sum(np.sin(2 * np.pi * f * t * (1 + 0.02 * np.sin(2 * np.pi * 0.5 * t))) * a for f, a in ((42, 0.6), (84, 0.3), (126, 0.15)))
    road = lowpass(rng.standard_normal(len(t)), 500) * 0.4
    e = np.sin(np.pi * t / dur) ** 0.7
    return norm((eng + road) * e, 0.55)


def city_amb(dur=14.0):
    """Indian street bed: traffic wash, distant two-tone horns, a cycle bell."""
    t = t_axis(dur)
    wash = lowpass(rng.standard_normal(len(t)), 700) * 0.5 + highpass(lowpass(rng.standard_normal(len(t)), 3000), 800) * 0.08
    out = wash.copy()
    for t0, f in ((1.2, 420), (4.5, 380), (8.1, 460), (11.0, 400)):
        tt = t_axis(0.45)
        horn = (np.sign(np.sin(2 * np.pi * f * tt)) * 0.5 + np.sign(np.sin(2 * np.pi * f * 1.26 * tt)) * 0.5)
        horn = lowpass(horn, 2500) * np.minimum(1, tt / 0.02) * np.minimum(1, (0.45 - tt) / 0.05) * 0.18
        i = int(SR * t0); out[i:i + len(tt)] += horn
    tt = t_axis(0.9)
    bell = (np.sin(2 * np.pi * 2900 * tt) + 0.5 * np.sin(2 * np.pi * 4100 * tt)) * np.exp(-tt * 5) * 0.2
    i = int(SR * 6.3); out[i:i + len(tt)] += bell
    e = np.minimum(1, t / 1.0) * np.minimum(1, (dur - t) / 1.0)
    return norm(reverb(out * e, 1.5, 0.25)[: len(t)], 0.45)


def card_slide():
    t = t_axis(0.5)
    x = bandpass_sweep(rng.standard_normal(len(t)), 1800, 3500, q=2, steps=20) * np.sin(np.pi * t / 0.5) ** 0.6
    return norm(x, 0.45)


DTMF = {"1": (697, 1209), "2": (697, 1336), "3": (697, 1477), "4": (770, 1209), "5": (770, 1336), "6": (770, 1477),
        "7": (852, 1209), "8": (852, 1336), "9": (852, 1477), "*": (941, 1209), "0": (941, 1336), "#": (941, 1477)}


def dtmf(key):
    lo, hi = DTMF[key]
    t = t_axis(0.13)
    x = np.sin(2 * np.pi * lo * t) + np.sin(2 * np.pi * hi * t)
    click = highpass(rng.standard_normal(len(t)), 3000) * np.exp(-t * 600) * 0.6
    return norm(x * np.minimum(1, t / 0.004) * np.minimum(1, (0.13 - t) / 0.02) + click, 0.4)


def dial_burst():
    """Network tone after pressing call."""
    t = t_axis(0.9)
    x = (np.sin(2 * np.pi * 425 * t)) * ((t % 0.3) < 0.18)
    return norm(lowpass(x, 3000) * 0.8, 0.35)


def coin_clink():
    f = rng.uniform(2800, 4200)
    t = t_axis(0.35)
    x = sum(np.sin(2 * np.pi * f * m * t) * a * np.exp(-t * d) for m, a, d in ((1, 1, 14), (2.4, 0.5, 22), (3.9, 0.3, 30)))
    return norm(x, 0.5)


def data_blip():
    f = rng.uniform(900, 1600)
    t = t_axis(0.12)
    return norm(np.sin(2 * np.pi * f * t * (1 + 2 * t)) * np.exp(-t * 30), 0.35)


def upi_ding():
    """Modern bright two-note confirmation (original)."""
    out = np.zeros(int(SR * 0.9))
    for i, f in enumerate((1318.5, 1975.5)):
        t = t_axis(0.6)
        tone = (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 2 * f * t)) * np.exp(-t * 6)
        s0 = int(SR * 0.11 * i); out[s0:s0 + len(t)] += tone
    return norm(reverb(out, 0.6, 0.2), 0.5)


LIBRARY = {
    "scratch": scratch,
    "scratch_short": lambda: scratch(0.9, 4),
    "phone_key": phone_key,
    "phone_key_low": lambda: phone_key(980),
    "loading_blip": loading_blip,
    "success_chime": success_chime,
    "sms_tone": sms_tone,
    "projector": projector,
    "room_tone": room_tone,
    "score_nostalgia": score_nostalgia,
    "score_explainer": lambda: score_nostalgia(62.0, 80, 0),
    "score_recharge3d": lambda: score_nostalgia(67.0, 76, 15.0),
    "score_doc": lambda: score_nostalgia(93.0, 72, 11.5),
    "score_doc70": lambda: score_nostalgia(71.0, 84, 6.0),
    "scratch_long": scratch_long,
    "shimmer": shimmer,
    "server_hum": server_hum,
    "press_loop": press_loop,
    "printhead": printhead,
    "chop": chop,
    "truck": truck,
    "city_amb": city_amb,
    "card_slide": card_slide,
    "dial_burst": dial_burst,
    "coin_clink": coin_clink,
    **{f"coin_clink{i}": coin_clink for i in range(1, 6)},
    **{f"data_blip{i}": data_blip for i in range(1, 5)},
    "data_blip": data_blip,
    "upi_ding": upi_ding,
    **{f"dtmf_{k if k not in '*#' else ('star' if k == '*' else 'hash')}": (lambda k=k: dtmf(k)) for k in "0123456789*#"},
    "whoosh": whoosh,
    "whoosh_down": whoosh_down,
    "whoosh_long": lambda: whoosh(0.9, 200, 7000),
    "swish": swish,
    "pop": pop,
    "pop_low": lambda: pop(520),
    "pop_high": lambda: pop(1400),
    "tick": tick,
    "hit": hit,
    "boom": boom,
    "riser": riser,
    "riser_short": lambda: riser(0.8),
    "glitch": glitch,
    "ding": ding,
    "buzz": buzz,
    "heartbeat": heartbeat,
    "key": type_key,
    "shutter": shutter,
    "counter": counter_tick,
    "drone": drone,
    "pad": warm_pad,
}


def write(name, x):
    x = np.clip(x, -1, 1)
    if x.ndim == 1:
        x = stereo(x, 0.3)
    wavfile.write(os.path.join(SFX_DIR, f"{name}.wav"), SR, (x * 32767).astype(np.int16))


def build_library():
    os.makedirs(SFX_DIR, exist_ok=True)
    for name, fn in LIBRARY.items():
        write(name, fn())
    print(f"built {len(LIBRARY)} sounds -> {SFX_DIR}")


def load(name):
    path = os.path.join(SFX_DIR, f"{name}.wav")
    if not os.path.exists(path):
        write(name, LIBRARY[name]())
    sr, d = wavfile.read(path)
    d = d.astype(np.float64) / 32767
    if d.ndim == 1:
        d = np.stack([d, d], 1)
    return d


def load_file(path):
    """An external WAV (e.g. a user-supplied tone), resampled to SR, as stereo float."""
    sr, d = wavfile.read(path)
    d = d.astype(np.float64) / (32767 if d.dtype == np.int16 else 1)
    if d.ndim == 1:
        d = np.stack([d, d], 1)
    if sr != SR:
        idx = np.arange(0, len(d), sr / SR)
        d = np.stack([np.interp(idx, np.arange(len(d)), d[:, ch]) for ch in range(2)], 1)
    return d


def mix(cues_path, out_path, duration):
    """Cue keys: t, sfx | file, gain, dur (trim), fade (s, default 0.5), off (source start, s),
    norm (target RMS dBFS of the active part), pan, fg (foreground: ducks everything else)."""
    with open(cues_path) as f:
        cues = json.load(f)
    n = int(SR * float(duration))
    bg = np.zeros((n, 2))
    fg = np.zeros((n, 2))
    cache = {}
    for c in cues:
        name = c.get("file") or c["sfx"]
        if name not in cache:
            cache[name] = load_file(name) if "file" in c else load(name)
        s = cache[name][int(SR * float(c.get("off", 0))):].copy()
        if "dur" in c:  # trim + fade
            s = s[: int(SR * c["dur"])]
            f = min(len(s), int(SR * float(c.get("fade", 0.5))))
            if f > 0:
                s[-f:] *= np.linspace(1, 0, f)[:, None]
        if "norm" in c:
            act = s[np.abs(s).max(1) > 0.02]
            r = np.sqrt((act ** 2).mean()) if len(act) else 1.0
            s = s * (10 ** (float(c["norm"]) / 20) / max(r, 1e-6))
        s = s * float(c.get("gain", 1.0))
        pan = float(c.get("pan", 0))
        s = s * np.array([min(1, 1 - pan), min(1, 1 + pan)])
        i = int(SR * float(c["t"]))
        if i >= n:
            continue
        j = min(n, i + len(s))
        (fg if c.get("fg") else bg)[i:j] += s[: j - i]
    # duck the bed (music + effects) under foreground voice/meme clips
    if np.any(fg):
        hop = SR // 100
        lvl = np.sqrt(np.add.reduceat((fg ** 2).mean(1), np.arange(0, n, hop)) / hop)
        act = (lvl > 0.01).astype(float)
        envl = np.zeros_like(act)
        for k in range(len(act)):  # 30 ms attack, 350 ms release
            prev = envl[k - 1] if k else 0.0
            envl[k] = prev + (act[k] - prev) * (0.35 if act[k] > prev else 0.03)
        duck = 1 - 0.6 * np.repeat(envl, hop)[:n]
        bg *= duck[:, None]
    bus = bg + fg
    # bus glue: soft-clip + normalise to about -1 dBFS peak
    bus = np.tanh(bus * 1.1)
    bus = bus / (np.max(np.abs(bus)) or 1) * 0.89
    fade = int(SR * 0.15)
    bus[-fade:] *= np.linspace(1, 0, fade)[:, None]
    wavfile.write(out_path, SR, (bus * 32767).astype(np.int16))
    print(f"mixed {len(cues)} cues -> {out_path}")


if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1] == "mix":
        mix(sys.argv[2], sys.argv[3], sys.argv[4])
    else:
        build_library()
