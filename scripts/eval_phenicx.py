#!/usr/bin/env python3
"""Stage 12d: detectors and clean-up configurations against the reference notes of PHENICX-Anechoic mixes.

  python scripts/eval_phenicx.py --dir out/phenicx --pieces beethoven bruckner [--grid] [--out-md FILE --out-json FILE]
                                 [--choice-commit HASH]
  python scripts/eval_phenicx.py --dir out/phenicx --pieces beethoven bruckner --split [--out-md FILE --out-json FILE]

`--dir` holds <piece>.wav, <piece>.gt.json and det/<piece>.<backend>.json (backends basic_pitch, transkun, yourmt3), made by
scripts/make_phenicx.py and the backends. The "+ merge" rows use the current mt.ensemble.MERGE_GAP / MERGE_DIP_DB. With --grid the
merge grid (gap 0.05 / 0.1 / 0.3 s x dip 1.5 / 3 / 4.5 / 6 dB, on the fused notes) and the pair statistics are added; the grid sets the two
numbers by temporarily setting the module constants (mt.ensemble.MERGE_GAP / MERGE_DIP_DB) and restores the original values afterwards.
Dataset licence CC BY-NC-SA 3.0 (non-commercial, not to be redistributed): the output files contain statistics only, never note lists.
"""

import argparse
import collections
import warnings
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import mt.ensemble as E  # noqa: E402
from mt.ensemble import add_notes, merge_fragments, restrict_instruments  # noqa: E402
from mt.score.cents import load_mono  # noqa: E402

ALLOWED = ["Strings", "Reed", "Pipe", "Brass"]
FAM = {"violin": "strings", "viola": "strings", "cello": "strings", "doublebass": "strings", "flute": "woodwind", "oboe": "woodwind",
       "clarinet": "woodwind", "bassoon": "woodwind", "horn": "brass", "trumpet": "brass"}
DFAM = {"strings": "strings", "reed": "woodwind", "pipe": "woodwind", "brass": "brass"}
GRID_GAPS = (0.05, 0.1, 0.3)
GRID_DIPS = (1.5, 3.0, 4.5, 6.0)
ORDER = ["transkun", "basic_pitch", "basic_pitch + merge", "yourmt3", "yourmt3 restricted", "yourmt3 restricted + merge", "fused", "fused + merge"]


def events(gt):
    """Reference events: notes of the same pitch whose onsets lie within 0.05 s are one event (families of all of them kept)."""
    out = []
    for n in sorted(gt, key=lambda n: (n["pitch"], n["onset"])):
        if out and out[-1]["pitch"] == n["pitch"] and n["onset"] - out[-1]["onset"] <= 0.05:
            out[-1]["offset"] = max(out[-1]["offset"], n["offset"])
            out[-1]["fam"].add(FAM[n["instrument"]])
        else:
            out.append(dict(pitch=n["pitch"], onset=n["onset"], offset=n["offset"], fam={FAM[n["instrument"]]}))
    return sorted(out, key=lambda n: (n["onset"], n["pitch"]))


def onset_match(det, ev, tol):
    by = collections.defaultdict(list)
    for j, m in enumerate(ev):
        by[m["pitch"]].append(j)
    used = set()
    pairs = []
    for m in sorted(det, key=lambda n: n["onset"]):
        c = [j for j in by[m["pitch"]] if j not in used and abs(ev[j]["onset"] - m["onset"]) <= tol]
        if c:
            j = min(c, key=lambda j: abs(ev[j]["onset"] - m["onset"]))
            used.add(j)
            pairs.append((m, ev[j]))
    return pairs


def roll(notes, dur, hop=0.01):
    R = np.zeros((128, int(dur / hop) + 2), bool)
    for n in notes:
        a = int(round(n["onset"] / hop))
        R[n["pitch"], a:max(int(round(n["offset"] / hop)), a + 1)] = True
    return R


def prf(h, d, t):
    p = h / max(d, 1)
    r = h / max(t, 1)
    return p, r, 2 * p * r / max(p + r, 1e-9)


