# Copied unchanged from the operator's generator (stage 11a); only this header line was added.
"""Synthetic five-part ensemble with known notes (original test signal; a made-up chord progression, no existing piece).
Voices differ in spectrum and attack: flute-like, clarinet-like (odd partials), string-like (bright, vibrato, slow attack),
brass-like (bright, medium attack), bass (string-like, low). usage: make_ensemble.py <out_dir>"""
import json, sys, os
import numpy as np
from scipy.io import wavfile

out = sys.argv[1]; os.makedirs(out, exist_ok=True)
sr = 44100
rng = np.random.default_rng(11)

VOICES = {
    'flute':    dict(amps=lambda h: [1, 0.35, 0.12, 0.05][h - 1] if h <= 4 else 0, attack=0.06, vib=(8, 5.0)),
    'clarinet': dict(amps=lambda h: (1 / h if h % 2 else 0.04 / h) if h <= 9 else 0, attack=0.04, vib=None),
    'strings':  dict(amps=lambda h: 1 / h if h <= 14 else 0, attack=0.12, vib=(15, 5.5)),
    'brass':    dict(amps=lambda h: 1 / h ** 0.8 if h <= 12 else 0, attack=0.05, vib=None),
    'bass':     dict(amps=lambda h: 1 / h if h <= 10 else 0, attack=0.08, vib=None),
}


def tone(name, p, dur):
    v = VOICES[name]; f = 440.0 * 2 ** ((p - 69) / 12)
    t = np.arange(int(dur * sr)) / sr
    cents = v['vib'][0] * np.sin(2 * np.pi * v['vib'][1] * t) * np.minimum(1, t / 0.25) if v['vib'] else 0
    phase = 2 * np.pi * np.cumsum(f * 2 ** (cents / 1200) * np.ones(len(t))) / sr
    y = np.zeros(len(t))
    for h in range(1, 15):
        a = v['amps'](h)
        if a and f * h < sr / 2 - 500:
            y += a * np.sin(h * phase + rng.uniform(0, 6.28))
    env = np.minimum(1, t / v['attack']) * np.minimum(1, (dur - t) / 0.08)
    return y * np.clip(env, 0, 1)


# a made-up progression, one chord per bar (2 s), in close position; each voice moves in its own rhythm
prog = [(48, [60, 64, 67]), (45, [57, 60, 64]), (41, [57, 60, 65]), (43, [59, 62, 67]),
        (48, [60, 64, 67]), (50, [57, 62, 65]), (43, [59, 62, 65]), (48, [60, 64, 67]),
        (45, [60, 64, 69]), (41, [60, 65, 69]), (38, [57, 62, 65]), (43, [59, 62, 67]),
        (40, [59, 64, 67]), (45, [57, 60, 64]), (38, [57, 62, 66]), (43, [59, 62, 67])]
notes = []
for bar, (bass, ch) in enumerate(prog):
    t0 = 0.5 + 2.0 * bar
    notes.append(('bass', bass, t0, 1.9))
    notes.append(('strings', ch[0], t0, 0.95)); notes.append(('strings', ch[1], t0 + 1.0, 0.95))          # inner line, half notes
    for k in range(4):                                                                                  # clarinet: quarter notes arpeggio
        notes.append(('clarinet', ch[k % 3] if k < 3 else ch[1], t0 + 0.5 * k, 0.45))
    notes.append(('brass', ch[2], t0, 1.4)); notes.append(('brass', ch[1] + 12 if bar % 2 else ch[2], t0 + 1.5, 0.45))
    mel = [ch[2] + 12, ch[1] + 12, ch[0] + 12, ch[1] + 12, ch[2] + 12, ch[2] + 14, ch[1] + 12, ch[0] + 12]
    for k in range(8):                                                                                  # flute: eighths on top
        notes.append(('flute', mel[k], t0 + 0.25 * k, 0.22))
total = 0.5 + 2.0 * len(prog) + 1.0
gain = dict(flute=0.22, clarinet=0.18, strings=0.16, brass=0.14, bass=0.2)
stems = {k: np.zeros(int(total * sr)) for k in VOICES}
for name, p, t, d in notes:
    s = tone(name, p, d); a = int(t * sr); stems[name][a:a + len(s)] += gain[name] * s
mix = sum(stems.values())
# a little room: three decaying echoes
for delay, g in ((0.031, 0.25), (0.057, 0.18), (0.093, 0.12)):
    k = int(delay * sr); mix[k:] += g * mix[:-k]
mix /= np.abs(mix).max() * 1.1
wavfile.write(f'{out}/ens.wav', sr, (mix * 32767).astype(np.int16))
for k, s in stems.items():
    wavfile.write(f'{out}/ens_{k}.wav', sr, (s / (np.abs(s).max() * 1.1) * 32767).astype(np.int16))
json.dump(dict(notes=[dict(voice=n, pitch=int(p), onset=round(t, 3), offset=round(t + d, 3)) for n, p, t, d in sorted(notes, key=lambda x: (x[2], x[1]))]),
          open(f'{out}/ens_truth.json', 'w'), indent=1)
print('ensemble: %d notes, %.0f s, voices %s' % (len(notes), total, {k: sum(1 for n in notes if n[0] == k) for k in VOICES}))
