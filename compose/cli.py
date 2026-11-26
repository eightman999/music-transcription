#!/usr/bin/env python3
"""Compose harness CLI.

Usage:
    python -m compose.cli new <slug>                 # today's memo
    python -m compose.cli styles [--memo memo.md]    # list / suggest presets
    python -m compose.cli prompt <song_dir>          # LLM instruction sheet
    python -m compose.cli draft <song_dir> [--style ballad] [--seed N]
    python -m compose.cli check <song_dir> [--fix]   # validator
    python -m compose.cli build <song_dir>           # DSL -> MIDI/XML/WAV
    python -m compose.cli voisona <song_dir> [--open] [--watch] [--video]
    python -m compose.cli mix <song_dir> [--vocal vocal.wav]
    python -m compose.cli lyrics-init <song_dir>
    python -m compose.cli lyrics-check <lyrics.md>
    python -m compose.cli video <song_dir> [--bg bg.png] [--audio mix.wav]
    python -m compose.cli pack <song_dir>
    python -m compose.cli post <song_dir> --url URL
    python -m compose.cli stats <song_dir> --views N [--retention P]
    python -m compose.cli feedback
"""

import argparse
import sys
from pathlib import Path

from compose.dsl import DSLError, load_song, save_song, song_path
from compose.memo import load_memo, new_song_dir
from compose.styles import format_styles, get_style, suggest_style


def _load_doc(song_dir: str):
    p = song_path(song_dir)
    if p is None:
        sys.exit(f"no song.yaml/song.json in {song_dir} (run draft or prompt first)")
    return load_song(str(p)), p


