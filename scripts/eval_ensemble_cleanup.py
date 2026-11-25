#!/usr/bin/env python3
"""Stage 12b measurements of `mt.ensemble.merge_fragments` on synthetic clips.

  python scripts/eval_ensemble_cleanup.py --out out/ensemble_cleanup [--results results] [--skip-detector]

Clips (scripts/make_sustain_clip.py): seeds 11, 22, 33 (60 s) and seeds 44, 55 with `fast`.
1. The dip rule without a detector, on pairs taken from the truth (true repeated notes of a voice with a gap of at most 0.3 s, and one
   artificial split per held note of at least 1 s; random generator seed 5), all five clips.
2. With the detector (`yourmt3`, once per clip, seeds 11, 22, 33; the detection is kept under --out and reused when it exists):
   detected notes and notes at a true onset before / after merge_fragments.
3. Second detector added (stage 12c): `basic_pitch` on the same three clips (kept under --out as basic_pitch.json and reused when it exists);
   detected / at a true onset for YourMT3+ alone, Basic Pitch alone, Basic Pitch with merge_fragments, fused (`add_notes`), fused with merge_fragments.
The constants are fixed in mt/ensemble.py and are not tuned here. Writes results/ensemble_cleanup.json / .md.
"""

import argparse
import collections
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy.signal import stft

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from mt.backends import run_backend  # noqa: E402
import mt.ensemble as _ensemble  # noqa: E402
from mt.ensemble import MERGE_DIP_DB, MERGE_HOP, MERGE_NFFT, add_notes, merge_fragments  # noqa: E402
from mt.score.dynamics import load_mono  # noqa: E402

# The stage 12b table was made with the gap 0.3 s. The default is 0.05 s since stage 12d, so this script sets the old gap explicitly.
_ensemble.MERGE_GAP = STAGE_12B_GAP = 0.3
print(f"eval_ensemble_cleanup: merge gap set explicitly to {STAGE_12B_GAP} s (the default is {0.05} s since stage 12d)")

CLIPS = [(11, False), (22, False), (33, False), (44, True), (55, True)]
DETECTOR_SEEDS = (11, 22, 33)
ONSET_TOL = 0.08
EXPECTED_RULE = {"split": (332, 347), "repeat": (25, 338), "repeat fast": (5, 57)}
FUSE_SETS = ["yourmt3", "basic_pitch", "basic_pitch+merge", "fused", "fused+merge"]
OPERATOR_SIX = {"yourmt3": 0.225, "basic_pitch": 0.782, "basic_pitch+merge": 0.810, "fused": 0.725, "fused+merge": 0.754}
EXPECTED_DET = {"before": (130, 71), "after": (112, 71)}


def make_clip(seed, fast, out):
    d = out / f"sus{seed}"
    cmd = [sys.executable, str(ROOT / "scripts" / "make_sustain_clip.py"), str(d), str(seed), "60"] + (["fast"] if fast else [])
    subprocess.run(cmd, check=True, capture_output=True)
    return d


def dip_values(clips):
    rng = np.random.default_rng(5)
    res = collections.defaultdict(list)
    n_fft = MERGE_NFFT
    for d in clips:
        x, sr = load_mono(d / "sus.wav")
        truth = json.load(open(d / "sus_truth.json"))["notes"]
        byv = collections.defaultdict(list)
        for m in truth:
            byv[m["voice"]].append(m)
        pairs = []  # (pitch, a_on, a_off, b_on, kind)
        for v, L in byv.items():
            L.sort(key=lambda m: m["onset"])
            for a, b in zip(L[:-1], L[1:]):
                if a["pitch"] == b["pitch"] and b["onset"] - a["offset"] <= 0.3:
                    pairs.append((a["pitch"], a["onset"], a["offset"], b["onset"], "repeat fast" if a["offset"] - a["onset"] < 0.2 else "repeat"))
            for m in L:
                if m["offset"] - m["onset"] >= 1.0:
                    c = float(rng.uniform(m["onset"] + 0.3, m["offset"] - 0.3))
                    g = float(rng.choice([-0.05, 0.0, 0.03, 0.1, 0.25]))
                    pairs.append((m["pitch"], m["onset"], c, c + max(g, 0) if g >= 0 else c + g, "split"))
        n = int(round(n_fft * sr / 44100))
        n += n % 2
        hop = int(round(MERGE_HOP * sr / 44100))
        _, t, Z = stft(x, fs=sr, nperseg=n, noverlap=n - hop, window="hann", padded=False, boundary=None)
        S = 10 * np.log10(np.abs(Z) ** 2 + 1e-12)
        df = sr / n
        for p, a_on, a_off, b_on, kind in pairs:
            k = int(round(440 * 2 ** ((p - 69) / 12) / df))
            bd = S[k - 1:k + 2].max(axis=0)
            around = bd[(t >= min(a_off, b_on) - 0.1) & (t <= b_on + 0.05)]
            prev = bd[(t >= a_on) & (t <= max(a_off, a_on + 0.05))]
            res[kind].append(float(np.median(prev) - around.min()) if len(around) and len(prev) else float("nan"))
    return res


