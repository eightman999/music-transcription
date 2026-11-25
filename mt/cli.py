#!/usr/bin/env python3
"""Command-line interface for music transcription.

Usage:
    uv run python -m mt.cli transcribe <in.wav> --backend naive --bpm 120 -o <outdir>
"""

import json
import os
import sys
import argparse
import shutil
import subprocess
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

# Import from mt package
from mt.backends import run_backend
from mt.schema import load_json
from mt.score.beats import load_beat_json
from mt.score.fixed import fixed_bpm_score
from mt.score.pipeline import DEFAULT_COMPOUND, DEFAULT_COMPOUND_THRESHOLD, DEFAULT_MAX_GAP, DEFAULT_OFFSETS, DEFAULT_TRIPLETS, DEFAULT_VOICES, _compound_suffix, make_score, method_suffix
from mt.score.model import save_score
from mt.score.write import write_midi, write_musicxml
from mt.score.check import check_musescore_loads, check_musicxml


def main():
    parser = argparse.ArgumentParser(description="Music Transcription CLI")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # Transcribe command
    transcribe_parser = subparsers.add_parser("transcribe", help="Transcribe audio to sheet music")
    transcribe_parser.add_argument("input_wav", type=str, help="Input WAV file")
    transcribe_parser.add_argument("--backend", type=str, default="naive", 
                                   help="Backend to use (default: naive)")
    transcribe_parser.add_argument("--bpm", type=float, default=120.0,
                                   help="BPM for quantization (default: 120)")
    transcribe_parser.add_argument("-o", "--output", type=str, required=True,
                                   help="Output directory")
    transcribe_parser.add_argument("--hand-split", type=int, default=60,
                                   help="MIDI pitch to split hands (default: 60 = C4)")
    
    transcribe_parser.add_argument("--beats", type=str, default="fixed",
                                   help="Beat source: fixed (fixed BPM), midi (MIDI-only tracker) "
                                        "or a beat backend name under beat_backends/ (default: fixed)")
    transcribe_parser.add_argument("--beat-checkpoint", type=str, default=None,
                                   help="Checkpoint name passed to the beat backend")
    transcribe_parser.add_argument("--hands", type=str, default="tracking", choices=["tracking", "fixed"],
                                   help="Hand split for --beats midi / backend (default: tracking)")
    transcribe_parser.add_argument("--downbeats-from", type=str, default=None,
                                   help="Optional second beat backend (same checkpoint) whose downbeats replace those of "
                                        "--beats; the documented command is --beats beat_this_dbn --downbeats-from beat_this")
    transcribe_parser.add_argument("--meter", type=str, default="global", choices=["global", "anchored"],
                                   help="Meter mode for --beats midi / backend: one global numerator/phase, or a grid "
                                        "anchored on the tracker's downbeats (default: global)")
    transcribe_parser.add_argument("--beat-fix", type=str, default="none", choices=["none", "dedupe", "unify", "regrid"],
                                   help="Make the beat backend's output metrically consistent before the meter step; regrid keeps the "
                                        "tracker's beats at the piece's main level and re-tracks the rest on the note onsets (default: none)")

    transcribe_parser.add_argument("--triplets", type=str, default=DEFAULT_TRIPLETS, choices=["t0", "both", "none"],
                                   help="Triplet rule of the quantiser for --beats midi / backend (default: both)")
    transcribe_parser.add_argument("--voices", type=str, default=DEFAULT_VOICES, choices=["single", "sustain3", "sustain6"],
                                   help="Voice assignment inside each staff (default: single)")
    transcribe_parser.add_argument("--max-gap", type=int, default=DEFAULT_MAX_GAP,
                                   help="Close gaps of up to this many ticks between notes of one voice (default: 12)")

    transcribe_parser.add_argument("--offsets", type=str, default=DEFAULT_OFFSETS, choices=["key", "pedal", "pedal_outer"],
                                   help="Note ends: key-up time, or the sounding length with the sustain pedal for every note (pedal) "
                                        "or for the outer lines only (pedal_outer) (default: " + DEFAULT_OFFSETS + ")")
    transcribe_parser.add_argument("--no-pedal", action="store_true",
                                   help="Do not pass the backend's sustain-pedal spans on (no pedal in the score JSON and the MIDI)")
    transcribe_parser.add_argument("--pedal-marks", action="store_true",
                                   help="Write the sustain-pedal spans as pedal marks in the lower staff of the MusicXML (MuseScore plays them; "
                                        "it drops the MIDI controller; default: off)")
    transcribe_parser.add_argument("--compound", nargs="?", const="on", default=None, choices=["off", "on", "auto"],
                                   help="Compound meter (6/8, 9/8, 12/8; the beats are dotted quarters): off (default), on, or auto "
                                        "(compound when the ternary share S3 of the beats reaches --compound-threshold); "
                                        "a bare --compound means on; default: " + {False: "off", True: "on", "auto": "auto"}[DEFAULT_COMPOUND] + " (off for --beats fixed)")
    transcribe_parser.add_argument("--compound-threshold", type=float, default=DEFAULT_COMPOUND_THRESHOLD,
                                   help="Threshold of --compound auto on the ternary share S3 (default: %(default)s)")

    transcribe_parser.add_argument("--pulse-group", type=int, default=1, choices=[1, 3],
                                   help="3 = the tracked beats are the eighths of a compound meter: group them in threes and write 6/8, 9/8 or 12/8 "
                                        "(an explicit option, not a default; tried on one recording only; default: 1)")
    transcribe_parser.add_argument("--compound-bar", type=int, default=2, choices=[2, 3, 4],
                                   help="With --pulse-group 3: dotted-quarter beats per bar, i.e. 6/8, 9/8 or 12/8 (default: 2)")
    transcribe_parser.add_argument("--midi-tempo", type=str, default="constant", choices=["constant", "performed"],
                                   help="MIDI tempo map: one constant tempo, or one tempo event per beat so that the MIDI follows the "
                                        "performance's timing (default: constant)")
    transcribe_parser.add_argument("--cents", type=str, default="off", choices=["off", "measure"],
                                   help="measure: read the input wav and measure each detected note's pitch in cents (stored in the score JSON, "
                                        "tuning.json / tuning.md written; default: off)")
    transcribe_parser.add_argument("--microtones", type=str, default="off", choices=["off", "quarter"],
                                   help="quarter: a note at least 25 cents from its key (relative to the tuning offset) is written a quarter tone "
                                        "above / below in the MusicXML; needs --cents measure (default: off)")
    transcribe_parser.add_argument("--midi-cents", type=str, default="off", choices=["off", "bend"],
                                   help="bend: a note at least 10 cents from its key (relative to the tuning offset) is played with a pitch bend "
                                        "(extra piano channels, pool of 12); needs --cents measure (default: off)")
    transcribe_parser.add_argument("--dynamics", type=str, default="backend", choices=["backend", "measure"],
                                   help="measure: the MIDI velocities are measured on the input wav at each note's own pitch "
                                        "(dynamics.json written) instead of the backend's velocities (default: backend)")

    tracks_parser = subparsers.add_parser("tracks", help="Multi-track MIDI (one track per instrument) from a detection")
    tracks_parser.add_argument("input_wav", type=str, help="Input WAV file")
    tracks_parser.add_argument("-o", "--output", type=str, required=True, help="Output directory")
    tracks_parser.add_argument("--backend", type=str, default="yourmt3", help="Backend to run (default: yourmt3)")
    tracks_parser.add_argument("--notes-json", type=str, default=None,
                               help="An existing detection JSON; the backend is not run")
    tracks_parser.add_argument("--dynamics", type=str, default="measure", choices=["measure", "backend"],
                               help="measure: velocities measured on the wav; backend: the detection's velocities (default: measure)")
    tracks_parser.add_argument("--instruments", type=str, default=None,
                               help="Comma-separated instrument names to keep, e.g. \"Strings,Reed,Pipe,Brass\": drum events and duplicates are dropped, "
                                    "other notes are played by the nearest allowed instrument (default: none = keep everything)")
    tracks_parser.add_argument("--merge", type=str, default="audio", choices=["audio", "off"],
                               help="audio: pieces of a held note (touching, same instrument and pitch, no fall in level on the wav) are joined (default: audio)")
    tracks_parser.add_argument("--add-from", type=str, default=None, metavar="NAME",
                               help="Run this backend on the wav and add its notes that the first detector lacks (after --instruments, before --merge)")
    tracks_parser.add_argument("--add-json", type=str, default=None, metavar="FILE",
                               help="An existing detection JSON of the second detector (the backend is not run)")
    tracks_parser.add_argument("--beats", type=str, default=None, metavar="NAME",
                               help="A beat backend: tracks.mid then carries the tempo map and the time signature; tempo.json is written")
    tracks_parser.add_argument("--downbeats-from", type=str, default=None, metavar="NAME",
                               help="Optional second beat backend whose downbeats replace those of --beats")
    tracks_parser.add_argument("--beats-json", type=str, default=None, metavar="FILE",
                               help="An existing beat JSON with beats and downbeats (no backend run)")
    tracks_parser.add_argument("--quantize", type=int, default=None, metavar="N",
                               help="With --beats / --beats-json: round every note start and end in tracks.mid to 1/N of a beat (N divides 480, e.g. 4 = sixteenths; default: none)")
    tracks_parser.add_argument("--split-strings", type=str, default=None, choices=["ensemble", "solo"],
                               help="Split the Strings notes into Violin I, Violin II, Viola, Cello and Contrabass (register + continuity), after the merge: "
                                    "ensemble keeps the string-ensemble program (for listening), solo gives each part its solo program (for a score); tracks are then in score order")
    tracks_parser.add_argument("--render", action="store_true",
                               help="Also render tracks.mid with macOS's General MIDI synthesizer in exact MIDI time: tracks.wav and, with ffmpeg, tracks.mp3 (macOS only)")

    render_parser = subparsers.add_parser("render", help="Render a MIDI file to a wav / mp3 in exact MIDI time (macOS's built-in General MIDI synthesizer)")
    render_parser.add_argument("input_mid", type=str, help="Input MIDI file")
    render_parser.add_argument("-o", "--output", type=str, required=True, help="Output .wav or .mp3 (mp3 needs ffmpeg)")

    args = parser.parse_args()
    
    if args.command == "transcribe":
        transcribe(args)
    elif args.command == "tracks":
        tracks(args)
    elif args.command == "render":
        render(args)
    else:
        parser.print_help()
        sys.exit(1)