def measure(det, ev, dur):
    det = [n for n in det if not n.get("is_drum")]
    pairs = onset_match(det, ev, 0.08)
    p, r, f = prf(len(pairs), len(det), len(ev))
    f150 = prf(len(onset_match(det, ev, 0.15)), len(det), len(ev))[2]
    A, B = roll(det, dur), roll(ev, dur)
    fp, fr, ff = prf(int((A & B).sum()), int(A.sum()), int(B.sum()))
    byp = collections.defaultdict(list)
    for n in det:
        byp[n["pitch"]].append(n)
    pieces = [sum(1 for n in byp[e["pitch"]] if n["onset"] < e["offset"] and n["offset"] > e["onset"]) for e in ev]
    pieces = [k for k in pieces if k]
    low = [e for e in ev if e["pitch"] < 48]
    lowhit = len(onset_match(det, low, 0.08))
    fam = [(DFAM.get(str(m.get("instrument", "")).lower()), e["fam"]) for m, e in pairs if m.get("instrument")]
    famacc = float(np.mean([a in b for a, b in fam])) if fam else float("nan")
    return dict(det=len(det), P=p, R=r, F=f, F150=f150, fP=fp, fR=fr, fF=ff, pieces=float(np.mean(pieces)) if pieces else float("nan"),
                lowR=lowhit / max(len(low), 1), fam=famacc)


def load_piece(d, piece):
    x, sr = load_mono(f"{d}/{piece}.wav")
    ev = events(json.load(open(f"{d}/{piece}.gt.json"))["notes"])
    L = lambda b: sorted(json.load(open(f"{d}/det/{piece}.{b}.json"))["notes"], key=lambda n: (n["onset"], n["pitch"]))
    return x, sr, len(x) / sr, ev, L("yourmt3"), L("basic_pitch"), L("transkun")


def configurations(x, sr, Y, B, T):
    Yr, _ = restrict_instruments(Y, ALLOWED)
    B1 = [dict(n, program=48, instrument="Strings") for n in B]
    F, _ = add_notes(Yr, B)
    cfg = {"transkun": T, "basic_pitch": B, "basic_pitch + merge": merge_fragments(x, sr, B1)[0], "yourmt3": Y, "yourmt3 restricted": Yr,
           "yourmt3 restricted + merge": merge_fragments(x, sr, Yr)[0], "fused": F, "fused + merge": merge_fragments(x, sr, F)[0]}
    return cfg, Yr, F


def mean_of(L_, k):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        return float(np.nanmean([m[k] for m in L_]))


def summarize(L_):
    return {"onset_F1": mean_of(L_, "F"), "onset_P": mean_of(L_, "P"), "onset_R": mean_of(L_, "R"), "F1_150ms": mean_of(L_, "F150"),
            "frame_F1": mean_of(L_, "fF"), "frame_P": mean_of(L_, "fP"), "frame_R": mean_of(L_, "fR"), "pieces": mean_of(L_, "pieces"),
            "recall_below_C3": mean_of(L_, "lowR"), "family_right": mean_of(L_, "fam")}


def fmt(v, nd=3):
    return "-" if v != v else f"{v:.{nd}f}"


