#!/usr/bin/env python3
"""Stage 11a: three detectors on the synthetic five-voice ensemble (scripts/make_ensemble.py).

Each backend (transkun, basic_pitch, yourmt3) is run through `mt.backends.run_backend`; its notes are scored against
the truth with "same pitch, onset within 80 ms" (each detected note used once, each truth note used once; pairs are
taken in order of increasing onset difference). Reported: detected, correct, precision, recall, F1, recall per voice,
the kinds of extra (unmatched) detections, wall time and peak memory. For yourmt3 additionally the instruments it
reports and the table truth voice x reported instrument for the correctly found notes (not scored).

Usage: python scripts/eval_ensemble.py [--work _staging/ensemble] [--out results/ensemble_synth]
"""

import argparse
import json
import os
import subprocess
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from mt.backends import run_backend  # noqa: E402

TOL = 0.080
BACKENDS = ["transkun", "basic_pitch", "yourmt3"]
VOICES = ["flute", "clarinet", "strings", "brass", "bass"]
TAIL = 0.10  # a truth note still counts as sounding this long after its nominal offset (echo / release)


def match(truth, det):
    """Greedy one-to-one matching by increasing |onset difference|; returns {det index: truth index}."""
    pairs = []
    for i, d in enumerate(det):
        for j, t in enumerate(truth):
            if d["pitch"] == t["pitch"]:
                dt = abs(d["onset"] - t["onset"])
                if dt <= TOL:
                    pairs.append((dt, i, j))
    pairs.sort()
    used_d, used_t, out = set(), set(), {}
    for _, i, j in pairs:
        if i not in used_d and j not in used_t:
            used_d.add(i); used_t.add(j); out[i] = j
    return out


def extra_kind(d, truth):
    sounding = [t["pitch"] for t in truth if t["onset"] <= d["onset"] < t["offset"] + TAIL]
    p = d["pitch"]
    if p in sounding:
        return "same pitch already sounding"
    if any(p - s in (12, 19, 24) for s in sounding):
        return "octave / twelfth / two octaves above a sounding note"
    if any(s - p == 12 for s in sounding):
        return "octave below a sounding note"
    return "other"


def score(truth, det):
    m = match(truth, det)
    n_det, n_ok = len(det), len(m)
    prec = n_ok / n_det if n_det else 0.0
    rec = n_ok / len(truth) if truth else 0.0
    f1 = 2 * prec * rec / (prec + rec) if prec + rec else 0.0
    per_voice = {}
    found = set(m.values())
    for v in VOICES:
        idx = [j for j, t in enumerate(truth) if t["voice"] == v]
        per_voice[v] = {"truth": len(idx), "found": sum(1 for j in idx if j in found),
                        "recall": (sum(1 for j in idx if j in found) / len(idx)) if idx else 0.0}
    extras = Counter(extra_kind(d, truth) for i, d in enumerate(det) if i not in m)
    return m, {"detected": n_det, "correct": n_ok, "precision": prec, "recall": rec, "f1": f1,
               "recall_per_voice": per_voice, "extra_detections": dict(extras)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", default="_staging/ensemble")
    ap.add_argument("--out", default="results/ensemble_synth")
    ap.add_argument("--backends", default=",".join(BACKENDS))
    args = ap.parse_args()

    os.makedirs(args.work, exist_ok=True)
    wav = os.path.join(args.work, "ens.wav")
    truth_path = os.path.join(args.work, "ens_truth.json")
    if not os.path.exists(wav) or not os.path.exists(truth_path):
        subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "make_ensemble.py"),
                        args.work], check=True)
    truth = json.load(open(truth_path))["notes"]

    result = {"audio": wav, "truth_notes": len(truth), "tolerance_s": TOL, "backends": {}}
    for name in args.backends.split(","):
        out_json = os.path.join(args.work, f"ens_{name}.json")
        wall, rss = run_backend(name, wav, out_json)
        det = sorted(json.load(open(out_json))["notes"], key=lambda n: (n["onset"], n["pitch"]))
        m, res = score(truth, det)
        res["wall_s"] = wall
        res["peak_rss_mb"] = rss
        if name == "yourmt3":
            res["instruments"] = [{"program": p, "instrument": i, "is_drum": dr, "count": c}
                                  for (p, i, dr), c in Counter((d["program"], d["instrument"], d["is_drum"])
                                                               for d in det).most_common()]
            table = defaultdict(Counter)
            for i, j in m.items():
                table[truth[j]["voice"]][f'{det[i]["instrument"]} ({det[i]["program"]})'] += 1
            res["voice_x_instrument"] = {v: dict(table[v]) for v in VOICES}
        result["backends"][name] = res
        print(name, {k: res[k] for k in ("detected", "correct", "precision", "recall", "f1", "wall_s", "peak_rss_mb")},
              flush=True)

    with open(args.out + ".json", "w") as f:
        json.dump(result, f, indent=2)
    with open(args.out + ".md", "w") as f:
        f.write(render(result))
    print("wrote", args.out + ".json", args.out + ".md")