def at_true_onset(det, truth):
    """Detected notes with a true note of the same pitch, onset within 0.08 s; each truth note used once, nearest first."""
    cand = []
    for j, d in enumerate(det):
        if d.get("is_drum"):
            continue
        for i, t in enumerate(truth):
            if t["pitch"] == d["pitch"] and abs(t["onset"] - d["onset"]) <= ONSET_TOL:
                cand.append((abs(t["onset"] - d["onset"]), i, j))
    cand.sort()
    used_t, used_d = set(), set()
    for _, i, j in cand:
        if i not in used_t and j not in used_d:
            used_t.add(i)
            used_d.add(j)
    return len(used_d)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="out/ensemble_cleanup")
    ap.add_argument("--results", default="results")
    ap.add_argument("--skip-detector", action="store_true", help="only the rule without a detector")
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    res = Path(args.results)
    res.mkdir(parents=True, exist_ok=True)

    dirs = {seed: make_clip(seed, fast, out) for seed, fast in CLIPS}
    vals = dip_values([dirs[s] for s, _ in CLIPS])
    rule = {}
    for kind in ("split", "repeat", "repeat fast"):
        v = np.array(vals[kind])
        rule[kind] = {"pairs": int(len(v)), "merged_at_6db": int((v < MERGE_DIP_DB).sum()),
                      "dip_p10_p50_p90": [round(float(q), 1) for q in np.nanpercentile(v, [10, 50, 90])]}
    print(json.dumps(rule, indent=1))

    det_rows = []
    if not args.skip_detector:
        for seed in DETECTOR_SEEDS:  # one clip at a time
            d = dirs[seed]
            dj = d / "yourmt3.json"
            wall = None
            if not dj.exists():
                wall, _ = run_backend("yourmt3", str(d / "sus.wav"), str(dj))
            det = sorted(json.load(open(dj))["notes"], key=lambda n: (n["onset"], n["pitch"]))
            truth = json.load(open(d / "sus_truth.json"))["notes"]
            x, sr = load_mono(d / "sus.wav")
            after, merged = merge_fragments(x, sr, det)
            row = {"seed": seed, "truth_notes": len(truth), "detected_before": len(det), "at_true_onset_before": at_true_onset(det, truth),
                   "detected_after": len(after), "at_true_onset_after": at_true_onset(after, truth), "merges": merged, "backend_wall_s": wall}
            det_rows.append(row)
            print(json.dumps(row))
    fuse_rows = []
    if not args.skip_detector:
        for seed in DETECTOR_SEEDS:
            d = dirs[seed]
            bj = d / "basic_pitch.json"
            if not bj.exists():
                run_backend("basic_pitch", str(d / "sus.wav"), str(bj))
            yo = sorted(json.load(open(d / "yourmt3.json"))["notes"], key=lambda n: (n["onset"], n["pitch"]))
            bp = sorted(json.load(open(bj))["notes"], key=lambda n: (n["onset"], n["pitch"]))
            truth = json.load(open(d / "sus_truth.json"))["notes"]
            x, sr = load_mono(d / "sus.wav")
            fused, rep = add_notes(yo, bp)
            sets = {"yourmt3": yo, "basic_pitch": bp, "basic_pitch+merge": merge_fragments(x, sr, bp)[0], "fused": fused,
                    "fused+merge": merge_fragments(x, sr, fused)[0]}
            row = {"seed": seed, "truth_notes": len(truth), "add_report": rep}
            for k, v in sets.items():
                row[k] = {"detected": sum(1 for n in v if not n.get("is_drum")), "at_true_onset": at_true_onset(v, truth)}
            fuse_rows.append(row)
            print(json.dumps(row))
    fuse_tot = None
    if fuse_rows:
        fuse_tot = {"truth_notes": sum(r["truth_notes"] for r in fuse_rows)}
        for k in FUSE_SETS:
            fuse_tot[k] = {m: sum(r[k][m] for r in fuse_rows) for m in ("detected", "at_true_onset")}
        print(json.dumps(fuse_tot))
    tot = None
    if det_rows:
        tot = {k: int(sum(r[k] for r in det_rows)) for k in ("truth_notes", "detected_before", "at_true_onset_before", "detected_after", "at_true_onset_after", "merges")}
        print(json.dumps(tot))
    json.dump({"rule_without_detector": rule, "detector": det_rows, "detector_total": tot, "second_detector_added": fuse_rows, "second_detector_added_total": fuse_tot}, open(res / "ensemble_cleanup.json", "w"), indent=1)

    md = ["# Clean-up of a multi-instrument detection: merging fragments of held notes (stage 12b)", "",
          "Limits (read first):", "",
          "- The clips are synthetic (four sine-sum timbres with slow loudness changes); nothing here measures real orchestral recordings.",
          "- The detector finds few of the notes of these clips (71 of 556 true notes are detected at a true onset), so the detector part is a small sample (the number of close pairs is not measured here).",
          "- The instrument restriction (`--instruments`) is a heuristic that has not been validated against a reference; this file does not measure it.", "",
          "Constants (fixed, not tuned): window 4096, hop 256 (at 44.1 kHz), gap 0.3 s, a pair is merged when the level at the pitch falls by less than 6.0 dB.", "",
          "## Rule without a detector (pairs taken from the truth; five clips: seeds 11, 22, 33 at 60 s and 44, 55 `fast`)", "",
          "| kind of pair | pairs | merged | expected (operator) | dip p10 / p50 / p90 (dB) |", "|---|---:|---:|---|---|"]
    names = {"split": "artificial split of a held note (should merge)", "repeat": "true repeated note (should not merge)",
             "repeat fast": "true repeated note, shorter than 0.2 s (should not merge)"}
    for kind in ("split", "repeat", "repeat fast"):
        r = rule[kind]
        e = EXPECTED_RULE[kind]
        md.append(f"| {names[kind]} | {r['pairs']} | {r['merged_at_6db']} | {e[0]} of {e[1]} | {' / '.join(str(q) for q in r['dip_p10_p50_p90'])} |")
    if det_rows:
        md += ["", "## With the detector (`yourmt3`, seeds 11, 22, 33, 60 s)", "",
               "A detected note is at a true onset when a true note of the same pitch starts within 0.08 s (each true note used once, nearest first).", "",
               "| clip | true notes | detected before | at true onset before | detected after | at true onset after | merges |", "|---|---:|---:|---:|---:|---:|---:|"]
        for r in det_rows:
            md.append(f"| seed {r['seed']} | {r['truth_notes']} | {r['detected_before']} | {r['at_true_onset_before']} | {r['detected_after']} | {r['at_true_onset_after']} | {r['merges']} |")
        md.append(f"| **total** | {tot['truth_notes']} | {tot['detected_before']} | {tot['at_true_onset_before']} | {tot['detected_after']} | {tot['at_true_onset_after']} | {tot['merges']} |")
        md += ["", f"Expected (operator): before {EXPECTED_DET['before'][0]} detected / {EXPECTED_DET['before'][1]} at a true onset, after {EXPECTED_DET['after'][0]} / {EXPECTED_DET['after'][1]}."]
        if tot["detected_before"]:
            md.append(f"Precision (at a true onset / detected): {tot['at_true_onset_before'] / tot['detected_before']:.3f} before, "
                      f"{tot['at_true_onset_after'] / max(tot['detected_after'], 1):.3f} after.")
    if fuse_rows:
        md += ["", "## Second detector added (stage 12c): `basic_pitch` notes the YourMT3+ detection lacks (`add_notes`), seeds 11, 22, 33, 60 s", "",
               "Cells: detected / at a true onset (same definition as above). No expected values were given for this three-clip subset.", "",
               "| clip | true notes | YourMT3+ alone | Basic Pitch alone | Basic Pitch + merge | fused | fused + merge | added / already present |", "|---|---:|---|---|---|---|---|---|"]
        cell = lambda r: " / ".join(str(r[m]) for m in ("detected", "at_true_onset"))
        for r in fuse_rows:
            md.append(f"| seed {r['seed']} | {r['truth_notes']} | " + " | ".join(cell(r[k]) for k in FUSE_SETS) + f" | {r['add_report']['added']} / {r['add_report']['already_present']} |")
        md.append(f"| **total** | {fuse_tot['truth_notes']} | " + " | ".join(cell(fuse_tot[k]) for k in FUSE_SETS) + " | |")
        md += ["", "Precision and recall at a true onset (total): " + "; ".join(
            f"{k} {fuse_tot[k]['at_true_onset'] / max(fuse_tot[k]['detected'], 1):.3f} / {fuse_tot[k]['at_true_onset'] / fuse_tot['truth_notes']:.3f}" for k in FUSE_SETS) + ".", "",
            "### Operator's measurement before the implementation (six synthetic clips, 1,340 notes; F1, quoted from the brief, not re-measured here)", "",
            "| | YourMT3+ alone | Basic Pitch alone | Basic Pitch + merge | fused | fused + merge |", "|---|---:|---:|---:|---:|---:|",
            "| F1 | " + " | ".join(f"{OPERATOR_SIX[k]:.3f}" for k in FUSE_SETS) + " |", "",
            "A further rule (merge two pieces when one Basic Pitch note covers both) lowered the correct notes from 1,060 to 931 in the operator's measurement and was rejected; it is not implemented. "
            "A hand-written spectral-peak detector had F1 0.483 (precision 0.414) on eight synthetic clips (1,653 notes) against Basic Pitch 0.755 and was rejected.", "",
            "YourMT3+ is poor on synthetic timbres, so these clips cannot decide whether fusing helps on real orchestral audio; for real audio there is no reference."]
    md.append("")
    (res / "ensemble_cleanup.md").write_text("\n".join(md))


if __name__ == "__main__":
    main()
