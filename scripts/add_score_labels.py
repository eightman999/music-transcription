#!/usr/bin/env python3
"""Add reference note labels (written duration, voice, staff) to an ASAP subset (evaluation data, never commit outputs).

Usage: add_score_labels.py --dataset data/asap_dev
Writes data/<name>/<slug>.labels.json: labels[i] belongs to note i of gt.json notes sorted by (onset, pitch).
Chain: gt note -> score-MIDI note (the matching that produced hand / score_beat) -> MusicXML note (pitch + quarter position).
"""
import argparse
import csv
import json
import os
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

STEP = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
MATCH_TOL = 0.02  # quarters


def _text(el, tag, default=None):
    c = el.find(tag)
    return c.text.strip() if c is not None and c.text else default


def read_xml_notes(path):
    """Pitched notes of a MusicXML file with tie chains merged:
    [{"onset_q", "dur_q", "pitch", "staff", "voice", "score_voice"}], sorted by (onset, pitch, staff, voice).
    Grace, cue and unpitched notes and rests are skipped (they still advance time where the format says so)."""
    root = ET.parse(str(path)).getroot()
    parts = root.findall("part")
    notes = []
    for pi, part in enumerate(parts, 1):
        pending = {}  # (staff, pitch) -> note dict that ends with a tie start
        offset = Fraction(0)
        divisions = Fraction(1)
        nominal = None  # measure length in quarters from the time signature
        for meas in part.findall("measure"):
            cur = Fraction(0)
            reach = Fraction(0)
            last_onset = Fraction(0)
            for el in meas:
                if el.tag == "attributes":
                    d = el.find("divisions")
                    if d is not None and d.text:
                        divisions = Fraction(d.text.strip())
                    t = el.find("time")
                    if t is not None and _text(t, "beats", "").isdigit() and _text(t, "beat-type", "").isdigit():
                        nominal = Fraction(int(_text(t, "beats")) * 4, int(_text(t, "beat-type")))
                elif el.tag == "backup":
                    cur -= Fraction(_text(el, "duration", "0")) / divisions
                elif el.tag == "forward":
                    cur += Fraction(_text(el, "duration", "0")) / divisions
                elif el.tag == "note":
                    is_chord = el.find("chord") is not None
                    grace = el.find("grace") is not None
                    dur = Fraction(_text(el, "duration", "0")) / divisions
                    onset = last_onset if is_chord else cur
                    if not is_chord and not grace:
                        last_onset = cur
                        cur += dur
                    reach = max(reach, cur)
                    if grace or el.find("cue") is not None or el.find("rest") is not None:
                        continue
                    pe = el.find("pitch")
                    if pe is None:  # unpitched
                        continue
                    step, octave = _text(pe, "step"), int(_text(pe, "octave"))
                    alter = float(_text(pe, "alter", "0"))
                    pitch = 12 * (octave + 1) + STEP[step] + int(round(alter))
                    staff = pi if len(parts) > 1 else int(_text(el, "staff", "1"))
                    voice = _text(el, "voice", "1")
                    types = {t.get("type") for t in el.findall("tie")} | {
                        t.get("type") for t in el.findall("notations/tied")}
                    abs_on = offset + onset
                    key = (staff, pitch)
                    cont = pending.get(key) if "stop" in types else None
                    if cont is not None and abs(cont["onset_q"] + cont["dur_q"] - abs_on) < Fraction(1, 1000):
                        cont["dur_q"] += dur
                        if "start" not in types:
                            del pending[key]
                        continue
                    nt = {"onset_q": abs_on, "dur_q": dur, "pitch": pitch, "staff": staff, "voice": voice}
                    notes.append(nt)
                    if "start" in types:
                        pending[key] = nt
                    else:
                        pending.pop(key, None)
            # A measure whose notes add up to the time signature length within 0.1 quarter (rounded tuplet
            # durations, a few extra ticks) advances by exactly that length, like the score MIDI; any other
            # measure (pickup, cadenza, incomplete bar) advances by what it holds.
            if nominal is not None and abs(reach - nominal) < Fraction(1, 10):
                reach = nominal
            offset += reach
    out = [{"onset_q": float(n["onset_q"]), "dur_q": float(n["dur_q"]), "pitch": n["pitch"], "staff": n["staff"],
            "voice": n["voice"], "score_voice": f"{n['staff']}:{n['voice']}"} for n in notes]
    out.sort(key=lambda n: (n["onset_q"], n["pitch"], n["staff"], n["voice"]))
    return out