def grid_and_pairs(d, pieces, data):
    """Merge grid on the fused notes and the pair statistics. Sets E.MERGE_GAP / E.MERGE_DIP_DB temporarily; restores them."""
    orig = (E.MERGE_GAP, E.MERGE_DIP_DB)
    res = collections.defaultdict(list)
    pairs = []
    try:
        for piece in pieces:
            x, sr, dur, ev, Y, B, T = data[piece]
            Yr, _ = restrict_instruments(Y, ALLOWED)
            F, _ = add_notes(Yr, B)
            res["no merge"].append(measure(F, ev, dur))
            for gap in GRID_GAPS:
                for dip in GRID_DIPS:
                    E.MERGE_GAP, E.MERGE_DIP_DB = gap, dip
                    M, k = merge_fragments(x, sr, F)
                    m = measure(M, ev, dur)
                    m["merged"] = k
                    res[f"gap {gap:.2f} dip {dip:.1f}"].append(m)
            ton = collections.defaultdict(list)
            for e in ev:
                ton[e["pitch"]].append(e["onset"])
            G = collections.defaultdict(list)
            for n in F:
                G[(n["program"], n["pitch"])].append(n)
            for (prog, p), Ln in G.items():
                Ln.sort(key=lambda n: n["onset"])
                for a, b in zip(Ln[:-1], Ln[1:]):
                    g = b["onset"] - a["offset"]
                    if g <= 0.3:
                        pairs.append((g, any(abs(o - b["onset"]) <= 0.08 for o in ton[p])))
    finally:
        E.MERGE_GAP, E.MERGE_DIP_DB = orig
    P = np.array(pairs, float)
    pst = {"close_pairs": int(len(P)), "second_at_reference_onset": int(P[:, 1].sum()), "share": float(P[:, 1].mean()), "by_gap": []}
    for lo, hi in ((-9, 0), (0, 0.05), (0.05, 0.1), (0.1, 0.3)):
        m = (P[:, 0] > lo) & (P[:, 0] <= hi)
        pst["by_gap"].append({"gap_from": lo, "gap_to": hi, "pairs": int(m.sum()), "real_onset": float(P[m, 1].mean())})
    grid = []
    for name, L_ in res.items():
        grid.append({"name": name, "onset_F1": mean_of(L_, "F"), "per_piece_onset_F1": [float(m["F"]) for m in L_], "frame_F1": mean_of(L_, "fF"),
                     "pieces": mean_of(L_, "pieces"), "merged": [m.get("merged", 0) for m in L_]})
    return grid, pst


SPLIT_CLASS = {0: "violin", 1: "violin", 2: "viola", 3: "cello", 4: "doublebass"}
SPLIT_CLASSES = ("violin", "viola", "cello", "doublebass")


