"""Song validator: mechanical checks + autofix before compiling.

LLM-written melodies break in predictable ways:
  - bar note lengths don't sum to the time signature
  - melody wanders out of the singable range
  - strong-beat notes clash with the bar's chord
  - a lyric carries more than one mora on a single note

This module flags each of those (error / warn / fixed) and can repair
the fixable ones in place (validate_song(..., fix=True)).

Rules:
  BAR_LEN      sum(len) must equal beats_per_bar.
               fix: shortfall -> append a rest; overflow -> trim/drop the tail.
  RANGE        melody pitches must be inside vocal_range.
               fix: transpose by octaves until inside; error if unreachable.
  STRONG_BEAT  notes starting on beats 0 and bpb/2 should be chord tones.
               warn when outside the chord but inside the scale,
               error when outside the scale.
               fix: move to the nearest chord tone (same octave first).
  MORA         one note carries exactly one mora of lyric.
               fix: split the note into equal-length notes, one mora each.
  BARS_COUNT   len(bars) must equal sum(sections[].bars) when sections exist.
  SCALE        non-scale tones produce a warn (chromaticism is legal-ish).
"""

from typing import Any, Dict, List, Optional, Tuple

from compose.dsl import DSLError, midi_to_name, parse_chord, parse_key, scale_pcs, vocal_range

SMALL_KANA = set("ゃゅょぁぃぅぇぉゎャュヨァィゥェォヮ")


def split_mora(s: str) -> List[str]:
    """Split a string into morae; small kana attach to the previous mora."""
    morae: List[str] = []
    for ch in s:
        if morae and ch in SMALL_KANA:
            morae[-1] += ch
        else:
            morae.append(ch)
    return morae


def _issue(rule: str, level: str, bar: int, note_idx: Optional[int], msg: str,
           before: Any = None, after: Any = None) -> Dict[str, Any]:
    return {
        "rule": rule, "level": level, "bar": bar, "note": note_idx,
        "msg": msg, "before": before, "after": after,
    }


