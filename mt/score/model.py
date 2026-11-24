"""Score JSON model: validation, I/O and tick helpers.

The score JSON is the single intermediate representation of Phase 1b; see
.rdsh/tasks/stage4_common.md for the definition. Positions are integer ticks,
12 per beat, counted from beats[0].
"""

import json
import math
from typing import Any, Dict, List

TICKS_PER_BEAT = 12
GRID_MODS = frozenset({0, 3, 4, 6, 8, 9})
COMPOUND_GRID_MODS = frozenset({0, 2, 4, 6, 8, 10})  # compound meters: eighths and sixteenths of a dotted-quarter beat
SIMPLE_NUMERATORS = (2, 3, 4)
COMPOUND_NUMERATORS = (6, 9, 12)
CENTS_RANGE = 70.0  # optional per-note "cents" (stage 10a): -70..70
_REQUIRED_KEYS = ("source", "time_signature", "key_fifths", "beats", "first_downbeat", "notes")
_NOTE_KEYS = ("src", "pitch", "onset_tick", "dur_tick", "staff")


def _is_int(x: Any) -> bool:
    return isinstance(x, int) and not isinstance(x, bool)


def _is_num(x: Any) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


def validate_score(doc: Dict[str, Any]) -> None:
    """Raise ValueError listing every violation of the score JSON definition."""
    if not isinstance(doc, dict):
        raise ValueError("score must be a dict")
    missing = [k for k in _REQUIRED_KEYS if k not in doc]
    if missing:
        raise ValueError(f"missing required keys: {missing}")

    errors: List[str] = []

    source = doc["source"]
    if not isinstance(source, dict):
        errors.append("source must be a dict")
    else:
        for k in ("notes", "method"):
            if k not in source:
                errors.append(f"source must have key '{k}'")

    # time signature
    ts = doc["time_signature"]
    numerator = None  # beats per bar
    compound = False
    if not (isinstance(ts, (list, tuple)) and len(ts) == 2 and all(_is_int(v) for v in ts)):
        errors.append("time_signature must be [numerator, denominator] of two integers")
    elif ts[1] == 4 and ts[0] in SIMPLE_NUMERATORS:
        numerator = ts[0]
    elif ts[1] == 8 and ts[0] in COMPOUND_NUMERATORS:
        numerator = ts[0] // 3
        compound = True
    else:
        errors.append(f"unsupported time_signature {list(ts)}: only 2/4, 3/4, 4/4, 6/8, 9/8 and 12/8 are supported")
    grid = COMPOUND_GRID_MODS if compound else GRID_MODS

    # key
    kf = doc["key_fifths"]
    if not _is_int(kf):
        errors.append("key_fifths must be an integer")
    elif not -7 <= kf <= 7:
        errors.append(f"key_fifths must be in -7..7, got {kf}")

    # beats
    beats = doc["beats"]
    beats_ok = False
    if not isinstance(beats, list) or not beats:
        errors.append("beats must be a non-empty list")
    elif not all(_is_num(b) for b in beats):
        errors.append("beats must contain only finite numbers")
    else:
        beats_ok = True
        for i in range(1, len(beats)):
            if not beats[i] > beats[i - 1]:
                errors.append(
                    f"beats must be strictly increasing: beats[{i - 1}]={beats[i - 1]} "
                    f"and beats[{i}]={beats[i]}"
                )
                break

    # first downbeat
    fd = doc["first_downbeat"]
    if not _is_int(fd):
        errors.append("first_downbeat must be an integer")
    elif numerator is not None and not 0 <= fd < numerator:
        errors.append(f"first_downbeat must satisfy 0 <= first_downbeat < {numerator}, got {fd}")

    # notes
    notes = doc["notes"]
    if not isinstance(notes, list):
        errors.append("notes must be a list")
        notes = []
    well_formed = []  # indices of notes whose fields all have the right types
    for i, n in enumerate(notes):
        if not isinstance(n, dict):
            errors.append(f"notes[{i}] must be a dict")
            continue
        miss = [k for k in _NOTE_KEYS if k not in n]
        if miss:
            errors.append(f"notes[{i}] is missing keys {miss}")
            continue
        bad = [k for k in _NOTE_KEYS if not _is_int(n[k])]
        if bad:
            errors.append(f"notes[{i}]: {bad} must be integers")
            continue
        well_formed.append(i)
        if n["src"] < 0:
            errors.append(f"notes[{i}].src must be >= 0, got {n['src']}")
        if not 0 <= n["pitch"] <= 127:
            errors.append(f"notes[{i}].pitch must be in 0..127, got {n['pitch']}")
        if n["staff"] not in (1, 2):
            errors.append(f"notes[{i}].staff must be 1 or 2, got {n['staff']}")
        if "voice" in n and (not _is_int(n["voice"]) or n["voice"] not in (1, 2)):
            errors.append(f"notes[{i}].voice must be 1 or 2, got {n['voice']!r}")
        if "cents" in n and (not _is_num(n["cents"]) or not -CENTS_RANGE <= n["cents"] <= CENTS_RANGE):
            errors.append(f"notes[{i}].cents must be a finite number in -{CENTS_RANGE:g}..{CENTS_RANGE:g}, got {n['cents']!r}")
        if n["dur_tick"] < 1:
            errors.append(f"notes[{i}].dur_tick must be >= 1, got {n['dur_tick']}")
        if n["onset_tick"] < 0:
            errors.append(f"notes[{i}].onset_tick must be >= 0, got {n['onset_tick']}")
        if n["onset_tick"] % 12 not in grid:
            errors.append(
                f"notes[{i}].onset_tick={n['onset_tick']} is off the grid "
                f"(tick % 12 must be one of {sorted(grid)})"
            )
        end = n["onset_tick"] + n["dur_tick"]
        if end % 12 not in grid:
            errors.append(
                f"notes[{i}] end tick {end} (onset_tick + dur_tick) is off the grid "
                f"(tick % 12 must be one of {sorted(grid)})"
            )
        if beats_ok and n["onset_tick"] > (len(beats) - 1) * TICKS_PER_BEAT:
            errors.append(
                f"notes[{i}].onset_tick={n['onset_tick']} is after the last beat "
                f"(beats cover ticks 0..{(len(beats) - 1) * TICKS_PER_BEAT})"
            )

    # pedal (optional, stage 9a): [[on_tick, off_tick], ...]
    if "pedal" in doc:
        ped = doc["pedal"]
        if not isinstance(ped, list):
            errors.append("pedal must be a list of [on_tick, off_tick]")
        else:
            prev_off = None
            for i, sp in enumerate(ped):
                if not (isinstance(sp, (list, tuple)) and len(sp) == 2 and all(_is_int(v) for v in sp)):
                    errors.append(f"pedal[{i}] must be [on_tick, off_tick] of two integers")
                    break
                if not 0 <= sp[0] < sp[1]:
                    errors.append(f"pedal[{i}] must satisfy 0 <= on < off, got {list(sp)}")
                    break
                if prev_off is not None and sp[0] < prev_off:
                    errors.append(f"pedal must be sorted and not overlapping: pedal[{i}] starts at {sp[0]} before {prev_off}")
                    break
                prev_off = sp[1]

    # tuning (optional, stage 10a): the summary of the measured cents
    if "tuning" in doc:
        tun = doc["tuning"]
        if not isinstance(tun, dict):
            errors.append("tuning must be a dict")
        else:
            for k in ("offset_cents", "a4_hz", "spread_50", "spread_90"):
                if k in tun and not _is_num(tun[k]):
                    errors.append(f"tuning.{k} must be a finite number, got {tun[k]!r}")
            for k in ("measured", "notes"):
                if k in tun and (not _is_int(tun[k]) or tun[k] < 0):
                    errors.append(f"tuning.{k} must be a non-negative integer, got {tun[k]!r}")
            if "offset_cents" not in tun:
                errors.append("tuning must have key 'offset_cents'")

    for a, b in zip(well_formed, well_formed[1:]):
        if b == a + 1 and (notes[b]["onset_tick"], notes[b]["pitch"]) < (
            notes[a]["onset_tick"],
            notes[a]["pitch"],
        ):
            errors.append(f"notes must be sorted by (onset_tick, pitch): notes[{a}] comes after notes[{b}]")
            break

    seen = {}
    for i in well_formed:
        s = notes[i]["src"]
        if s in seen:
            errors.append(f"duplicate src {s} in notes[{seen[s]}] and notes[{i}]")
            break
        seen[s] = i

    if not errors and not compound:
        errors.extend(_mixed_beat_errors(doc))

    if errors:
        raise ValueError("; ".join(errors))