def match_xml_midi(xml_notes, midi_notes, tol=MATCH_TOL):
    """One-to-one match by equal pitch and onset within `tol` quarters.
    midi_notes: [(track, index, pitch, quarter)]. Returns {(track, index): xml index}.
    Duplicates at one position are paired in order, staff 1 with track 0 first."""
    by_p_x = defaultdict(list)
    for i, n in enumerate(xml_notes):
        by_p_x[n["pitch"]].append(i)
    by_p_m = defaultdict(list)
    for m in midi_notes:
        by_p_m[m[2]].append(m)
    out = {}
    for p, ms in by_p_m.items():
        xs = sorted(by_p_x.get(p, []), key=lambda i: (xml_notes[i]["onset_q"], xml_notes[i]["staff"], xml_notes[i]["voice"]))
        ms = sorted(ms, key=lambda m: (m[3], m[0], m[1]))
        a = b = 0
        while a < len(xs) and b < len(ms):
            dx = xml_notes[xs[a]]["onset_q"] - ms[b][3]
            if abs(dx) <= tol:
                out[(ms[b][0], ms[b][1])] = xs[a]
                a += 1
                b += 1
            elif dx < 0:
                a += 1
            else:
                b += 1
    return out


def build_labels(gt_notes_sorted, perf_midi_ref, xml_notes, match):
    labels = []
    for ref in perf_midi_ref:
        j = match.get(ref) if ref is not None else None
        if j is None:
            labels.append({"score_dur_q": None, "score_voice": None, "score_staff": None})
        else:
            n = xml_notes[j]
            labels.append({"score_dur_q": n["dur_q"], "score_voice": n["score_voice"], "score_staff": n["staff"]})
    return labels


def perf_path_of_slug(cache, slug):
    for r in csv.DictReader(open(cache / "metadata.csv", encoding="utf-8")):
        if r["midi_performance"][:-4].replace("/", "__") == slug:
            return r["midi_performance"]
    raise KeyError(slug)


def process(dpath, slug, cache, ann_all, meta_cache):
    from fetch_asap_subset import score_midi_notes, sha256, warp_and_match_idx

    gt_path = dpath / f"{slug}.gt.json"
    gt = json.load(open(gt_path))
    stored = gt["notes"]
    mp = perf_path_of_slug(cache, slug)
    an = ann_all[mp]
    hand, beat, midi_ref = warp_and_match_idx(str(dpath / f"{slug}.score.mid"), stored, an["midi_score_beats"],
                                              an["performance_beats"])
    same_h = [h == n.get("hand") for h, n in zip(hand, stored)]
    same_b = [b == n.get("score_beat") for b, n in zip(beat, stored)]
    check = {"notes": len(stored), "hand_equal": sum(same_h), "score_beat_equal": sum(same_b),
             "ok": all(same_h) and all(same_b)}
    res = {"slug": slug, "consistency": check}
    if not check["ok"]:
        return res
    order = sorted(range(len(stored)), key=lambda i: (stored[i]["onset"], stored[i]["pitch"]))
    xml_notes = read_xml_notes(dpath / f"{slug}.score.musicxml")
    midi_notes = score_midi_notes(str(dpath / f"{slug}.score.mid"))
    match = match_xml_midi(xml_notes, midi_notes)
    labels = build_labels([stored[i] for i in order], [midi_ref[i] for i in order], xml_notes, match)
    n_lab = sum(1 for l in labels if l["score_dur_q"] is not None)
    voices = defaultdict(int)
    for l in labels:
        if l["score_voice"] is not None:
            voices[l["score_voice"]] += 1
    cov = {"gt_notes": len(stored), "labelled": n_lab, "xml_notes": len(xml_notes), "midi_notes": len(midi_notes),
           "xml_matched_to_midi": len(match)}
    doc = {"source": {"musicxml_sha256": sha256(dpath / f"{slug}.score.musicxml"),
                      "score_midi_sha256": sha256(dpath / f"{slug}.score.mid"), "gt_sha256": sha256(gt_path)},
           "coverage": cov, "labels": labels}
    with open(dpath / f"{slug}.labels.json", "w") as f:
        json.dump(doc, f)
    res.update(coverage=cov, voices=dict(sorted(voices.items())),
               xml_unmatched=len(xml_notes) - len(match), midi_unmatched=len(midi_notes) - len(match))
    return res


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", required=True)
    ap.add_argument("--cache", default=str(ROOT / "data/_downloads/asap"))
    a = ap.parse_args(argv)
    dpath = Path(a.dataset)
    if not dpath.is_absolute():
        dpath = ROOT / dpath
    cache = Path(a.cache)
    ann_all = json.load(open(cache / "asap_annotations.json"))
    slugs = sorted(p.name[: -len(".gt.json")] for p in dpath.glob("*.gt.json"))
    bad = 0
    for s in slugs:
        r = process(dpath, s, cache, ann_all, None)
        c = r["consistency"]
        print(f"{s}\n  consistency: hand {c['hand_equal']}/{c['notes']} score_beat {c['score_beat_equal']}/{c['notes']} "
              f"-> {'OK' if c['ok'] else 'MISMATCH (no labels written)'}")
        if not c["ok"]:
            bad += 1
            continue
        print(f"  coverage: {r['coverage']}  xml_unmatched={r['xml_unmatched']} midi_unmatched={r['midi_unmatched']}")
        print(f"  voices: {r['voices']}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