def split_evaluation(d, pieces):
    """Stage 12e: the string split against the reference string notes. Three shares: (1) reference string notes, register only (no continuity;
    this variant exists only here), (2) reference string notes with continuity (the rule of mt.ensemble.split_strings), (3) the detected
    Strings notes of the chosen configuration (yourmt3 restricted + added basic_pitch + merge, current constants) that lie at a reference string
    onset (same pitch, within 80 ms): the class of the part is among the instruments playing that note. Four classes only: the two violin parts
    count as violin."""
    from mt.ensemble import split_strings, _assign_parts

    tot = collections.Counter()
    per_class = {v: collections.Counter() for v in ("register only", "register + continuity")}
    out = {"pieces": {}, "total": {}}
    for piece in pieces:
        gt = json.load(open(f"{d}/{piece}.gt.json"))["notes"]
        S = [n for n in gt if n["instrument"] in SPLIT_CLASSES]
        x, sr = load_mono(f"{d}/{piece}.wav")
        L = lambda b: sorted(json.load(open(f"{d}/det/{piece}.{b}.json"))["notes"], key=lambda n: (n["onset"], n["pitch"]))
        Yr, _ = restrict_instruments(L("yourmt3"), ALLOWED)
        F, _ = add_notes(Yr, L("basic_pitch"))
        M, _ = merge_fragments(x, sr, F)
        D = [n for n in M if n["instrument"] == "Strings"]
        rec = {"reference_string_notes": len(S), "detected_string_notes": len(D)}
        for name, cont in (("register only", False), ("register + continuity", True)):
            a = _assign_parts(S, continuity=cont)
            ok = sum(SPLIT_CLASS[p] == n["instrument"] for p, n in zip(a, S))
            conf = collections.Counter((n["instrument"], SPLIT_CLASS[p]) for p, n in zip(a, S))
            rec[name] = {"right": ok, "n": len(S), "share": ok / max(len(S), 1),
                         "per_true_class": {c: {"right": conf[c, c], "n": sum(v for (t, _), v in conf.items() if t == c),
                                                "share": conf[c, c] / max(sum(v for (t, _), v in conf.items() if t == c), 1)} for c in SPLIT_CLASSES}}
            tot[name, "ok"] += ok
            tot[name, "n"] += len(S)
            for c in SPLIT_CLASSES:
                per_class[name][c, "ok"] += conf[c, c]
                per_class[name][c, "n"] += sum(v for (t, _), v in conf.items() if t == c)
        sp, rep = split_strings(D)
        by = collections.defaultdict(list)
        for n in S:
            by[n["pitch"]].append(n)
        ok = n_at = 0
        for n in sp:
            c = [m for m in by[n["pitch"]] if abs(m["onset"] - n["onset"]) <= 0.08]
            if c:
                n_at += 1
                ok += SPLIT_CLASS[n["part"]] in {m["instrument"] for m in c}
        rec["detected"] = {"notes_per_part": rep["notes_per_part"], "at_reference_string_onset": n_at, "class_among_players": ok, "share": ok / max(n_at, 1)}
        tot["det", "ok"] += ok
        tot["det", "n"] += n_at
        out["pieces"][piece] = rec
        print(f"== {piece}: reference string notes {len(S)}, detected string notes {len(D)} -> parts {rep['notes_per_part']}")
        for name in ("register only", "register + continuity"):
            r = rec[name]
            print(f"   reference notes, {name}: right class {r['share']:.3f} ({r['right']}/{r['n']}) | per true class: "
                  + ", ".join(f"{c} {r['per_true_class'][c]['share']:.2f} ({r['per_true_class'][c]['n']})" for c in SPLIT_CLASSES))
        r = rec["detected"]
        print(f"   detected notes at a reference string onset: {r['at_reference_string_onset']}, class among the instruments playing it: {r['share']:.3f} ({r['class_among_players']}/{r['at_reference_string_onset']})")
    for key, name in (("register only", "register only"), ("register + continuity", "register + continuity"), ("det", "detected")):
        out["total"][name] = {"right": tot[key, "ok"], "n": tot[key, "n"], "share": tot[key, "ok"] / max(tot[key, "n"], 1)}
    out["total_per_true_class"] = {name: {c: {"right": per_class[name][c, "ok"], "n": per_class[name][c, "n"], "share": per_class[name][c, "ok"] / max(per_class[name][c, "n"], 1)}
                                          for c in SPLIT_CLASSES} for name in per_class}
    print("== total")
    for name, v in out["total"].items():
        print(f"   {name}: {v['share']:.3f} ({v['right']}/{v['n']})")
    for name in per_class:
        print(f"   per true class, {name}: " + ", ".join(f"{c} {out['total_per_true_class'][name][c]['share']:.2f} ({out['total_per_true_class'][name][c]['n']})" for c in SPLIT_CLASSES))
    return out


