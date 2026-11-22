#!/usr/bin/env python3
"""Command-line interface for music transcription.

Usage:
    uv run python -m mt.cli transcribe <in.wav> --backend naive --bpm 120 -o <outdir>
"""

import os
import sys
import argparse
from pathlib import Path

# Import from mt package
from mt.backends import run_backend
from mt.schema import load_json
from mt.score.fixed import fixed_bpm_score
from mt.score.model import save_score
from mt.score.write import write_midi, write_musicxml
from mt.score.check import check_musicxml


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
    
    args = parser.parse_args()
    
    if args.command == "transcribe":
        transcribe(args)
    else:
        parser.print_help()
        sys.exit(1)


def transcribe(args):
    """Transcribe audio to sheet music."""
    input_wav = args.input_wav
    backend = args.backend
    bpm = args.bpm
    output_dir = args.output
    hand_split = args.hand_split
    
    print(f"Transcribing {input_wav} with backend {backend}...")
    
    # Create output directory
    os.makedirs(output_dir, exist_ok=True)
    
    # Generate temporary JSON output path
    tmp_json = os.path.join(output_dir, "tmp_notes.json")
    
    # Run backend
    print(f"Running backend {backend}...")
    wall_time, peak_rss = run_backend(backend, input_wav, tmp_json)
    print(f"Backend completed in {wall_time:.2f}s, peak RSS: {peak_rss/1024:.1f} MB")
    
    # Score the notes: fixed-BPM baseline -> score JSON -> MusicXML / MIDI
    print(f"Scoring notes with BPM {bpm}...")
    data = load_json(tmp_json)
    notes = sorted(data["notes"], key=lambda n: (n["onset"], n["pitch"]))
    doc = fixed_bpm_score(notes, bpm=bpm, hand_split_pitch=hand_split)
    doc["source"]["notes"] = f"{backend} backend on {input_wav}"
    velocities = {i: n["velocity"] for i, n in enumerate(notes)}

    notes_json = os.path.join(output_dir, "notes.json")
    score_json = os.path.join(output_dir, "score.json")
    midi_path = os.path.join(output_dir, "out.mid")
    xml_path = os.path.join(output_dir, "out.musicxml")
    os.replace(tmp_json, notes_json)
    save_score(doc, score_json)
    write_midi(doc, midi_path, velocities=velocities)
    write_musicxml(doc, xml_path)

    output_files = {"notes_json": notes_json, "score_json": score_json,
                    "midi": midi_path, "musicxml": xml_path}
    print(f"\nOutput files:")
    for name, path in output_files.items():
        print(f"  {name}: {path}")

    problems = check_musicxml(xml_path, doc)
    if problems:
        print("check: FAILED")
        for p in problems:
            print(f"  {p}")
        sys.exit(1)
    print("check: OK")

    print("\nDone!")


if __name__ == "__main__":
    main()