def main() -> None:
    ap = argparse.ArgumentParser(prog="compose", description="Compose harness")
    sub = ap.add_subparsers(dest="cmd")

    p = sub.add_parser("new", help="create songs/<date>-<slug>/ with memo")
    p.add_argument("slug")

    p = sub.add_parser("styles", help="list presets / suggest from a memo")
    p.add_argument("--memo", help="memo.md to match against")

    p = sub.add_parser("prompt", help="emit the LLM instruction sheet")
    p.add_argument("song_dir")
    p.add_argument("--style", help="style preset name (default: suggest or ballad)")

    p = sub.add_parser("draft", help="rule-based DSL scaffold")
    p.add_argument("song_dir")
    p.add_argument("--style")
    p.add_argument("--seed", type=int)

    p = sub.add_parser("check", help="validate the DSL")
    p.add_argument("song_dir")
    p.add_argument("--fix", action="store_true", help="autofix in place")

    p = sub.add_parser("build", help="compile DSL to MIDI/MusicXML/WAV")
    p.add_argument("song_dir")
    p.add_argument("--no-audio", action="store_true")
    p.add_argument("--renderer", choices=["synth", "mscore"], default="synth",
                   help="backing audio renderer (default: synth)")

    p = sub.add_parser("mix", help="mix VoiSona vocal WAV with backing WAV")
    p.add_argument("song_dir")
    p.add_argument("--vocal", help="path to exported vocal WAV (default: <song_dir>/vocal.wav)")
    p.add_argument("--backing", help="path to backing WAV (default: <song_dir>/backing.wav)")
    p.add_argument("--offset", type=float, default=0.0, help="vocal offset in seconds")
    p.add_argument("--vocal-db", type=float, default=0.0, help="vocal gain in dB")
    p.add_argument("--backing-db", type=float, default=-4.5, help="backing gain in dB")
    p.add_argument("--reverb", type=float, default=0.14, help="vocal reverb mix (0..1)")
    p.add_argument("--no-loudnorm", action="store_true", help="skip ffmpeg loudnorm")
    p.add_argument("-o", "--output", help="output WAV path (default: <song_dir>/mix.wav)")

    p = sub.add_parser("voisona", help="prepare vocal.musicxml/backing.wav and guide VoiSona workflow")
    p.add_argument("song_dir")
    p.add_argument("--renderer", choices=["synth", "mscore"], default="synth")
    p.add_argument("--open", action="store_true", help="open VoiSona.app and reveal vocal.musicxml")
    p.add_argument("--watch", action="store_true", help="wait for vocal.wav and auto-mix")
    p.add_argument("--video", action="store_true", help="also build video.mp4 after auto-mix")
    p.add_argument("--bg", help="background image/video when used with --video")

    p = sub.add_parser("neutrino", help="synthesize vocal WAV automatically via NEUTRINO CLI")
    p.add_argument("song_dir", help="song directory (or path to .musicxml / .tssln)")
    p.add_argument("--model", default="MERROW", help="NEUTRINO voice model (e.g. MERROW, NAKUMO, REINA, RUNO, SOMA)")
    p.add_argument("--transpose", type=int, default=0, help="transpose in semitones (e.g. -12 for male octave)")
    p.add_argument("--style-shift", type=int, default=0, help="NEUTRINO style shift (-k)")
    p.add_argument("--threads", type=int, default=8, help="CPU threads")
    p.add_argument("-o", "--output", help="output vocal WAV path (default: <song_dir>/vocal_neutrino_<model>.wav)")
    p.add_argument("--mix", action="store_true", help="auto-mix with backing WAV after synthesis")
    p.add_argument("--backing", help="backing WAV path when used with --mix")

    p = sub.add_parser("lyrics-init", help="write lyrics.md template")
    p.add_argument("song_dir")

    p = sub.add_parser("lyrics-check", help="line-length + rhyme report")
    p.add_argument("lyrics_md")
    p.add_argument("--range", nargs=2, type=int, default=[4, 16],
                   metavar=("MIN", "MAX"))

    p = sub.add_parser("video", help="assemble telop video")
    p.add_argument("song_dir")
    p.add_argument("--bg", help="background image or loop video")
    p.add_argument("--audio", help="audio WAV path (default: mix.wav if present else song.wav)")
    p.add_argument("-o", "--output")

    p = sub.add_parser("pack", help="posting pack drafts + thumbnail")
    p.add_argument("song_dir")

    p = sub.add_parser("post", help="record a post in the ledger")
    p.add_argument("song_dir")
    p.add_argument("--url", required=True)
    p.add_argument("--platform", default="youtube")

    p = sub.add_parser("stats", help="record views/retention")
    p.add_argument("song_dir")
    p.add_argument("--views", type=int, required=True)
    p.add_argument("--retention", type=float)
    p.add_argument("--likes", type=int)

    sub.add_parser("feedback", help="ledger -> hints for next prompt")

    args = ap.parse_args()
    if args.cmd is None:
        ap.print_help()
        sys.exit(1)

    if args.cmd == "new":
        d = new_song_dir(args.slug)
        print(f"created {d}/memo.md — fill in 気分/刺さった一言/場面/NGワード")

    elif args.cmd == "styles":
        if args.memo:
            memo = load_memo(args.memo)
            pick = suggest_style(memo)
            print(f"suggested: {pick or '(no match — pick manually)'}")
        print(format_styles())

    elif args.cmd == "prompt":
        from compose.prompt import build_prompt

        memo_path = Path(args.song_dir) / "memo.md"
        memo = load_memo(str(memo_path)) if memo_path.exists() else {}
        style_name = args.style or suggest_style(memo) or "ballad"
        print(build_prompt(get_style(style_name), memo))

    elif args.cmd == "draft":
        from compose.draft import draft_song, write_draft

        memo_path = Path(args.song_dir) / "memo.md"
        memo = load_memo(str(memo_path)) if memo_path.exists() else {}
        style_name = args.style or suggest_style(memo) or "ballad"
        doc = draft_song(get_style(style_name), slug=Path(args.song_dir).name,
                         seed=args.seed)
        path = write_draft(doc, args.song_dir)
        print(f"wrote {path} (style={style_name}) — run `check` then `build`")

    elif args.cmd == "check":
        from compose.validate import format_report, has_errors, validate_song

        doc, path = _load_doc(args.song_dir)
        issues = validate_song(doc, fix=args.fix)
        print(format_report(issues, doc=doc))
        if args.fix:
            save_song(doc, str(path))
            print(f"-- fixed doc saved to {path}")
        sys.exit(1 if has_errors(issues) else 0)

    elif args.cmd == "build":
        from compose.compile import compile_song
        from compose.validate import format_report, has_errors, validate_song

        doc, path = _load_doc(args.song_dir)
        issues = validate_song(doc, fix=True)
        report = format_report(issues)
        if issues:
            print(report)
        if has_errors(issues):
            save_song(doc, str(path))
            sys.exit("errors remain after autofix; DSL saved, fix by hand")
        if any(i["level"] == "fixed" for i in issues):
            save_song(doc, str(path))
            print(f"-- autofixed DSL saved to {path}")
        files = compile_song(
            doc,
            args.song_dir,
            render_audio=not args.no_audio,
            backing_renderer=args.renderer,
        )
        for k, v in files.items():
            if v:
                print(f"  {k}: {v}")

    elif args.cmd == "mix":
        from compose.mix import mix_vocal_and_backing

        info = mix_vocal_and_backing(
            args.song_dir,
            vocal_wav=args.vocal,
            backing_wav=args.backing,
            out_wav=args.output,
            vocal_offset=args.offset,
            vocal_gain_db=args.vocal_db,
            backing_gain_db=args.backing_db,
            reverb_mix=args.reverb,
            loudnorm=not args.no_loudnorm,
        )
        for k, v in info.items():
            print(f"  {k}: {v}")

    elif args.cmd == "voisona":
        import subprocess
        from compose.compile import compile_song
        from compose.mix import mix_vocal_and_backing, wait_for_vocal_wav
        from compose.validate import has_errors, validate_song

        d = Path(args.song_dir).resolve()
        tssln_file = d / "song.tssln"
        vocal_xml = d / "vocal.musicxml"
        backing_wav = d / "backing.wav"
        if not tssln_file.exists() or not vocal_xml.exists() or not backing_wav.exists():
            doc, path = _load_doc(str(d))
            issues = validate_song(doc, fix=True)
            if has_errors(issues):
                save_song(doc, str(path))
                sys.exit("errors remain after autofix; DSL saved, fix by hand")
            compile_song(doc, str(d), render_audio=True, backing_renderer=args.renderer)

        vocal_out = d / "vocal.wav"
        print("VoiSona ワークフロー:")
        print(f"  1. VoiSona プロジェクトを直接開く (知声+歌詞+伴奏配置済み): {tssln_file}")
        print(f"     (MusicXML単体が必要な場合: {vocal_xml})")
        print(f"  2. VoiSona からボーカル WAV を書き出す先: {vocal_out}")
        if args.open:
            subprocess.run(["open", "-a", "/Applications/VoiSona.app", str(tssln_file)], check=False)
        if args.watch:
            baseline = vocal_out.stat().st_mtime if vocal_out.exists() else None
            print(f"待機中: {vocal_out} の書き出しを検知したら自動ミックスします (Ctrl+C で終了)...")
            wait_for_vocal_wav(vocal_out, baseline_mtime=baseline)
            info = mix_vocal_and_backing(str(d), vocal_wav=str(vocal_out))
            print("ミックス完了:")
            for k, v in info.items():
                print(f"  {k}: {v}")
            if args.video:
                from compose.video import build_video

                vpath = build_video(str(d), bg=args.bg)
                print(f"動画完了: {vpath}")
        else:
            print(f"書き出し後に実行: .venv/bin/python -m compose.cli mix {args.song_dir}")

    elif args.cmd == "neutrino":
        from compose.mix import mix_vocal_and_backing
        from compose.neutrino import render_neutrino
        from compose.tssln import load_tssln, tssln_to_musicxml

        target = Path(args.song_dir).resolve()
        if target.is_file() and target.suffix.lower() == ".musicxml":
            xml_path = target
            song_dir = target.parent
        elif target.is_file() and target.suffix.lower() == ".tssln":
            song_dir = target.parent
            xml_path = song_dir / f"{target.stem}_neutrino.musicxml"
            tssln_to_musicxml(load_tssln(str(target)), str(xml_path))
        else:
            song_dir = target
            xml_path = song_dir / "vocal.musicxml"
            if not xml_path.exists():
                tssln_files = sorted(song_dir.glob("*.tssln"))
                if tssln_files:
                    xml_path = song_dir / f"{tssln_files[0].stem}_neutrino.musicxml"
                    tssln_to_musicxml(load_tssln(str(tssln_files[0])), str(xml_path))
                else:
                    from compose.compile import compile_song
                    from compose.validate import has_errors, validate_song

                    doc, path = _load_doc(str(song_dir))
                    issues = validate_song(doc, fix=True)
                    if has_errors(issues):
                        save_song(doc, str(path))
                        sys.exit("errors remain after autofix; DSL saved, fix by hand")
                    compile_song(doc, str(song_dir), render_audio=True)

        out_wav = Path(args.output).resolve() if args.output else (song_dir / f"vocal_neutrino_{args.model.lower()}.wav")
        res = render_neutrino(
            str(xml_path),
            str(out_wav),
            model=args.model,
            transpose=args.transpose,
            style_shift=args.style_shift,
            num_threads=args.threads,
        )
        print(f"NEUTRINO ({args.model}) 合成完了: {res['wav']}")
        if args.mix:
            info = mix_vocal_and_backing(str(song_dir), vocal_wav=res["wav"], backing_wav=args.backing)
            for k, v in info.items():
                print(f"  {k}: {v}")

    elif args.cmd == "lyrics-init":
        from compose.lyrics import init_lyrics

        print(f"wrote {init_lyrics(args.song_dir)}")

    elif args.cmd == "lyrics-check":
        from compose.lyrics import check_lyrics

        _, report = check_lyrics(args.lyrics_md, tuple(args.range))
        print(report)

    elif args.cmd == "video":
        from compose.video import build_video

        print(build_video(args.song_dir, bg=args.bg, out_path=args.output, audio=args.audio))

    elif args.cmd == "pack":
        from compose.pack import build_pack

        for k, v in build_pack(args.song_dir).items():
            print(f"  {k}: {v}")

    elif args.cmd == "post":
        from compose.ledger import record_post

        print(f"recorded: {record_post(args.song_dir, args.url, args.platform)}")

    elif args.cmd == "stats":
        from compose.ledger import record_stats

        print(f"recorded: {record_stats(args.song_dir, args.views, args.retention, args.likes)}")

    elif args.cmd == "feedback":
        from compose.ledger import feedback

        print(feedback())


if __name__ == "__main__":
    main()