def _strong_positions(beats_per_bar: int) -> List[int]:
    if beats_per_bar == 4:
        return [0, 2]
    if beats_per_bar % 2 == 0:
        return [0, beats_per_bar // 2]
    return [0]


def validate_song(doc: Dict[str, Any], fix: bool = False) -> List[Dict[str, Any]]:
    """Run all rules over a normalized DSL doc. Returns the issue list."""
    issues: List[Dict[str, Any]] = []
    bpb = doc["_beats_per_bar"]
    lo, hi = vocal_range(doc)
    scale = set(scale_pcs(doc["key"]))
    strong = _strong_positions(bpb)
    bars = doc["bars"]

    if "sections" in doc:
        declared = sum(int(s.get("bars", 0)) for s in doc["sections"])
        if declared != len(bars):
            issues.append(_issue(
                "BARS_COUNT", "error", -1, None,
                f"sections declare {declared} bars but {len(bars)} exist"))

    for i, bar in enumerate(bars):
        notes = bar["notes"]
        root_pc, chord_pcs = parse_chord(bar["chord"])

        # --- MORA (fix first so length math uses final notes) ---
        j = 0
        while j < len(notes):
            note = notes[j]
            lyric = note.get("lyric")
            if isinstance(lyric, str) and lyric.strip():
                morae = split_mora(lyric.strip())
                if len(morae) > 1:
                    if fix:
                        each = note["_beats"] / len(morae)
                        new_notes = []
                        for m in morae:
                            nn = dict(note)
                            nn["lyric"] = m
                            nn["len"] = each
                            nn["_beats"] = each
                            new_notes.append(nn)
                        notes[j:j + 1] = new_notes
                        issues.append(_issue(
                            "MORA", "fixed", i, j,
                            f"lyric {lyric!r} had {len(morae)} morae on one note",
                            before=lyric, after=morae))
                        j += len(new_notes)
                        continue
                    issues.append(_issue(
                        "MORA", "error", i, j,
                        f"lyric {lyric!r} is {len(morae)} morae; one note = one mora"))
            j += 1

        if not notes:
            issues.append(_issue("BAR_LEN", "error", i, None, "bar has no notes"))
            continue

        # --- BAR_LEN ---
        total = sum(n["_beats"] for n in notes)
        if abs(total - bpb) > 1e-6:
            if fix:
                if total < bpb:
                    notes.append({
                        "rest": True, "len": bpb - total, "_beats": bpb - total,
                        "_midi": None,
                    })
                    issues.append(_issue(
                        "BAR_LEN", "fixed", i, None,
                        f"bar length {total:.3g} < {bpb}; appended a rest",
                        before=total, after=bpb))
                else:
                    overflow = total - bpb
                    before = total
                    while overflow > 1e-6 and notes:
                        last = notes[-1]
                        if last["_beats"] <= overflow + 1e-6:
                            overflow -= last["_beats"]
                            notes.pop()
                        else:
                            last["_beats"] -= overflow
                            last["len"] = last["_beats"]
                            overflow = 0.0
                    issues.append(_issue(
                        "BAR_LEN", "fixed", i, None,
                        f"bar length {before:.3g} > {bpb}; trimmed the tail",
                        before=before, after=bpb))
            else:
                issues.append(_issue(
                    "BAR_LEN", "error", i, None,
                    f"bar length {total:.3g} beats != {bpb}"))

        # --- per-note checks ---
        pos = 0.0
        ctx = bar.get("_context")
        eff_scale = set(ctx["scale_pcs"]) if ctx else scale
        for j, note in enumerate(notes):
            midi = note["_midi"]
            if midi is not None:
                # RANGE
                if not (lo <= midi <= hi):
                    fixed_to = None
                    if fix:
                        for shift in (12, -12, 24, -24):
                            if lo <= midi + shift <= hi:
                                fixed_to = midi + shift
                                break
                    if fixed_to is not None:
                        issues.append(_issue(
                            "RANGE", "fixed", i, j,
                            f"{midi_to_name(midi)} outside vocal range "
                            f"[{midi_to_name(lo)}..{midi_to_name(hi)}]",
                            before=midi_to_name(midi), after=midi_to_name(fixed_to)))
                        note["_midi"] = fixed_to
                        note["pitch"] = midi_to_name(fixed_to)
                        midi = fixed_to
                    else:
                        issues.append(_issue(
                            "RANGE", "error", i, j,
                            f"{midi_to_name(midi)} outside vocal range "
                            f"[{midi_to_name(lo)}..{midi_to_name(hi)}]"))

                pc = midi % 12
                # SCALE
                if pc not in eff_scale:
                    issues.append(_issue(
                        "SCALE", "warn", i, j,
                        f"{midi_to_name(midi)} is outside the key scale"))

                # STRONG_BEAT
                beat_in_bar = round(pos, 6)
                on_strong = any(abs(beat_in_bar - s) < 1e-6 for s in strong)
                if on_strong:
                    if pc not in chord_pcs:
                        if pc not in scale:
                            issues.append(_issue(
                                "STRONG_BEAT", "error", i, j,
                                f"beat {beat_in_bar:g}: {midi_to_name(midi)} "
                                f"clashes with {bar['chord']} and is off-scale"))
                        elif fix:
                            candidates = sorted(
                                chord_pcs,
                                key=lambda c: min(abs(pc - c), 12 - abs(pc - c)))
                            target_pc = candidates[0]
                            base = midi - pc
                            cand = [base + target_pc, base + target_pc - 12,
                                    base + target_pc + 12]
                            cand = [c for c in cand if lo <= c <= hi]
                            if cand:
                                new_midi = min(cand, key=lambda c: abs(c - midi))
                                issues.append(_issue(
                                    "STRONG_BEAT", "fixed", i, j,
                                    f"beat {beat_in_bar:g}: {midi_to_name(midi)} "
                                    f"-> chord tone {midi_to_name(new_midi)} "
                                    f"of {bar['chord']}",
                                    before=midi_to_name(midi),
                                    after=midi_to_name(new_midi)))
                                note["_midi"] = new_midi
                                note["pitch"] = midi_to_name(new_midi)
                                midi = new_midi
                                pc = midi % 12
                            else:
                                issues.append(_issue(
                                    "STRONG_BEAT", "warn", i, j,
                                    f"beat {beat_in_bar:g}: {midi_to_name(midi)} "
                                    f"is a non-chord tone on {bar['chord']}"))
                        else:
                            issues.append(_issue(
                                "STRONG_BEAT", "warn", i, j,
                                f"beat {beat_in_bar:g}: {midi_to_name(midi)} "
                                f"is a non-chord tone on {bar['chord']}"))

                # SUSTAIN_CLASH: long notes (>= 1.0 beat) or phrase-tail notes should be chord tones
                is_tail = (j == len(notes) - 1) or (notes[j + 1]["_midi"] is None)
                if (note["_beats"] >= 1.0 or is_tail) and pc not in chord_pcs:
                    if fix:
                        candidates = sorted(
                            chord_pcs,
                            key=lambda c: min(abs(pc - c), 12 - abs(pc - c)))
                        target_pc = candidates[0]
                        base = midi - pc
                        cand = [c for c in (base + target_pc, base + target_pc - 12, base + target_pc + 12)
                                if lo <= c <= hi]
                        if cand:
                            new_midi = min(cand, key=lambda c: abs(c - midi))
                            issues.append(_issue(
                                "SUSTAIN_CLASH", "fixed", i, j,
                                f"beat {beat_in_bar:g}: sustained/tail {midi_to_name(midi)} "
                                f"-> chord tone {midi_to_name(new_midi)} of {bar['chord']}",
                                before=midi_to_name(midi),
                                after=midi_to_name(new_midi)))
                            note["_midi"] = new_midi
                            note["pitch"] = midi_to_name(new_midi)
                        else:
                            issues.append(_issue(
                                "SUSTAIN_CLASH", "warn", i, j,
                                f"beat {beat_in_bar:g}: sustained/tail {midi_to_name(midi)} "
                                f"is a non-chord tone on {bar['chord']}"))
                    else:
                        issues.append(_issue(
                            "SUSTAIN_CLASH", "warn", i, j,
                            f"beat {beat_in_bar:g}: sustained/tail {midi_to_name(midi)} "
                            f"is a non-chord tone on {bar['chord']}"))
            pos += note["_beats"]

    # --- Musicality checks (warnings only) ---
    # 1. MONOTONE: narrow pitch span across 4 consecutive bars or >=5 identical pitches in a row
    bars_pitches: List[List[int]] = [
        [n["_midi"] for n in b["notes"] if n["_midi"] is not None]
        for b in bars
    ]
    if len(bars) >= 4:
        last_flagged = -4
        for i in range(len(bars) - 3):
            active_bars = sum(1 for bp in bars_pitches[i:i + 4] if bp)
            win = [p for bp in bars_pitches[i:i + 4] for p in bp]
            if active_bars >= 2 and len(win) >= 5 and (max(win) - min(win)) <= 3 and (i - last_flagged) >= 4:
                issues.append(_issue(
                    "MONOTONE", "warn", i, None,
                    f"bars {i}..{i + 3} stay within {max(win) - min(win)} semitones"))
                last_flagged = i

    run_midi: Optional[int] = None
    run_len = 0
    run_loc: Tuple[int, int] = (0, 0)
    run_flagged = False
    for i, bar in enumerate(bars):
        for j, note in enumerate(bar["notes"]):
            midi = note["_midi"]
            if midi is None:
                continue
            if midi == run_midi:
                run_len += 1
                if run_len >= 5 and not run_flagged:
                    issues.append(_issue(
                        "MONOTONE", "warn", run_loc[0], run_loc[1],
                        f"{midi_to_name(midi)} repeats {run_len}+ times consecutively"))
                    run_flagged = True
            else:
                run_midi = midi
                run_len = 1
                run_loc = (i, j)
                run_flagged = False

    # 2. LEAP_RECOVERY: >=8 semitone leap without rest, followed by same-direction leap (>=3 st)
    phrase_notes: List[Tuple[int, int, int]] = []
    for i, bar in enumerate(bars):
        for j, note in enumerate(bar["notes"]):
            midi = note["_midi"]
            if midi is None:
                phrase_notes = []
                continue
            phrase_notes.append((i, j, midi))
            if len(phrase_notes) >= 3:
                _, _, m0 = phrase_notes[-3]
                b1, n1, m1 = phrase_notes[-2]
                _, _, m2 = phrase_notes[-1]
                iv1 = m1 - m0
                iv2 = m2 - m1
                if abs(iv1) >= 8 and ((iv1 > 0 and iv2 >= 3) or (iv1 < 0 and iv2 <= -3)):
                    issues.append(_issue(
                        "LEAP_RECOVERY", "warn", b1, n1,
                        f"unrecovered leap ({iv1:+d} st) followed by {iv2:+d} st"))

    # 3. PASSING_LEAP: non-chord tone entered AND exited by >= 3 semitones without stepwise resolution
    flat_phrase: List[Tuple[int, int, Optional[int], set[int]]] = []
    for i, bar in enumerate(bars):
        _, c_pcs = parse_chord(bar["chord"])
        c_set = set(c_pcs)
        for j, note in enumerate(bar["notes"]):
            flat_phrase.append((i, j, note["_midi"], c_set))
    for k in range(1, len(flat_phrase) - 1):
        bi, nj, midi, c_set = flat_phrase[k]
        prev_m = flat_phrase[k - 1][2]
        next_m = flat_phrase[k + 1][2]
        if midi is not None and prev_m is not None and next_m is not None:
            if (midi % 12) not in c_set:
                if abs(midi - prev_m) >= 3 and abs(next_m - midi) >= 3:
                    issues.append(_issue(
                        "PASSING_LEAP", "warn", bi, nj,
                        f"non-chord tone {midi_to_name(midi)} leaps both in and out "
                        f"({midi - prev_m:+d}, {next_m - midi:+d} st)"))

    # 4. CADENCE: last pitched note should resolve to key tonic
    tonic_pc, _ = parse_key(doc["key"])
    last_pitched: Optional[Tuple[int, int, int]] = None
    for i, bar in enumerate(bars):
        for j, note in enumerate(bar["notes"]):
            if note["_midi"] is not None:
                last_pitched = (i, j, note["_midi"])
    if last_pitched is not None:
        bi, nj, lm = last_pitched
        if (lm % 12) != tonic_pc:
            issues.append(_issue(
                "CADENCE", "warn", bi, nj,
                f"final vocal note {midi_to_name(lm)} does not resolve to tonic of {doc['key']}"))

    return issues


def score_musicality(doc: Dict[str, Any]) -> Dict[str, Any]:
    """Compute quantitative musicality metrics (0..100 score) for a normalized DSL doc."""
    bars = doc["bars"]
    bpb = int(doc.get("_beats_per_bar", 4))
    strong = _strong_positions(bpb)
    tonic_pc, _ = parse_key(doc["key"])

    all_pitches: List[int] = []
    intervals: List[int] = []
    phrase_runs: List[List[int]] = []
    cur_run: List[int] = []
    singing_bars: List[Dict[str, Any]] = []
    bar_sigs: List[Tuple[Tuple[float, bool], ...]] = []
    harmonic_total = 0
    harmonic_ok = 0
    metric_total = 0
    metric_ok = 0

    for bar in bars:
        _, c_pcs = parse_chord(bar["chord"])
        c_set = set(c_pcs)
        has_pitch = False
        sig = []
        pos = 0.0
        boundaries = {0.0}
        notes = bar["notes"]
        for j, n in enumerate(notes):
            m = n["_midi"]
            beats = float(n["_beats"])
            sig.append((round(beats, 3), m is not None))
            if m is None:
                if cur_run:
                    phrase_runs.append(cur_run)
                    cur_run = []
            else:
                has_pitch = True
                all_pitches.append(m)
                if cur_run:
                    intervals.append(m - cur_run[-1])
                cur_run.append(m)

                on_strong = any(abs(pos - s) < 1e-6 for s in strong)
                is_tail = (j == len(notes) - 1) or (notes[j + 1]["_midi"] is None)
                if on_strong or beats >= 1.0 or is_tail:
                    harmonic_total += 1
                    if (m % 12) in c_set:
                        harmonic_ok += 1
            pos += beats
            boundaries.add(round(pos, 6))

        if has_pitch:
            singing_bars.append(bar)
            bar_sigs.append(tuple(sig))
            metric_total += 1
            if bpb >= 2 and bpb % 2 == 0:
                if any(abs(b - (bpb / 2.0)) < 1e-6 for b in boundaries):
                    metric_ok += 1
            else:
                metric_ok += 1
    if cur_run:
        phrase_runs.append(cur_run)

    pitch_range = (max(all_pitches) - min(all_pitches)) if all_pitches else 0
    stepwise_ratio = (
        sum(1 for iv in intervals if abs(iv) <= 4) / len(intervals)
        if intervals else 1.0
    )

    # Motif repetition: fraction of singing bars sharing a rhythm cell with at least one other bar
    sig_counts: Dict[Tuple[Tuple[float, bool], ...], int] = {}
    for s in bar_sigs:
        sig_counts[s] = sig_counts.get(s, 0) + 1
    motif_rep_ratio = (
        sum(1 for s in bar_sigs if sig_counts[s] >= 2) / len(bar_sigs)
        if bar_sigs else 0.0
    )

    # Leap recovery: leaps >=5 st followed within 2 non-rest notes by opposite or stepwise move
    leap_total = 0
    leap_rec = 0
    for run in phrase_runs:
        for idx in range(len(run) - 2):
            iv1 = run[idx + 1] - run[idx]
            if abs(iv1) >= 5:
                leap_total += 1
                nxt_iv = run[idx + 2] - run[idx + 1]
                if nxt_iv == 0 and idx + 3 < len(run):
                    nxt_iv = run[idx + 3] - run[idx + 2]
                if nxt_iv == 0 or (iv1 > 0 and nxt_iv <= 0) or (iv1 < 0 and nxt_iv >= 0) or abs(nxt_iv) <= 2:
                    leap_rec += 1
    leap_recovery_ratio = (leap_rec / leap_total) if leap_total > 0 else 1.0

    # Phrase breath: 4-bar chunks of singing bars containing a rest or sustained note (>= 1.5 beats)
    if singing_bars:
        chunk_size = min(4, len(singing_bars))
        chunks = [singing_bars[k:k + chunk_size] for k in range(0, len(singing_bars), chunk_size)]
        breath_ok = 0
        for ch in chunks:
            has_breath = any(
                (n["_midi"] is None or float(n["_beats"]) >= 1.5)
                for b in ch for n in b["notes"]
            )
            if has_breath:
                breath_ok += 1
        phrase_breath_ratio = breath_ok / len(chunks)
    else:
        phrase_breath_ratio = 0.0

    harmonic_fit_ratio = (harmonic_ok / harmonic_total) if harmonic_total > 0 else 1.0
    metric_alignment_ratio = (metric_ok / metric_total) if metric_total > 0 else 1.0
    cadence_resolved = bool(all_pitches and (all_pitches[-1] % 12) == tonic_pc)

    score = (
        min(1.0, pitch_range / 12.0) * 15.0
        + min(1.0, stepwise_ratio / 0.65) * 15.0
        + min(1.0, motif_rep_ratio / 0.5) * 20.0
        + leap_recovery_ratio * 10.0
        + phrase_breath_ratio * 10.0
        + harmonic_fit_ratio * 15.0
        + metric_alignment_ratio * 10.0
        + (5.0 if cadence_resolved else 0.0)
    )

    return {
        "pitch_range_semitones": int(pitch_range),
        "stepwise_ratio": round(stepwise_ratio, 3),
        "motif_repetition_ratio": round(motif_rep_ratio, 3),
        "leap_recovery_ratio": round(leap_recovery_ratio, 3),
        "phrase_breath_ratio": round(phrase_breath_ratio, 3),
        "harmonic_fit_ratio": round(harmonic_fit_ratio, 3),
        "metric_alignment_ratio": round(metric_alignment_ratio, 3),
        "cadence_resolved": cadence_resolved,
        "score": round(score, 1),
    }


def format_report(issues: List[Dict[str, Any]], doc: Optional[Dict[str, Any]] = None) -> str:
    """Render issues (and optional musicality score) as a plain-text report."""
    lines = []
    if not issues:
        lines.append("OK: no issues")
    else:
        counts = {"error": 0, "warn": 0, "fixed": 0}
        for it in issues:
            counts[it["level"]] += 1
            loc = f"bar {it['bar']}" + (f" note {it['note']}" if it["note"] is not None else "")
            lines.append(f"[{it['level']:5s}] {it['rule']:12s} {loc}: {it['msg']}")
        lines.append(
            f"-- {counts['error']} error(s), {counts['warn']} warning(s), "
            f"{counts['fixed']} fixed")
    if doc is not None:
        m = score_musicality(doc)
        lines.append(
            f"Musicality: {m['score']:.1f}/100 "
            f"(range={m['pitch_range_semitones']}st, "
            f"stepwise={m['stepwise_ratio']:.0%}, "
            f"motif={m['motif_repetition_ratio']:.0%}, "
            f"recovery={m['leap_recovery_ratio']:.0%}, "
            f"breath={m['phrase_breath_ratio']:.0%}, "
            f"harmonic={m['harmonic_fit_ratio']:.0%}, "
            f"metric={m['metric_alignment_ratio']:.0%}, "
            f"cadence={'OK' if m['cadence_resolved'] else 'UNRESOLVED'})"
        )
    return "\n".join(lines)


def has_errors(issues: List[Dict[str, Any]]) -> bool:
    return any(i["level"] == "error" for i in issues)
