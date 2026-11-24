#!/usr/bin/env python3
"""Build the ASAP evaluation subset (CC BY-NC-SA 4.0; evaluation use only, never commit outputs).

Audio comes from the MAESTRO v3 zip (single members via remotezip). `hand` / `score_beat` per
performance note are derived by warping the score MIDI onto the performance with the shared beat
annotations and matching notes (mir_eval). Usage: fetch_asap_subset.py --out data/asap5
"""
import argparse, csv, hashlib, json, os, shutil, socket, sys, urllib.request
from pathlib import Path

import numpy as np
import pretty_midi, soundfile as sf
import mir_eval.transcription as met
import remotezip
import urllib3.util.connection

urllib3.util.connection.allowed_gai_family = lambda: socket.AF_INET  # IPv6 routes hang here
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from mt.gt import midi_to_gt
from mt.schema import save_json

RAW = "https://raw.githubusercontent.com/fosfrancesco/asap-dataset/master/"
MAESTRO_ZIP = "https://storage.googleapis.com/magentadata/datasets/maestro/v3.0.0/maestro-v3.0.0.zip"
RULE = ("metadata.csv sorted by midi_performance; maestro midi in test split; start/end empty; aligned; exactly one "
        "time and key signature; MAESTRO duration 90..420 s; composer not yet picked; stop at n")


def select_rows(meta, maestro, ann, n=5, exclude_folders=(), allow_key_changes=False, one_per_piece=False):
    exclude = set(exclude_folders)
    test = {r["midi_filename"]: r for r in maestro if r["split"] == "test"}
    out, seen = [], set()
    for r in sorted(meta, key=lambda r: r["midi_performance"]):
        m = test.get(r["maestro_midi_performance"].replace("{maestro}/", "", 1))
        a = ann.get(r["midi_performance"])
        if m is None or r["start"] or r["end"] or a is None or not a["score_and_performance_aligned"]:
            continue
        if r["folder"] in exclude:
            continue
        if len(a["perf_time_signatures"]) != 1 or (not allow_key_changes and len(a["perf_key_signatures"]) != 1):
            continue
        if not a["perf_key_signatures"]:
            continue
        key = r["folder"] if one_per_piece else r["composer"]
        if not 90 <= float(m["duration"]) <= 420 or key in seen:
            continue
        seen.add(key)
        out.append(r)
        if len(out) >= n:
            break
    return out


def select_folders(meta, maestro, ann, folders, min_duration=90, max_duration=420):
    """For each listed piece folder (in order) the first performance (sorted by midi_performance) with a MAESTRO row in any
    split, empty start / end, aligned, exactly one time signature and a MAESTRO duration within the limits.
    Returns [(row, maestro_row)]; raises ValueError naming the folder and the failed condition."""
    by_name = {r["midi_filename"]: r for r in maestro}
    out = []
    for f in folders:
        cands = sorted((r for r in meta if r["folder"] == f), key=lambda r: r["midi_performance"])
        if not cands:
            raise ValueError(f"{f}: no performance in metadata.csv")
        best, fails = None, []
        for r in cands:
            m = by_name.get(r["maestro_midi_performance"].replace("{maestro}/", "", 1))
            a = ann.get(r["midi_performance"])
            if m is None:
                why = "no MAESTRO row"
            elif r["start"] or r["end"]:
                why = "start/end not empty"
            elif a is None or not a["score_and_performance_aligned"]:
                why = "not aligned"
            elif len(a["perf_time_signatures"]) != 1:
                why = f"{len(a['perf_time_signatures'])} time signatures"
            elif not a["perf_key_signatures"]:
                why = "no key signature"
            elif not min_duration <= float(m["duration"]) <= max_duration:
                why = f"MAESTRO duration {m['duration']} outside {min_duration}..{max_duration}"
            else:
                best = (r, m)
                break
            fails.append(f"{r['midi_performance']}: {why}")
        if best is None:
            raise ValueError(f"{f}: no qualifying performance ({'; '.join(fails)})")
        out.append(best)
    return out


def _score_tracks(pm):
    tracks = [i for i in pm.instruments if i.notes]
    if len(tracks) != 2:
        raise ValueError(f"score MIDI has {len(tracks)} non-empty tracks, expected 2")
    tracks.sort(key=lambda i: -np.mean([n.pitch for n in i.notes]))
    return tracks


