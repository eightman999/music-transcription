#!/usr/bin/env python3
"""Stage 12a measurements of `mt.score.dynamics`.

  python scripts/eval_dynamics.py --out out/dynamics        # synthetic clips (seeds 101, 202) + the piano recordings of asap_dev and asap_dev2

Writes results/dynamics_synth.json / .md and results/dynamics_dev.json / .md (under --results, default results). The constants of the
measurement are fixed in mt/score/dynamics.py and are not tuned here. Never run on asap5 / asap_test2.
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from mt.score.dynamics import load_mono, measure_levels, velocities_from_levels  # noqa: E402

SEEDS = (101, 202)
DURATION = "60"
MATCH_TOL = 0.05

VARIANT_TABLE = """| variant | synthetic (level against the true level) | piano (level against the key velocity) |
|---|---|---|
| fundamental, peak over the note, 4096 | 0.942 | 0.620 |
| fundamental, peak, 8192 | 0.960 | 0.596 |
| **fundamental, shared, peak, 4096** | **0.957** | **0.621** |
| fundamental, shared, peak, 8192 | 0.968 | 0.596 |
| fundamental, mean over the note, 4096 | 0.948 | 0.606 |
| partials 1-2, peak, 4096 | 0.866 | 0.629 |
| partials 1-2, shared, peak, 4096 | 0.901 | 0.633 |
| partials 1-3, shared, peak, 4096 | 0.896 | 0.624 |
| partials 1-5, peak, 4096 | 0.815 | 0.586 |
| partials 1-5, shared, peak, 4096 | 0.868 | 0.595 |
| partials 1-5, shared, mean, 4096 | 0.891 | 0.570 |
| partials 1-5, shared, peak, 8192 | 0.883 | 0.566 |
| partials 1-5, shared, peak, 2048 | 0.806 | 0.586 |
| partials 1-8, shared, peak, 4096 | 0.856 | 0.579 |"""


def err_stats(measured_db, true_db):
    """Error after removing the median offset: (mean, 90th percentile) of |measured - true - median(measured - true)|."""
    d = np.asarray(measured_db) - np.asarray(true_db)
    e = np.abs(d - np.median(d))
    return float(e.mean()), float(np.percentile(e, 90))


def synth_clip(seed, out):
    d = out / f"synth_{seed}"
    subprocess.run([sys.executable, str(ROOT / "scripts" / "make_dynamics_clip.py"), str(d), str(seed), DURATION], check=True, capture_output=True)
    truth = json.load(open(d / "dyn_truth.json"))["notes"]
    return d / "dyn.wav", truth


def run_synth(out):
    rows = []
    for seed in SEEDS:
        wav, truth = synth_clip(seed, out)
        x, sr = load_mono(wav)
        notes = [{"pitch": n["pitch"], "onset": n["onset"], "offset": n["offset"]} for n in truth]
        lv = measure_levels(x, sr, notes)
        assert all(v is not None for v in lv)
        true_db = [n["rms_db"] for n in truth]
        vel = velocities_from_levels(lv)
        rho = float(spearmanr(lv, true_db)[0])
        m, p90 = err_stats(lv, true_db)
        vm, vp90 = err_stats([40.0 * np.log10(v / 127.0) for v in vel], true_db)
        rows.append({"seed": seed, "notes": len(truth), "spearman": rho, "err_mean_db": m, "err_p90_db": p90,
                     "velocity_err_mean_db": vm, "velocity_err_p90_db": vp90})
    mean = {k: float(np.mean([r[k] for r in rows])) for k in rows[0] if k not in ("seed", "notes")}
    return rows, mean


def read_gt(path):
    d = json.load(open(path))
    notes = d["notes"] if isinstance(d, dict) else d
    return sorted(notes, key=lambda n: (n["onset"], n["pitch"]))


def match_velocities(ref, det):
    """Matched pairs (reference velocity, detected velocity): same pitch, onset within 0.05 s, each detected note used once, nearest onset first."""
    by_pitch = {}
    for j, n in enumerate(det):
        by_pitch.setdefault(n["pitch"], []).append(j)
    cand = []
    for i, r in enumerate(ref):
        for j in by_pitch.get(r["pitch"], []):
            dt = abs(det[j]["onset"] - r["onset"])
            if dt <= MATCH_TOL:
                cand.append((dt, i, j))
    cand.sort()
    used_r, used_d, pairs = set(), set(), []
    for dt, i, j in cand:
        if i in used_r or j in used_d:
            continue
        used_r.add(i)
        used_d.add(j)
        pairs.append((ref[i]["velocity"], det[j]["velocity"]))
    return pairs


def run_piano(dataset):
    rows = []
    for gt in sorted((ROOT / "data" / dataset).glob("*.gt.json")):
        slug = gt.name[:-len(".gt.json")]
        ref = read_gt(gt)
        x, sr = load_mono(ROOT / "data" / dataset / f"{slug}.wav")
        lv = measure_levels(x, sr, ref)
        rv = [n["velocity"] for n in ref]
        idx = [i for i, v in enumerate(lv) if v is not None]
        row = {"slug": slug, "ref_notes": len(ref), "measured": len(idx),
               "spearman": float(spearmanr([lv[i] for i in idx], [rv[i] for i in idx])[0])}
        det_path = ROOT / "out" / "detect" / dataset / "transkun" / f"{slug}.json"
        if det_path.exists():
            det = sorted(json.load(open(det_path))["notes"], key=lambda n: (n["onset"], n["pitch"]))
            pairs = match_velocities(ref, det)
            a = np.array([p[0] for p in pairs], dtype=float)
            b = np.array([p[1] for p in pairs], dtype=float)
            row.update({"matched": len(pairs), "transkun_corr": float(np.corrcoef(a, b)[0, 1]) if len(pairs) > 1 else None,
                        "transkun_mae": float(np.abs(a - b).mean()) if len(pairs) else None})
        rows.append(row)
    return rows


def piano_mean(rows):
    ok = [r for r in rows if r.get("transkun_corr") is not None]
    return {"spearman": float(np.mean([r["spearman"] for r in rows])),
            "transkun_corr": float(np.mean([r["transkun_corr"] for r in ok])) if ok else None,
            "transkun_mae": float(np.mean([r["transkun_mae"] for r in ok])) if ok else None,
            "matched": int(sum(r.get("matched", 0) for r in rows)), "ref_notes": int(sum(r["ref_notes"] for r in rows))}


def piano_table(rows, mean):
    t = ["| recording | reference notes | measured | Spearman (level, ref. velocity) | matched by Transkun | Transkun corr. | Transkun MAE (steps) |", "|---|---:|---:|---:|---:|---:|---:|"]
    for r in rows:
        t.append(f"| {r['slug']} | {r['ref_notes']} | {r['measured']} | {r['spearman']:.3f} | {r.get('matched', '-')} | "
                 + (f"{r['transkun_corr']:.3f} | {r['transkun_mae']:.2f} |" if r.get("transkun_corr") is not None else "- | - |"))
    t.append(f"| **mean** (matched and notes: sums) | {mean['ref_notes']} | | **{mean['spearman']:.3f}** | {mean['matched']} | "
             + (f"**{mean['transkun_corr']:.3f}** | **{mean['transkun_mae']:.2f}** |" if mean["transkun_corr"] is not None else "- | - |"))
    return "\n".join(t)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="out/dynamics")
    ap.add_argument("--results", default="results")
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    res = Path(args.results)
    res.mkdir(parents=True, exist_ok=True)

    rows, mean = run_synth(out)
    json.dump({"clips": rows, "mean": mean}, open(res / "dynamics_synth.json", "w"), indent=1)
    md = ["# Dynamics measured on the audio: synthetic clips", "",
          "## choice of the variant (operator's measurement, before the implementation)", "", VARIANT_TABLE, "",
          "Rule (fixed before the second round): the variant with the highest mean of the two columns, \"fundamental, shared, peak, 4096\" (0.789). "
          "Operator's error on the synthetic clips after removing the median offset: 1.17 dB on average, 90 % of the notes within 2.11 dB.", "",
          "## the implementation (`mt.score.dynamics`, constants fixed)", "",
          f"Clips `scripts/make_dynamics_clip.py <dir> <seed> 60` (4 voices, 24 dB range), seeds {SEEDS[0]} and {SEEDS[1]}; the true notes are given to the measurement (no detection errors).", "",
          "| clip | notes | Spearman (level, true rms_db) | error mean (dB) | error p90 (dB) | velocity error mean (dB) | velocity error p90 (dB) |", "|---|---:|---:|---:|---:|---:|---:|"]
    for r in rows:
        md.append(f"| seed {r['seed']} | {r['notes']} | {r['spearman']:.3f} | {r['err_mean_db']:.2f} | {r['err_p90_db']:.2f} | {r['velocity_err_mean_db']:.2f} | {r['velocity_err_p90_db']:.2f} |")
    md.append(f"| **mean** | | **{mean['spearman']:.3f}** | **{mean['err_mean_db']:.2f}** | **{mean['err_p90_db']:.2f}** | **{mean['velocity_err_mean_db']:.2f}** | **{mean['velocity_err_p90_db']:.2f}** |")
    md += ["", "Error = |measured - true - median offset| in dB per note; the velocity columns use `40 log10(velocity / 127)` of the mapped velocities (clipped to 8..127, so the quiet end is compressed).",
           "Operator's expected values: mean correlation 0.957, mean error 1.17 dB, 90th percentile 2.11 dB.", ""]
    (res / "dynamics_synth.md").write_text("\n".join(md))

    dev = {}
    md = ["# Dynamics measured on the audio: piano recordings (reference notes)", "",
          "- The piano audio of these datasets comes from MAESTRO, on which Transkun was trained, so Transkun's figure is favourable to it.",
          "- The correlation over all keys mixes loudness with the keys' different spectra.",
          "- Velocity and measured level are not the same quantity.",
          "- Expected on `asap_dev` (operator): measured 0.621; Transkun 0.985, 2.0 steps, 40,235 of 42,035 matched.", ""]
    for dataset, note in (("asap_dev", ""), ("asap_dev2", " (not used to choose the variant)")):
        prow = run_piano(dataset)
        pm = piano_mean(prow)
        dev[dataset] = {"recordings": prow, "mean": pm}
        md += [f"## {dataset}{note}", "", piano_table(prow, pm), ""]
    json.dump(dev, open(res / "dynamics_dev.json", "w"), indent=1)
    (res / "dynamics_dev.md").write_text("\n".join(md))
    print(json.dumps({"synth_mean": mean, "synth": rows, "dev_mean": {k: v["mean"] for k, v in dev.items()}}, indent=1))


if __name__ == "__main__":
    main()