def measure_dynamics(input_wav, notes, output_dir):
    """Measure the level of every note on the wav; writes dynamics.json and prints one line. Returns the velocities (aligned with notes)."""
    from mt.score.dynamics import dynamics_summary, load_mono, measure_levels, velocities_from_levels

    samples, sr = load_mono(input_wav)
    levels = measure_levels(samples, sr, notes)
    vel = velocities_from_levels(levels)
    summary = dynamics_summary(levels, vel)
    with open(os.path.join(output_dir, "dynamics.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=1, ensure_ascii=False)
        f.write("\n")
    vp = summary["velocity_percentiles"]
    pct = f"{vp['p5']:.0f}/{vp['p50']:.0f}/{vp['p95']:.0f}" if vp else "-/-/-"
    print(f"dynamics: measured {summary['measured']} of {summary['notes']} notes, velocity p5/p50/p95 {pct}")
    return levels, vel


def tracks(args):
    """Multi-track MIDI from a detection (the backend's, or an existing detection JSON)."""
    from mt.tracks import tempo_summary, write_tracks_midi

    if args.downbeats_from and not args.beats:
        raise SystemExit("--downbeats-from needs --beats")
    if args.quantize is not None and not (args.beats or args.beats_json):
        raise SystemExit("--quantize needs --beats or --beats-json")
    if args.beats and args.beats_json:
        raise SystemExit("--beats and --beats-json are exclusive")
    output_dir = args.output
    os.makedirs(output_dir, exist_ok=True)
    notes_json = os.path.join(output_dir, "notes.json")
    if args.notes_json:
        data = load_json(args.notes_json)
    else:
        tmp_json = os.path.join(output_dir, "tmp_notes.json")
        print(f"Running backend {args.backend}...")
        wall_time, peak_rss = run_backend(args.backend, args.input_wav, tmp_json)
        print(f"Backend completed in {wall_time:.2f}s, peak RSS: {peak_rss/1024:.1f} MB")
        data = load_json(tmp_json)
        os.remove(tmp_json)
    notes = sorted(data["notes"], key=lambda n: (n["onset"], n["pitch"]))
    data = dict(data)
    data["notes"] = notes
    with open(notes_json, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False)
    detected = len(notes)
    instruments_report = None
    merged = None
    if args.instruments:
        from mt.ensemble import restrict_instruments

        notes, instruments_report = restrict_instruments(notes, args.instruments.split(","))
        r = instruments_report
        print(f"instruments: {detected} detected, {r['drums_dropped']} drum events and {r['duplicates_dropped']} duplicates dropped, "
              f"{r['reassigned_context']} moved by context and {r['reassigned_largest']} to the largest instrument "
              f"(to: {r['reassigned_to']}), {len(notes)} notes")
    added = None
    if args.add_from or args.add_json:
        from mt.ensemble import add_notes

        if args.add_json:
            second = load_json(args.add_json)["notes"]
        else:
            second_json = os.path.join(output_dir, "add_notes.json")
            print(f"Running backend {args.add_from}...")
            wall_time, peak_rss = run_backend(args.add_from, args.input_wav, second_json)
            print(f"Backend completed in {wall_time:.2f}s, peak RSS: {peak_rss/1024:.1f} MB")
            second = load_json(second_json)["notes"]
        before = len(notes)
        notes, added = add_notes(notes, second)
        print(f"add: {len(second)} notes of the second detector, {added['already_present']} already present, {added['added']} added "
              f"(to: {added['added_to']}), {before} -> {len(notes)} notes")
    if args.merge == "audio":
        from mt.ensemble import merge_fragments
        from mt.score.dynamics import load_mono

        before = len(notes)
        samples, sr = load_mono(args.input_wav)
        notes, merged = merge_fragments(samples, sr, notes)
        print(f"merge: {merged} merges, {before} -> {len(notes)} notes")
    split = None
    if args.split_strings:
        from mt.ensemble import split_strings

        notes, split = split_strings(notes, args.split_strings)
        print(f"split: {split['split']} string notes into " + ", ".join(f"{k} {v}" for k, v in split["notes_per_part"].items()) + f" ({args.split_strings} programs)")
    velocities = None
    if args.dynamics == "measure":
        _, velocities = measure_dynamics(args.input_wav, notes, output_dir)
        velocities = [n["velocity"] if n.get("is_drum") else v for n, v in zip(notes, velocities)]
    midi_path = os.path.join(output_dir, "tracks.mid")
    beat_kwargs = {}
    if args.beats or args.beats_json:
        if args.beats_json:
            beat_info = load_beat_json(args.beats_json)
            beat_info["name"] = f"beats_json:{os.path.basename(args.beats_json)}"
        else:
            beat_info = run_beat_backend(args.beats, args.input_wav, os.path.join(output_dir, "beats.json"))
            if args.downbeats_from:
                beat_info = combine_beats(beat_info, run_beat_backend(args.downbeats_from, args.input_wav,
                                                                      os.path.join(output_dir, "beats_downbeats.json")))
        beat_kwargs = {"beats": beat_info["beats"], "downbeats": beat_info["downbeats"], "quantize": args.quantize}
        summary = tempo_summary(beat_info["beats"], beat_info["downbeats"], notes)
        with open(os.path.join(output_dir, "tempo.json"), "w", encoding="utf-8") as f:
            json.dump(dict(summary, beat_backend=beat_info["name"], quantize=args.quantize), f, indent=1, ensure_ascii=False)
            f.write("\n")
        bp = summary["bpm_percentiles"]
        print(f"tempo: {summary['beats']} beats, {summary['numerator']}/4, pickup {summary['pickup']}, "
              f"bpm p5/p50/p95 {bp['p5']:.0f}/{bp['p50']:.0f}/{bp['p95']:.0f}, "
              f"file starts {summary['offset_seconds']:.3f} s before the recording's time 0"
              + (f", notes rounded to 1/{args.quantize} beat" if args.quantize else ""))
    if args.split_strings:
        beat_kwargs["order"] = "score"
    info = write_tracks_midi(notes, midi_path, velocities=velocities, **beat_kwargs)
    written = [dict(n, velocity=min(127, max(1, int(velocities[i]) if velocities is not None else int(n["velocity"])))) for i, n in enumerate(notes)]
    cleanup = {"instruments": instruments_report, "merged": merged, "detected": detected, "written": len(notes)}
    if args.add_from or args.add_json or args.beats or args.beats_json:
        cleanup["added"] = added  # the key exists only with the stage 12c options (without them the file is byte-identical to stage 12b)
    if args.split_strings:
        cleanup["split"] = split  # only with --split-strings (stage 12e)
    with open(os.path.join(output_dir, "tracks_notes.json"), "w", encoding="utf-8") as f:
        json.dump({"notes": written, "clean-up": cleanup}, f, ensure_ascii=False)
    for t in info:
        print(f"track: {t['name']} (program {t['program']}{', drums' if t['is_drum'] else ''}), {t['notes']} notes, median velocity {t['velocity_median']:g}")
    print(f"  notes_json: {notes_json}\n  midi: {midi_path}")
    if args.render:
        wav_path = os.path.join(output_dir, "tracks.wav")
        render_file(midi_path, wav_path)
        if shutil.which("ffmpeg"):
            wav_to_mp3(wav_path, os.path.join(output_dir, "tracks.mp3"))
        else:
            print("ffmpeg not found: tracks.mp3 not written")


def wav_to_mp3(wav_path, mp3_path):
    """wav -> mp3 with ffmpeg; raises SystemExit with a message when ffmpeg is missing or fails."""
    if not shutil.which("ffmpeg"):
        raise SystemExit("ffmpeg is needed for .mp3 output (install ffmpeg or write a .wav)")
    r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav_path), "-codec:a", "libmp3lame", "-q:a", "2", str(mp3_path)],
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(f"ffmpeg failed: {r.stderr.strip()[-300:]}")
    print(f"mp3: {mp3_path}")