def warp_and_match_idx(score_midi, perf_notes, score_beats, perf_beats, tol=0.1):
    """Like warp_and_match, plus `midi_ref`: per performance note the (hand - 1, index in that track's notes)
    of the matched score-MIDI note (None when unmatched)."""
    assert len(score_beats) == len(perf_beats)
    pm = score_midi if isinstance(score_midi, pretty_midi.PrettyMIDI) else pretty_midi.PrettyMIDI(score_midi)
    tracks = _score_tracks(pm)
    sb, pb, idx = np.asarray(score_beats), np.asarray(perf_beats), np.arange(len(score_beats))
    ref = [(n.start, n.end, n.pitch, h, k) for h, t in enumerate(tracks, 1) for k, n in enumerate(t.notes)
           if sb[0] <= n.start <= sb[-1]]
    s = np.array([r[0] for r in ref]); e = np.array([r[1] for r in ref])
    w = np.interp(s, sb, pb)
    we = np.maximum(np.interp(e, sb, pb, right=None), w + 1e-3)
    hz = lambda p: 440.0 * 2.0 ** ((np.asarray(p, float) - 69) / 12)
    est_iv = np.array([[n["onset"], max(n["offset"], n["onset"] + 1e-3)] for n in perf_notes])
    matches = met.match_notes(np.c_[w, we], hz([r[2] for r in ref]), est_iv, hz([n["pitch"] for n in perf_notes]),
                              onset_tolerance=tol, offset_ratio=None)
    b = np.interp(s, sb, idx)
    hand, beat = [None] * len(perf_notes), [None] * len(perf_notes)
    midi_ref = [None] * len(perf_notes)
    for ri, ei in matches:
        hand[ei], beat[ei] = ref[ri][3], round(float(b[ri]), 4)
        midi_ref[ei] = (ref[ri][3] - 1, ref[ri][4])
    return hand, beat, midi_ref


def score_midi_notes(score_midi):
    """Notes of the score MIDI as (track, index, pitch, quarter) with the track order of warp_and_match
    (track 0 = higher mean pitch); quarter = tick / resolution."""
    pm = score_midi if isinstance(score_midi, pretty_midi.PrettyMIDI) else pretty_midi.PrettyMIDI(score_midi)
    tracks = _score_tracks(pm)
    return [(h, k, n.pitch, pm.time_to_tick(n.start) / pm.resolution) for h, t in enumerate(tracks) for k, n in enumerate(t.notes)]


def warp_and_match(score_midi, perf_notes, score_beats, perf_beats, tol=0.1):
    """Return (hand, score_beat) lists (None when unmatched) aligned with perf_notes (sorted by onset, pitch)."""
    hand, beat, _ = warp_and_match_idx(score_midi, perf_notes, score_beats, perf_beats, tol)
    return hand, beat