def render(r):
    L = ["# Ensemble (synthetic five-voice clip): three detectors", ""]
    L += ["**Scope.** This is one easy synthetic clip (five clean voices, light echo, no percussion, no doubling). It says "
          "nothing yet about real orchestral recordings.", ""]
    L += [f"Clip: `scripts/make_ensemble.py` output, {r['truth_notes']} truth notes, 34 s. Match rule: same pitch, onset "
          f"within {int(r['tolerance_s'] * 1000)} ms, each detected note and each truth note used once.", ""]
    L += ["| backend | detected | correct | precision | recall | F1 | wall (s) | peak RSS (MB) |", "|---|---|---|---|---|---|---|---|"]
    for n, b in r["backends"].items():
        L.append(f"| {n} | {b['detected']} | {b['correct']} | {b['precision']:.2f} | {b['recall']:.2f} | {b['f1']:.2f} | "
                 f"{b['wall_s']:.1f} | {b['peak_rss_mb']:.0f} |")
    L += ["", "## Recall per voice (found / truth)", "",
          "| backend | " + " | ".join(VOICES) + " |", "|---|" + "---|" * len(VOICES)]
    for n, b in r["backends"].items():
        L.append(f"| {n} | " + " | ".join(
            f"{b['recall_per_voice'][v]['found']}/{b['recall_per_voice'][v]['truth']} "
            f"({b['recall_per_voice'][v]['recall']:.2f})" for v in VOICES) + " |")
    L += ["", "## Extra detections (detected notes with no truth match)", ""]
    kinds = ["same pitch already sounding", "octave / twelfth / two octaves above a sounding note",
             "octave below a sounding note", "other"]
    L += ["| backend | extra | " + " | ".join(kinds) + " |", "|---|---|" + "---|" * len(kinds)]
    for n, b in r["backends"].items():
        e = b["extra_detections"]
        L.append(f"| {n} | {sum(e.values())} | " + " | ".join(str(e.get(k, 0)) for k in kinds) + " |")
    y = r["backends"].get("yourmt3")
    if y:
        L += ["", "## yourmt3: instruments reported (all detected notes)", "", "| program | instrument | drum | notes |", "|---|---|---|---|"]
        for i in y["instruments"]:
            L.append(f"| {i['program']} | {i['instrument']} | {i['is_drum']} | {i['count']} |")
        L += ["", "## yourmt3: truth voice x reported instrument (correctly found notes only; not scored)", ""]
        cols = sorted({k for v in y["voice_x_instrument"].values() for k in v})
        L += ["| voice | " + " | ".join(cols) + " |", "|---|" + "---|" * len(cols)]
        for v in VOICES:
            row = y["voice_x_instrument"][v]
            L.append(f"| {v} | " + " | ".join(str(row.get(c, 0)) for c in cols) + " |")
        L += ["", "There is no right answer for the instrument on synthetic timbres; the table only shows whether each voice "
              "lands in one instrument."]
    L.append("")
    return "\n".join(L)


if __name__ == "__main__":
    main()
