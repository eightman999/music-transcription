#!/usr/bin/env python3
"""Development signal for dynamics (stage 12a): a random 4-voice clip (original random notes, synthetic timbres) with many loudness levels.
The truth has the amplitude and `rms_db` of every note. usage: make_dynamics_clip.py <out_dir> <seed> [duration]"""
import json, sys, os
import numpy as np
from scipy.io import wavfile
out = sys.argv[1]; os.makedirs(out, exist_ok=True); seed = int(sys.argv[2]); DUR = float(sys.argv[3]) if len(sys.argv) > 3 else 60.0
sr = 44100; rng = np.random.default_rng(seed)
TIMBRES = {
    'flute':    (lambda h: [1, 0.35, 0.12, 0.05][h - 1] if h <= 4 else 0, 0.06, (8, 5.0)),
    'clarinet': (lambda h: (1 / h if h % 2 else 0.04 / h) if h <= 9 else 0, 0.04, None),
    'strings':  (lambda h: 1 / h if h <= 14 else 0, 0.12, (15, 5.5)),
    'brass':    (lambda h: 1 / h ** 0.8 if h <= 12 else 0, 0.05, None),
}
def tone(name, p, dur, amp):
    amps, attack, vib = TIMBRES[name]; f = 440.0 * 2 ** ((p - 69) / 12)
    t = np.arange(int(dur * sr)) / sr
    cents = vib[0] * np.sin(2 * np.pi * vib[1] * t) * np.minimum(1, t / 0.25) if vib else 0
    phase = 2 * np.pi * np.cumsum(f * 2 ** (cents / 1200) * np.ones(len(t))) / sr
    y = np.zeros(len(t)); pw = 0.0
    for h in range(1, 15):
        a = amps(h)
        if a and f * h < sr / 2 - 500:
            y += a * np.sin(h * phase + rng.uniform(0, 6.28)); pw += a * a / 2
    env = np.clip(np.minimum(1, t / attack) * np.minimum(1, (dur - t) / 0.06), 0, 1)
    return amp * y * env, 10 * np.log10(amp * amp * pw)
names = list(rng.permutation(list(TIMBRES))); registers = [(40, 52), (52, 64), (60, 74), (70, 86)]; rng.shuffle(registers)
notes = []; y = np.zeros(int(DUR * sr))
for name, (lo, hi) in zip(names, registers):
    t = float(rng.choice([0.5, 0.75, 1.0]))
    while t < DUR - 1.0:
        d = float(rng.choice([0.25, 0.25, 0.5, 0.5, 0.75, 1.0, 1.5])); p = int(rng.integers(lo, hi + 1))
        amp = float(0.02 * 10 ** (rng.uniform(0, 24) / 20))            # 24 dB range, continuous
        on, off = round(t, 3), round(min(t + d, DUR - 0.3) - 0.03, 3)
        s, db = tone(name, p, off - on, amp); a = int(on * sr); y[a:a + len(s)] += s[:len(y) - a]
        notes.append(dict(voice=name, pitch=p, onset=on, offset=off, amp=amp, rms_db=float(db)))
        t += d + float(rng.choice([0, 0, 0, 0.25, 0.5]))
y /= np.abs(y).max() * 1.1
wavfile.write(f'{out}/dyn.wav', sr, (y * 32767).astype(np.int16))
json.dump(dict(seed=seed, notes=sorted(notes, key=lambda n: (n['onset'], n['pitch']))), open(f'{out}/dyn_truth.json', 'w'))
print('written', out, len(notes), 'notes')