def render_file(midi_path, out_path):
    """Render a MIDI file to out_path (.wav, or .mp3 through ffmpeg). Prints one line; raises SystemExit with a message on failure."""
    from mt.render import render_midi

    out_path = str(out_path)
    mp3 = out_path.lower().endswith(".mp3")
    if mp3 and not shutil.which("ffmpeg"):
        raise SystemExit("ffmpeg is needed for .mp3 output (install ffmpeg or write a .wav)")
    wav_path = out_path + ".tmp.wav" if mp3 else out_path
    try:
        info = render_midi(midi_path, wav_path)
    except RuntimeError as e:
        raise SystemExit(f"render: {e}")
    print(f"render: {wav_path if not mp3 else out_path}, {info['seconds']:.1f} s (sound bank: {info['bank']})")
    if mp3:
        try:
            wav_to_mp3(wav_path, out_path)
        finally:
            os.remove(wav_path)


def render(args):
    """MIDI file -> wav / mp3 in exact MIDI time."""
    render_file(args.input_mid, args.output)


def compound_arg(value):
    """CLI value off / on / auto -> make_score's compound option."""
    return {"off": False, "on": True, "auto": "auto"}[value]


def compound_suffix(compound, threshold, doc):
    """Method-string suffix of the compound option (same text as make_score writes)."""
    fired = doc["time_signature"][1] == 8
    return _compound_suffix(compound, threshold, fired, "compound")