def split_markdown(pieces, res):
    md = [f"# PHENICX-Anechoic: string split into five parts, {' + '.join(pieces)}", "",
          "`mt.ensemble.split_strings` (register and continuity) against the reference string notes (violin, viola, cello, doublebass). "
          "Classes: the two violin parts count as violin. Detected notes: the chosen configuration (YourMT3+ restricted, Basic Pitch added, merge gap "
          f"{E.MERGE_GAP} s / dip {E.MERGE_DIP_DB} dB), Strings notes that lie at a reference string onset (same pitch, within 80 ms): the class of the part is among the "
          "instruments playing that note.", "",
          "| piece | reference string notes | register only | register + continuity | detected string notes | at a reference string onset | class among the players |",
          "|---|---:|---:|---:|---:|---:|---:|"]
    for piece in pieces:
        r = res["pieces"][piece]
        md.append(f"| {piece} | {r['reference_string_notes']} | {r['register only']['share']:.3f} ({r['register only']['right']}/{r['register only']['n']}) | "
                  f"{r['register + continuity']['share']:.3f} ({r['register + continuity']['right']}/{r['register + continuity']['n']}) | {r['detected_string_notes']} | "
                  f"{r['detected']['at_reference_string_onset']} | {r['detected']['share']:.3f} ({r['detected']['class_among_players']}/{r['detected']['at_reference_string_onset']}) |")
    t = res["total"]
    md.append(f"| **total** | {sum(res['pieces'][p]['reference_string_notes'] for p in pieces)} | {t['register only']['share']:.3f} ({t['register only']['right']}/{t['register only']['n']}) | "
              f"{t['register + continuity']['share']:.3f} ({t['register + continuity']['right']}/{t['register + continuity']['n']}) | "
              f"{sum(res['pieces'][p]['detected_string_notes'] for p in pieces)} | {t['detected']['n']} | {t['detected']['share']:.3f} ({t['detected']['right']}/{t['detected']['n']}) |")
    md += ["", "## Share right per true class (reference notes)", "", "| variant | " + " | ".join(SPLIT_CLASSES) + " |", "|---|" + "---:|" * len(SPLIT_CLASSES)]
    for name, v in res["total_per_true_class"].items():
        md.append(f"| {name} (total) | " + " | ".join(f"{v[c]['share']:.2f} ({v[c]['n']})" for c in SPLIT_CLASSES) + " |")
    for piece in pieces:
        for name in ("register only", "register + continuity"):
            v = res["pieces"][piece][name]["per_true_class"]
            md.append(f"| {name} ({piece}) | " + " | ".join(f"{v[c]['share']:.2f} ({v[c]['n']})" for c in SPLIT_CLASSES) + " |")
    md += ["", "## Detected notes per part", "", "| piece | " + " | ".join(["Violin I", "Violin II", "Viola", "Cello", "Contrabass"]) + " |", "|---|---:|---:|---:|---:|---:|"]
    for piece in pieces:
        v = res["pieces"][piece]["detected"]["notes_per_part"]
        md.append(f"| {piece} | " + " | ".join(str(v[k]) for k in ("Violin I", "Violin II", "Viola", "Cello", "Contrabass")) + " |")
    md += ["", "## Notes", "",
           "- Four classes only: the reference does not distinguish first and second violins, so that split (Violin I against Violin II) is not validated at all.",
           "- The registers of the string instruments overlap, so register and continuity cannot separate them reliably.",
           "- The recordings are anechoic, separately recorded tracks mixed by plain summation (mono; no hall, no reverberation), four excerpts: these numbers are not concert recordings.",
           "- The \"register only\" variant exists only in this evaluation (`mt.ensemble._assign_parts(continuity=False)`); the rule of `split_strings` is register + continuity, chosen because its share on the reference notes is higher.",
           "- Dataset PHENICX-Anechoic (Zenodo 840025), CC BY-NC-SA 3.0, non-commercial; this file contains statistics only."]
    return md


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True)
    ap.add_argument("--pieces", nargs="+", required=True)
    ap.add_argument("--grid", action="store_true")
    ap.add_argument("--split", action="store_true", help="evaluate the string split (stage 12e) instead of the configuration table")
    ap.add_argument("--out-md")
    ap.add_argument("--out-json")
    ap.add_argument("--choice-commit", help="commit hash in which the choice was fixed (test run)")
    a = ap.parse_args()
    d, pieces = a.dir, a.pieces
    if a.split:
        res = split_evaluation(d, pieces)
        res["pieces_evaluated"] = pieces
        res["notes"] = ["four classes only: first and second violins are not distinguished by the reference", "register ranges overlap",
                        "anechoic tracks mixed by plain summation, four excerpts: not concert recordings", "statistics only; dataset CC BY-NC-SA 3.0"]
        if a.out_md:
            Path(a.out_md).write_text("\n".join(split_markdown(pieces, res)) + "\n", encoding="utf-8")
        if a.out_json:
            Path(a.out_json).write_text(json.dumps(res, indent=1, default=float) + "\n", encoding="utf-8")
        return
    data = {p: load_piece(d, p) for p in pieces}
    agg = collections.defaultdict(list)
    per_piece = {}
    md = [f"# PHENICX-Anechoic: {' + '.join(pieces)}", "",
          f"Merge numbers in the \"+ merge\" rows: gap {E.MERGE_GAP} s, dip {E.MERGE_DIP_DB} dB (mt/ensemble.py at the time of the run).", ""]
    for piece in pieces:
        x, sr, dur, ev, Y, B, T = data[piece]
        cfg, _, _ = configurations(x, sr, Y, B, T)
        n_low = sum(1 for e in ev if e["pitch"] < 48)
        md += [f"## {piece}: {dur:.0f} s, {len(ev)} reference events ({n_low} below C3)", "",
               "| configuration | detected | onset P | R | F1 (80 ms) | F1 at 150 ms | frame P | R | F1 | pieces per reference note | recall below C3 | family right |",
               "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
        per_piece[piece] = {"seconds": dur, "reference_events": len(ev), "below_C3": n_low, "configurations": {}}
        for name in ORDER:
            m = measure(cfg[name], ev, dur)
            if name == "basic_pitch + merge":
                m["fam"] = float("nan")  # its instrument is assigned (Strings) only so that the merge can group the notes: no family to judge
            agg[name].append(m)
            per_piece[piece]["configurations"][name] = m
            md.append(f"| {name} | {m['det']} | {fmt(m['P'])} | {fmt(m['R'])} | {fmt(m['F'])} | {fmt(m['F150'])} | {fmt(m['fP'])} | {fmt(m['fR'])} | "
                      f"{fmt(m['fF'])} | {fmt(m['pieces'], 2)} | {fmt(m['lowR'])} | {fmt(m['fam'])} |")
        md.append("")
        print(f"== {piece}: {dur:.0f} s, reference events {len(ev)} (below C3: {n_low})")
        for name in ORDER:
            m = per_piece[piece]["configurations"][name]
            print(f"   {name:28s} {m['det']:6d} | {m['P']:.3f} {m['R']:.3f} {m['F']:.3f} | {m['F150']:.3f} | {m['fP']:.3f} {m['fR']:.3f} {m['fF']:.3f} | {m['pieces']:.2f} | {m['lowR']:.3f} | {m['fam']:.3f}")
    means = {name: summarize(agg[name]) for name in ORDER}
    md += [f"## Mean over {' and '.join(pieces)}", "",
           "| configuration | onset F1 | P | R | F1 at 150 ms | frame F1 | pieces | recall below C3 | family right |", "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    print("== mean over the pieces")
    for name in ORDER:
        s = means[name]
        md.append(f"| {name} | {fmt(s['onset_F1'])} | {fmt(s['onset_P'])} | {fmt(s['onset_R'])} | {fmt(s['F1_150ms'])} | {fmt(s['frame_F1'])} | "
                  f"{fmt(s['pieces'], 2)} | {fmt(s['recall_below_C3'])} | {fmt(s['family_right'])} |")
        print(f"   {name:28s} onset F1 {s['onset_F1']:.3f} (P {s['onset_P']:.3f} R {s['onset_R']:.3f}) | F1 at 150 ms {s['F1_150ms']:.3f} | frame F1 {s['frame_F1']:.3f} | pieces {s['pieces']:.2f} | low recall {s['recall_below_C3']:.3f} | family {s['family_right']:.3f}")
    md.append("")
    out = {"pieces": pieces, "merge_gap": E.MERGE_GAP, "merge_dip_db": E.MERGE_DIP_DB, "per_piece": per_piece, "mean": means}

    if a.grid:
        grid, pst = grid_and_pairs(d, pieces, data)
        print(f"close pairs (same instrument and pitch, gap <= 0.3 s): {pst['close_pairs']} | second note at a reference onset: {pst['second_at_reference_onset']} ({pst['share']:.2f})")
        for g in pst["by_gap"]:
            print(f"   gap {g['gap_from']:+.2f}..{g['gap_to']:+.2f} s: {g['pairs']} pairs, real onset {g['real_onset']:.2f}")
        for g in grid:
            print(f"{g['name']:20s} onset F1 {g['onset_F1']:.3f} per piece {[round(v, 3) for v in g['per_piece_onset_F1']]} | frame F1 {g['frame_F1']:.3f} | pieces {g['pieces']:.2f} | merged {g['merged']}")
        md += ["## Pairs of consecutive fused notes of one instrument and pitch with a gap of at most 0.3 s", "",
               f"{pst['close_pairs']} pairs; the second note has a reference onset (80 ms, same pitch) in {pst['second_at_reference_onset']} ({pst['share'] * 100:.0f} %). "
               "Negative gap = overlap.", "", "| gap (s) | pairs | share with a reference onset at the second note |", "|---|---:|---:|"]
        for g in pst["by_gap"]:
            md.append(f"| {g['gap_from']:+.2f} .. {g['gap_to']:+.2f} | {g['pairs']} | {g['real_onset']:.2f} |")
        md += ["", "## Merge grid on the fused notes", "",
               "The grid sets mt.ensemble.MERGE_GAP / MERGE_DIP_DB temporarily (module constants) and restores them afterwards.", "",
               "| gap (s) | dip (dB) | onset F1 | per piece | frame F1 | pieces |", "|---|---|---:|---|---:|---:|"]
        for g in grid:
            if g["name"] == "no merge":
                md.append(f"| no merge | | {g['onset_F1']:.3f} | {' / '.join(f'{v:.3f}' for v in g['per_piece_onset_F1'])} | {g['frame_F1']:.3f} | {g['pieces']:.2f} |")
            else:
                _, gp, _, dp = g["name"].split()
                md.append(f"| {gp} | {dp} | {g['onset_F1']:.3f} | {' / '.join(f'{v:.3f}' for v in g['per_piece_onset_F1'])} | {g['frame_F1']:.3f} | {g['pieces']:.2f} |")
        # rules
        cand = {"yourmt3 restricted + merge": means["yourmt3 restricted + merge"], "fused + merge": means["fused + merge"]}
        k1, k2 = cand["yourmt3 restricted + merge"], cand["fused + merge"]
        rule1 = "fused + merge" if (k2["onset_F1"] - k1["onset_F1"] >= 0.01 or (abs(k2["onset_F1"] - k1["onset_F1"]) < 0.01 and k2["frame_F1"] >= k1["frame_F1"]) or k2["onset_F1"] > k1["onset_F1"]) else "yourmt3 restricted + merge"
        nm = next(g for g in grid if g["name"] == "no merge")
        best = max((g for g in grid if g["name"] != "no merge"), key=lambda g: g["onset_F1"])
        cur = next(g for g in grid if g["name"] == f"gap {E.MERGE_GAP:.2f} dip {E.MERGE_DIP_DB:.1f}")
        rule2_cur = (cur["onset_F1"] - nm["onset_F1"] >= -0.01) and cur["pieces"] < nm["pieces"]
        rule2_best = (best["onset_F1"] - nm["onset_F1"] >= -0.01) and best["pieces"] < nm["pieces"]
        out.update({"pair_statistics": pst, "grid": grid, "rules": {
            "rule1_configuration": rule1,
            "rule2_current_numbers": {"name": cur["name"], "onset_F1_change": cur["onset_F1"] - nm["onset_F1"], "pieces_no_merge": nm["pieces"], "pieces_merge": cur["pieces"], "passes": bool(rule2_cur)},
            "best_grid_cell": {"name": best["name"], "onset_F1": best["onset_F1"], "onset_F1_change": best["onset_F1"] - nm["onset_F1"], "pieces": best["pieces"], "passes_rule2": bool(rule2_best)}}})
        md += ["", "## Rules (written before the measurement) and the choice", "",
               "1. The multi-instrument configuration is the better of \"YourMT3+ restricted + merge\" and \"fused + merge\" by the mean onset F1 of the two development pieces "
               "(difference below 0.01: by frame F1).",
               "2. The merge stays the default only if it does not lower the development mean onset F1 by more than 0.01 and lowers the pieces per reference note.", "",
               f"- Rule 1 (with the numbers in force, gap {E.MERGE_GAP} s / dip {E.MERGE_DIP_DB} dB): onset F1 yourmt3 restricted + merge {k1['onset_F1']:.3f}, fused + merge {k2['onset_F1']:.3f} -> **{rule1}**.",
               f"- Rule 2 with the stage 12b numbers ({cur['name']}): onset F1 changes by {cur['onset_F1'] - nm['onset_F1']:+.3f} ({nm['onset_F1']:.3f} -> {cur['onset_F1']:.3f}), pieces {nm['pieces']:.2f} -> {cur['pieces']:.2f}: "
               f"{'passes' if rule2_cur else '**fails**'}.",
               f"- Choice (highest development mean onset F1 in the grid): **{best['name']}** (onset F1 {best['onset_F1']:.3f}, {best['onset_F1'] - nm['onset_F1']:+.3f} against no merge; pieces {nm['pieces']:.2f} -> {best['pieces']:.2f}); "
               f"rule 2: {'passes' if rule2_best else 'fails'}."]
        print("rule 1:", rule1, "| rule 2 at the current numbers:", rule2_cur, "| best cell:", best["name"], round(best["onset_F1"], 4), "rule 2 there:", rule2_best)

    if a.choice_commit:
        f_, k_, y_ = means["fused"], means["fused + merge"], means["yourmt3 restricted + merge"]
        cmp_ = {"choice_fixed_in_commit": a.choice_commit, "chosen": {"configuration": "fused + merge", "merge_gap": E.MERGE_GAP, "merge_dip_db": E.MERGE_DIP_DB},
                "fused + merge (chosen)": k_, "fused (no merge)": f_, "yourmt3 restricted + merge": y_,
                "onset_F1_chosen_minus_fused": k_["onset_F1"] - f_["onset_F1"], "pieces_chosen_vs_fused": [k_["pieces"], f_["pieces"]],
                "onset_F1_chosen_minus_yourmt3_restricted_merge": k_["onset_F1"] - y_["onset_F1"]}
        out["comparison"] = cmp_
        md += ["## Chosen configuration", "",
               f"Fixed before the test pieces were evaluated, in commit `{a.choice_commit}`: fused + merge, gap {E.MERGE_GAP} s, dip {E.MERGE_DIP_DB} dB (see results/phenicx_choice.json).", "",
               "| configuration (mean of the pieces) | onset F1 | P | R | frame F1 | pieces | recall below C3 | family right |", "|---|---:|---:|---:|---:|---:|---:|---:|"]
        for lab, s in (("fused + merge (chosen)", k_), ("fused, no merge", f_), ("yourmt3 restricted + merge", y_)):
            md.append(f"| {lab} | {fmt(s['onset_F1'])} | {fmt(s['onset_P'])} | {fmt(s['onset_R'])} | {fmt(s['frame_F1'])} | {fmt(s['pieces'], 2)} | {fmt(s['recall_below_C3'])} | {fmt(s['family_right'])} |")
        md += ["", f"Chosen minus fused without merge: onset F1 {k_['onset_F1'] - f_['onset_F1']:+.3f}, pieces per reference note {f_['pieces']:.2f} -> {k_['pieces']:.2f}. "
               f"Chosen minus yourmt3 restricted + merge: onset F1 {k_['onset_F1'] - y_['onset_F1']:+.3f}."]
        print(f"chosen minus fused: onset F1 {k_['onset_F1'] - f_['onset_F1']:+.3f}, pieces {f_['pieces']:.2f} -> {k_['pieces']:.2f}; minus yourmt3 restricted + merge: {k_['onset_F1'] - y_['onset_F1']:+.3f}")

    md += ["", "## Notes", "",
           "- The recordings are anechoic, separately recorded tracks mixed by plain summation (mono, peak 0.9; no hall, no reverberation), four excerpts: these numbers are not concert recordings.",
           "- The reference has one note per instrument section (e.g. one \"violin\" line), not one per player; reference notes of one pitch with onsets within 0.05 s are one event.",
           "- Whether the two detectors (YourMT3+, Basic Pitch) saw this dataset in training was not checked.",
           "- Dataset PHENICX-Anechoic (Zenodo 840025), CC BY-NC-SA 3.0, non-commercial; this file contains statistics only."]
    if a.out_md:
        Path(a.out_md).write_text("\n".join(md) + "\n", encoding="utf-8")
    if a.out_json:
        out["notes"] = ["anechoic tracks mixed by plain summation, four excerpts: not concert recordings", "reference: one note per instrument section",
                        "whether the detectors saw this dataset in training was not checked", "statistics only; dataset CC BY-NC-SA 3.0"]
        Path(a.out_json).write_text(json.dumps(out, indent=1, default=float) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
