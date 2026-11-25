"""PHENICX-Anechoic -> evaluation material: a mono mix of all tracks of a piece and the reference notes as JSON.
(Dataset: CC BY-NC-SA 3.0, non-commercial, not to be redistributed: outputs stay in a git-ignored directory.)
usage: make_phenicx.py <PHENICX-Anechoic dir> <out dir>"""
import json, sys, os, glob, re
import numpy as np
import soundfile as sf
src, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True)
STEP = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
def midi(name):
    m = re.fullmatch(r'([A-Ga-g])([#b]*)(-?\d+)', name.strip())
    if not m:
        raise ValueError(name)
    return 12 * (int(m.group(3)) + 1) + STEP[m.group(1).upper()] + m.group(2).count('#') - m.group(2).count('b')
for piece in sorted(os.listdir(f'{src}/audio')):
    wavs = sorted(glob.glob(f'{src}/audio/{piece}/*.wav'))
    if not wavs:
        continue
    mix = None; sr0 = None
    for w in wavs:
        x, sr = sf.read(w, dtype='float64', always_2d=True); x = x.mean(axis=1); sr0 = sr0 or sr; assert sr == sr0
        if mix is None:
            mix = x.copy()
        else:
            n = max(len(mix), len(x)); mix = np.pad(mix, (0, n - len(mix))) + np.pad(x, (0, n - len(x)))
    peak = np.abs(mix).max(); mix = mix / peak * 0.9
    sf.write(f'{out}/{piece}.wav', mix, sr0, subtype='PCM_16')
    notes = []
    for t in sorted(glob.glob(f'{src}/annotations/{piece}/*.txt')):
        inst = os.path.basename(t)[:-4]
        if inst.endswith('_o'):
            continue
        for line in open(t, encoding='utf-8-sig'):
            p = [c.strip() for c in line.strip().split(',')]
            if len(p) < 3 or not p[0]:
                continue
            notes.append(dict(pitch=midi(p[2]), onset=float(p[0]), offset=float(p[1]), velocity=64, instrument=inst))
    notes.sort(key=lambda n: (n['onset'], n['pitch']))
    json.dump(dict(backend='reference', audio=f'{piece}.wav', notes=notes, meta=dict(tracks=len(wavs), mix_gain=float(0.9 / peak))), open(f'{out}/{piece}.gt.json', 'w'))
    by = {}
    for n in notes:
        by[n['instrument']] = by.get(n['instrument'], 0) + 1
    print(f'{piece}: {len(wavs)} tracks, {len(mix) / sr0:.1f} s, {len(notes)} reference notes', by)