def combine_beats(beat_info, downbeat_info):
    """Beats of `beat_info`, downbeats of `downbeat_info` (make_score's anchor / infer_meter does the alignment)."""
    return {"beats": beat_info["beats"], "downbeats": downbeat_info["downbeats"],
            "name": f"{beat_info['name']}+downbeats:{downbeat_info['name']}"}


def run_beat_backend(name, wav, out_json, checkpoint=None):
    """Run beat_backends/<name>/run.py in its own venv as a separate process; return its beat info."""
    backend_dir = REPO_ROOT / "beat_backends" / name
    py = backend_dir / ".venv" / "bin" / "python"
    cmd = [str(py), str(backend_dir / "run.py"), str(Path(wav).resolve()), str(Path(out_json).resolve())]
    if checkpoint:
        cmd.append(checkpoint)
    print(f"Running beat backend {name}...")
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print(res.stdout)
        print(res.stderr, file=sys.stderr)
        raise SystemExit(f"beat backend {name} failed with exit code {res.returncode}")
    info = load_beat_json(out_json)
    info["name"] = name
    print(f"Beat backend produced {len(info['beats'])} beats, {len(info['downbeats'])} downbeats")
    return info


def transcribe(args):
    """Transcribe audio to sheet music."""
    input_wav = args.input_wav
    backend = args.backend
    bpm = args.bpm
    output_dir = args.output
    hand_split = args.hand_split
    if args.compound not in (None, "off") and args.beats == "fixed":
        raise SystemExit("--compound needs --beats midi or a beat backend (the fixed-BPM baseline is always 4/4)")
    if args.pulse_group == 3 and args.beats == "fixed":
        raise SystemExit("--pulse-group 3 needs --beats midi or a beat backend")
    if args.cents == "off" and (args.microtones != "off" or args.midi_cents != "off"):
        raise SystemExit("--microtones and --midi-cents need --cents measure")
    args.compound = args.compound or ("off" if args.beats == "fixed" else {False: "off", True: "on", "auto": "auto"}[DEFAULT_COMPOUND])

    print(f"Transcribing {input_wav} with backend {backend}...")
    
    # Create output directory
    os.makedirs(output_dir, exist_ok=True)
    
    # Generate temporary JSON output path
    tmp_json = os.path.join(output_dir, "tmp_notes.json")
    
    # Run backend
    print(f"Running backend {backend}...")
    wall_time, peak_rss = run_backend(backend, input_wav, tmp_json)
    print(f"Backend completed in {wall_time:.2f}s, peak RSS: {peak_rss/1024:.1f} MB")
    
    data = load_json(tmp_json)
    notes = sorted(data["notes"], key=lambda n: (n["onset"], n["pitch"]))
    source = f"{backend} backend on {input_wav}"
    cents = None
    if args.cents == "measure":
        from mt.score.cents import load_mono, measure_cents, tuning_markdown, tuning_summary

        print("Measuring cents...")
        samples, sr = load_mono(input_wav)
        cents = measure_cents(samples, sr, notes, pedal=data.get("pedal"))
        summary = tuning_summary(notes, cents)
        with open(os.path.join(output_dir, "tuning.json"), "w", encoding="utf-8") as f:
            json.dump(summary, f, indent=1, ensure_ascii=False)
            f.write("\n")
        with open(os.path.join(output_dir, "tuning.md"), "w", encoding="utf-8") as f:
            f.write(tuning_markdown(summary))
        share = 100.0 * summary["measured"] / summary["notes"] if summary["notes"] else 0.0
        print(f"tuning: offset {summary['offset_cents']:+.2f} cents, A4 = {summary['a4_hz']:.3f} Hz, "
              f"measured {summary['measured']} of {summary['notes']} notes ({share:.1f} %)")
    if args.beats == "fixed":
        # Fixed-BPM baseline -> score JSON -> MusicXML / MIDI
        print(f"Scoring notes with BPM {bpm}...")
        doc = fixed_bpm_score(notes, bpm=bpm, hand_split_pitch=hand_split)
        doc["source"]["notes"] = source
        if cents is not None:
            from mt.score.cents import attach_cents

            attach_cents(doc, notes, cents)
    else:
        beat_info = None
        if args.beats != "midi":
            beats_json = os.path.join(output_dir, "beats.json")
            beat_info = run_beat_backend(args.beats, input_wav, beats_json, args.beat_checkpoint)
            if args.downbeats_from:
                other = run_beat_backend(args.downbeats_from, input_wav, os.path.join(output_dir, "beats_downbeats.json"),
                                         args.beat_checkpoint)
                beat_info = combine_beats(beat_info, other)
        print(f"Scoring notes with beats={args.beats}, hands={args.hands}...")
        beat_fix = None if args.beat_fix == "none" else args.beat_fix
        doc = make_score(notes, beat_info, hands=args.hands, source=source, meter=args.meter, beat_fix=beat_fix,
                         triplets=args.triplets, voices=args.voices, max_gap=args.max_gap, compound=compound_arg(args.compound), compound_threshold=args.compound_threshold,
                         pulse_group=args.pulse_group, compound_bar=args.compound_bar,
                         pedal=None if args.no_pedal else data.get("pedal"), offsets=args.offsets, cents=cents)
        if beat_info is not None:
            doc["source"]["method"] = (f"beats={args.beats}" + (f"+downbeats:{args.downbeats_from}" if args.downbeats_from else "") + f";hands={args.hands};meter={args.meter}"
                                       + (f";beat_fix={beat_fix}" if beat_fix else "")
                                       + method_suffix(args.triplets, args.voices, args.max_gap, args.offsets)
                                       + (f";pulse_group=3x{args.compound_bar}" if args.pulse_group == 3 else compound_suffix(compound_arg(args.compound), args.compound_threshold, doc)))
    velocities = {i: n["velocity"] for i, n in enumerate(notes)}
    if args.dynamics == "measure":
        _, measured_vel = measure_dynamics(input_wav, notes, output_dir)
        velocities = dict(enumerate(measured_vel))

    notes_json = os.path.join(output_dir, "notes.json")
    score_json = os.path.join(output_dir, "score.json")
    midi_path = os.path.join(output_dir, "out.mid")
    xml_path = os.path.join(output_dir, "out.musicxml")
    os.replace(tmp_json, notes_json)
    save_score(doc, score_json)
    midi_report = {}
    write_midi(doc, midi_path, velocities=velocities, tempo=args.midi_tempo, midi_cents=args.midi_cents, midi_report=midi_report)
    pedal_report = {}
    microtone_report = {}
    write_musicxml(doc, xml_path, pedal_marks=args.pedal_marks, pedal_report=pedal_report, microtones=args.microtones, microtone_report=microtone_report)
    if args.microtones == "quarter":
        print(f"microtones: {microtone_report.get('quarter', 0)} notes written a quarter tone away from their key")
    if args.midi_cents == "bend":
        print(f"midi pitch bend: {midi_report.get('bent', 0)} notes bent on {midi_report.get('channels', 0)} extra channels "
              f"({midi_report.get('overflow', 0)} without bend: no channel free, of {midi_report.get('candidates', 0)} candidates)")
    if args.pedal_marks:
        print(f"pedal marks: {pedal_report.get('marks', 0)} written from {pedal_report.get('spans', 0)} spans "
              f"({pedal_report.get('absorbed', 0)} absorbed, {pedal_report.get('dropped', 0)} dropped, {pedal_report.get('touching', 0)} touching)")

    output_files = {"notes_json": notes_json, "score_json": score_json,
                    "midi": midi_path, "musicxml": xml_path}
    print(f"\nOutput files:")
    for name, path in output_files.items():
        print(f"  {name}: {path}")

    problems = check_musicxml(xml_path, doc, microtones=args.microtones)
    if problems:
        print("check: FAILED")
        for p in problems:
            print(f"  {p}")
        sys.exit(1)
    print("check: OK")
    loads = check_musescore_loads(xml_path)
    print("musescore: not installed" if loads is None else ("musescore: OK" if loads else "musescore: FAILED"))
    if loads is False:
        sys.exit(1)

    print("\nDone!")


if __name__ == "__main__":
    main()