def manifest_folders(manifest_path, meta):
    """Piece folders (metadata `folder` column) covered by the performances of a manifest."""
    by_slug = {r["midi_performance"][:-4].replace("/", "__"): r["folder"] for r in meta}
    return {by_slug[p["slug"]] for p in json.load(open(manifest_path))["pieces"]}


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def cached(cache, rel):
    p = cache / rel
    if not p.exists():
        p.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(RAW + rel, p)
    return p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--cache", default="data/_downloads/asap")
    ap.add_argument("--n", type=int, default=5)
    ap.add_argument("--exclude-manifest", action="append", default=[],
                    help="manifest.json of another set; its piece folders are skipped (repeatable)")
    ap.add_argument("--allow-key-changes", action="store_true", help="drop the 'exactly one key signature' condition")
    ap.add_argument("--one-per-piece", action="store_true", help="first qualifying performance per piece folder (not per composer)")
    ap.add_argument("--folders", help="comma-separated piece folders, taken in this order (any MAESTRO split, key changes allowed)")
    ap.add_argument("--folders-file", help="file with one piece folder per line (alternative to --folders)")
    ap.add_argument("--min-duration", type=float, default=90)
    ap.add_argument("--max-duration", type=float, default=420)
    ap.add_argument("--list-only", action="store_true", help="print the selection and exit")
    a = ap.parse_args()
    out, cache = Path(a.out), Path(a.cache)
    out.mkdir(parents=True, exist_ok=True)
    meta = list(csv.DictReader(open(cache / "metadata.csv", encoding="utf-8")))
    maestro = list(csv.DictReader(open(cache / "maestro-v3.0.0.csv", encoding="utf-8")))
    ann = json.load(open(cache / "asap_annotations.json"))
    excl = set().union(*[manifest_folders(m, meta) for m in a.exclude_manifest]) if a.exclude_manifest else set()
    flist = None
    if a.folders:
        flist = [x.strip() for x in a.folders.split(",") if x.strip()]
    elif a.folders_file:
        flist = [x.strip() for x in open(a.folders_file) if x.strip()]
    if flist is not None:
        sel = select_folders(meta, maestro, ann, flist, a.min_duration, a.max_duration)
        rows = [r for r, _ in sel]
    else:
        rows = select_rows(meta, maestro, ann, a.n, excl, a.allow_key_changes, a.one_per_piece)
    if a.list_only:
        for r in rows:
            m = next(x for x in maestro if x["midi_filename"] == r["maestro_midi_performance"].replace("{maestro}/", "", 1))
            print(r["midi_performance"], r["folder"], m["split"], m["duration"], list(ann[r["midi_performance"]]["perf_time_signatures"].values())[0][0])
        return
    if flist is None and a.n == 5 and not (a.exclude_manifest or a.allow_key_changes or a.one_per_piece) and [r["midi_performance"] for r in rows] != [
            "Beethoven/Piano_Sonatas/10-1/Hou02M.mid", "Chopin/Etudes_op_10/12/Bult-ItoS04M.mid",
            "Liszt/Transcendental_Etudes/10/CaoJ03M.mid", "Rachmaninoff/Preludes_op_23/6/Nikiforov14M.mid",
            "Schubert/Piano_Sonatas/664-1/BuiJL06M.mid"]:
        sys.exit("unexpected selection: " + str([r["midi_performance"] for r in rows]))
    mrow = {r["midi_filename"]: r for r in maestro}
    pieces = []
    with remotezip.RemoteZip(MAESTRO_ZIP) as rz:
        for r in rows:
            mp = r["midi_performance"]
            slug = mp[:-4].replace("/", "__")
            m = mrow[r["maestro_midi_performance"].replace("{maestro}/", "", 1)]
            assert flist is not None or m["split"] == "test"
            wav = out / f"{slug}.wav"
            info = rz.getinfo("maestro-v3.0.0/" + m["audio_filename"])
            if not (wav.exists() and wav.stat().st_size == info.file_size):
                with rz.open(info) as src, open(str(wav) + ".part", "wb") as dst:
                    shutil.copyfileobj(src, dst)
                os.replace(str(wav) + ".part", wav)
            files = {k: cached(cache, r[k]) for k in ("xml_score", "midi_score", "midi_performance")}
            shutil.copy(files["midi_performance"], out / f"{slug}.mid")
            shutil.copy(files["xml_score"], out / f"{slug}.score.musicxml")
            shutil.copy(files["midi_score"], out / f"{slug}.score.mid")
            an = ann[mp]
            gt = midi_to_gt(str(out / f"{slug}.mid"))
            hand, beat = warp_and_match(str(files["midi_score"]), gt["notes"], an["midi_score_beats"], an["performance_beats"])
            for nt, h, b in zip(gt["notes"], hand, beat):
                nt["hand"], nt["score_beat"] = h, b
            save_json({"backend": "ground_truth", "audio": wav.name, "notes": gt["notes"], "pedal": gt["pedal"]},
                      str(out / f"{slug}.gt.json"))
            (ts,) = an["perf_time_signatures"].values()
            ks = list(an["perf_key_signatures"].values())[0]  # first key signature (dict order = score order)
            num, den = map(int, ts[0].split("/"))
            ann_out = {"beats": an["performance_beats"], "downbeats": an["performance_downbeats"],
                       "time_signature": [num, den], "beats_per_bar": ts[1], "key_fifths": ks[1]}
            if len(an["perf_key_signatures"]) > 1:
                ann_out["key_changes"] = True
            json.dump(ann_out, open(out / f"{slug}.ann.json", "w"))
            pm = pretty_midi.PrettyMIDI(str(out / f"{slug}.mid"))
            pieces.append({"slug": slug, "composer": r["composer"], "title": r["title"],
                           "maestro_audio": m["audio_filename"], "maestro_midi": m["midi_filename"], "split": m["split"],
                           "duration": float(m["duration"]), "notes": len(gt["notes"]),
                           "matched_notes": sum(h is not None for h in hand),
                           "beats": len(an["performance_beats"]), "downbeats": len(an["performance_downbeats"]),
                           "time_signature": [num, den], "time_signature_asap": ts[0], "key_fifths": ks[1], "key_changes": len(an["perf_key_signatures"]) > 1,
                           "wav_sha256": sha256(wav),
                           "wav_duration": sf.info(str(wav)).duration, "midi_end_time": pm.get_end_time()})
            print(slug, {k: pieces[-1][k] for k in ("notes", "matched_notes", "wav_duration", "midi_end_time")})
    extra = {}
    if flist is not None:
        extra = {"detector_leak": True, "folders": flist}
    rule = (RULE + ("; excluded piece folders of " + ", ".join(a.exclude_manifest) if a.exclude_manifest else "")
            + ("; key changes allowed" if a.allow_key_changes else "") + ("; one per piece folder" if a.one_per_piece else ""))
    if flist is not None:
        rule = (f"explicit piece-folder list (operator's, assigned mechanically by alternating through the sorted candidates of each time signature); "
                f"per folder the first performance (sorted by midi_performance) with a MAESTRO v3 row in any split, empty start/end, aligned, exactly one "
                f"time signature, MAESTRO duration {a.min_duration:g}..{a.max_duration:g} s; key changes allowed. "
                f"detector_leak: the note detectors were trained on these MAESTRO train/validation recordings, so the transkun tier is optimistic here; "
                f"the gt tier and the beat tracker (held-out checkpoints) are not affected")
    json.dump({**extra, "source_urls": [RAW, MAESTRO_ZIP], "licence": "CC BY-NC-SA 4.0 (ASAP), CC BY-NC-SA 4.0 (MAESTRO); evaluation only",
               "selection_rule": rule, "pieces": pieces}, open(out / "manifest.json", "w"), indent=2)


if __name__ == "__main__":
    main()