def _mixed_beat_errors(doc: Dict[str, Any]) -> List[str]:
    """A beat of one staff may not have event boundaries on tick 4/8 (triplet) and
    on tick 3/6/9 (16th grid) at the same time: it cannot be notated."""
    from mt.score.voices import to_events

    errors: List[str] = []
    per_staff: Dict[int, List[Dict[str, Any]]] = {}
    for (staff, _voice), events in to_events(doc).items():
        per_staff.setdefault(staff, []).extend(events)
    for staff, events in sorted(per_staff.items()):
        inside: Dict[int, set] = {}
        for ev in events:
            for t in (ev["onset_tick"], ev["onset_tick"] + ev["dur_tick"]):
                if t % TICKS_PER_BEAT:
                    inside.setdefault(t // TICKS_PER_BEAT, set()).add(t % TICKS_PER_BEAT)
        for beat in sorted(inside):
            rel = inside[beat]
            if rel & {4, 8} and rel & {3, 6, 9}:
                errors.append(
                    f"staff {staff} beat {beat} (ticks {beat * TICKS_PER_BEAT}..{(beat + 1) * TICKS_PER_BEAT}) "
                    f"mixes triplet boundaries and 16th boundaries (positions in beat: {sorted(rel)})"
                )
    return errors


def load_score(path) -> Dict[str, Any]:
    """Load and validate a score JSON file."""
    with open(path, "r", encoding="utf-8") as f:
        doc = json.load(f)
    validate_score(doc)
    return doc


def save_score(doc: Dict[str, Any], path) -> None:
    """Validate and save a score JSON file."""
    validate_score(doc)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(doc, f, indent=1, ensure_ascii=False)
        f.write("\n")


def is_compound(doc: Dict[str, Any]) -> bool:
    """True for a compound meter (6/8, 9/8, 12/8: one beat = one dotted quarter)."""
    return doc["time_signature"][1] == 8


def beats_per_bar(doc: Dict[str, Any]) -> int:
    """Beats in one bar: the numerator for x/4, numerator / 3 for a compound x/8."""
    num = doc["time_signature"][0]
    return num // 3 if is_compound(doc) else num


def ticks_per_bar(doc: Dict[str, Any]) -> int:
    """Ticks in one bar (beats per bar * 12)."""
    return beats_per_bar(doc) * TICKS_PER_BEAT


def bar_start_tick(doc: Dict[str, Any]) -> int:
    """Tick of the first downbeat (first barline)."""
    return doc["first_downbeat"] * TICKS_PER_BEAT


def tick_to_time(doc: Dict[str, Any], tick: int) -> float:
    """Seconds for a tick: linear inside a beat, extrapolated with the first /
    last inter-beat interval outside the beat range."""
    beats = doc["beats"]
    n = len(beats)
    b = tick // TICKS_PER_BEAT
    if 0 <= b < n - 1:
        frac = (tick - b * TICKS_PER_BEAT) / TICKS_PER_BEAT
        return beats[b] + frac * (beats[b + 1] - beats[b])
    if tick == 0:
        return float(beats[0])
    if n < 2:
        raise ValueError("cannot extrapolate tick_to_time with a single beat")
    if b < 0:
        return beats[0] + (tick / TICKS_PER_BEAT) * (beats[1] - beats[0])
    return beats[-1] + ((tick - (n - 1) * TICKS_PER_BEAT) / TICKS_PER_BEAT) * (beats[-1] - beats[-2])
