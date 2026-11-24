"""Score pipeline: beats -> meter -> quantisation -> key -> hands -> tidy -> validate."""

from typing import Any, Dict, List, Optional

from mt.score.beats import cover, group_pulses, midi_beats, subdivide3
from mt.score.hands import split_fixed, split_tracking
from mt.score.key import estimate_key_fifths
from mt.score.meter import anchor_beats, infer_meter, ternary_share
from mt.score.model import validate_score
from mt.score.pedal import OFFSET_MODES, apply_offsets, clean_spans, spans_to_ticks
from mt.score.quantize import quantize
from mt.score.tidy import tidy
from mt.score.voices import VOICE_METHODS, assign_voices


# stage 6c: chosen on asap_dev (results/readability_choice.json); the stage 5 default was ("t0", "single", 3)
DEFAULT_TRIPLETS, DEFAULT_VOICES, DEFAULT_MAX_GAP = "both", "single", 12
DEFAULT_OFFSETS = "key"  # stage 9a: note ends ("key" | "pedal" | "pedal_outer"); needs pedal spans, without them all three are identical


def method_suffix(triplets: str = DEFAULT_TRIPLETS, voices: str = DEFAULT_VOICES, max_gap: int = DEFAULT_MAX_GAP, offsets: str = DEFAULT_OFFSETS) -> str:
    """Text appended to doc["source"]["method"] for each non-default stage 6b option."""
    return (f";triplets={triplets}" if triplets != DEFAULT_TRIPLETS else "") + (f";voices={voices}" if voices != DEFAULT_VOICES else "") \
        + (f";max_gap={max_gap}" if max_gap != DEFAULT_MAX_GAP else "") \
        + (f";offsets={offsets}" if offsets != DEFAULT_OFFSETS else "")


DEFAULT_COMPOUND, DEFAULT_COMPOUND_THRESHOLD = "auto", 0.6  # stage 7c: chosen on asap_dev + asap_dev2 (results/meter_choice.json); the earlier default (compound off) is `cmp_off`


def _compound_suffix(compound, threshold, fired, ternary) -> str:
    if compound == "auto":
        return f";compound=auto@{threshold:g}:{'fired' if fired else 'not_fired'}" + (";ternary=subdivide" if fired and ternary == "subdivide" else "")
    if compound is True:
        return ";compound" + (";ternary=subdivide" if ternary == "subdivide" else "")
    return ""


def make_score(
    notes: List[Dict[str, Any]],
    beat_info: Optional[Dict[str, Any]] = None,
    hands: str = "tracking",
    source: Optional[str] = None,
    meter: str = "global",  # stage 5d: chosen on asap_dev with the hybrid beat source (DBN beats + plain downbeats); stage 4g had anchored for plain beats
    key_profile: str = "temperley",  # adopted on asap5 gt (stage 4g; 5 pieces, no separate validation set)
    beat_fix: Optional[str] = None,  # None | "dedupe" | "unify" (stage 5b candidates; default unchanged)
    triplets: str = DEFAULT_TRIPLETS,  # stage 6c: "both" chosen on asap_dev; "t0" | "both" | "none"
    voices: str = DEFAULT_VOICES,  # "single" | "sustain3" | "sustain6"
    max_gap: int = DEFAULT_MAX_GAP,  # tidy: close gaps of up to this many ticks (stage 6c: 12)
    compound: Any = DEFAULT_COMPOUND,  # stage 7b: False | True | "auto" (stage 7c: compound when ternary_share >= compound_threshold); beats are the dotted-quarter beats, time signature [3 * beats per bar, 8]
    compound_threshold: float = DEFAULT_COMPOUND_THRESHOLD,  # stage 7c: threshold of `compound="auto"` on the ternary share S3
    ternary: str = "compound",  # stage 7c reference: "compound" | "subdivide" (what a positive compound decision does)
    pulse_group: int = 1,  # stage 8a: 3 = the tracked beats are the eighths of a compound meter (grouped in threes after beat_fix; compound forced on)
    compound_bar: int = 2,  # stage 8a: with pulse_group=3, grouped beats per bar (2 | 3 | 4 -> 6/8, 9/8, 12/8)
    pedal: Any = None,  # stage 9a: sustain-pedal spans in seconds ([{"onset", "offset"}, ...] or (on, off) pairs); stored as ticks in doc["pedal"]
    offsets: str = DEFAULT_OFFSETS,  # stage 9a: "key" (key-up time) | "pedal" (sounding length for every note) | "pedal_outer" (outer lines only); needs `pedal`
    cents: Optional[List[Optional[float]]] = None,  # stage 10a: measured cents of each input note (aligned with `notes` as given; None = not measured); stored as note["cents"] by `src` and doc["tuning"]
) -> Dict[str, Any]:
    """Build a validated score JSON from note events (onset/offset in seconds).

    `src` indexes `notes` sorted by (onset, pitch). `beat_info` = {"beats", "downbeats"[, "name"]}
    from a beat backend; None -> `midi_beats(notes)`."""
    if hands not in ("tracking", "fixed"):
        raise ValueError(f"unknown hands method {hands!r}")
    if meter not in ("global", "anchored"):
        raise ValueError(f"unknown meter mode {meter!r}")
    if not (compound is True or compound is False or compound == "auto"):
        raise ValueError(f"unknown compound mode {compound!r}")
    if ternary not in ("compound", "subdivide"):
        raise ValueError(f"unknown ternary mode {ternary!r}")
    if pulse_group not in (1, 3):
        raise ValueError(f"pulse_group must be 1 or 3, got {pulse_group!r}")
    if compound_bar not in (2, 3, 4):
        raise ValueError(f"compound_bar must be 2, 3 or 4, got {compound_bar!r}")
    if pulse_group == 3 and ternary == "subdivide":
        raise ValueError("pulse_group=3 cannot be combined with ternary='subdivide'")
    if beat_fix not in (None, "dedupe", "unify", "regrid"):
        raise ValueError(f"unknown beat_fix {beat_fix!r}")
    if triplets not in ("t0", "both", "none"):
        raise ValueError(f"unknown triplets rule {triplets!r}")
    if offsets not in OFFSET_MODES:
        raise ValueError(f"unknown offsets mode {offsets!r}")
    if voices not in VOICE_METHODS:
        raise ValueError(f"unknown voices method {voices!r}")
    if not isinstance(max_gap, int) or isinstance(max_gap, bool) or max_gap < 0:
        raise ValueError(f"max_gap must be a non-negative integer, got {max_gap!r}")
    if cents is not None and len(cents) != len(notes):
        raise ValueError(f"cents must have one value per note ({len(notes)}), got {len(cents)}")
    order = sorted(range(len(notes)), key=lambda i: (notes[i]["onset"], notes[i]["pitch"]))
    ordered = [notes[i] for i in order]
    if beat_info is None:
        beat_info = midi_beats(ordered)
        beat_name = "midi"
    else:
        beat_name = beat_info.get("name", "given")
    beats = list(beat_info["beats"])
    downbeats = list(beat_info.get("downbeats", []))
    if len(beats) < 2:  # nothing usable: a 120 BPM grid
        t0 = ordered[0]["onset"] if ordered else 0.0
        beats, downbeats, beat_name = [t0, t0 + 0.5], [], beat_name + "+fallback120"
    regrid_info = None
    if beat_fix is not None and len(beats) >= 3:
        from mt.score.beat_fix import dedupe, regrid, unify_level

        if beat_fix == "dedupe":
            beats, downbeats = dedupe(beats, downbeats)
        elif beat_fix == "regrid":
            beats, downbeats, regrid_info = regrid(beats, downbeats, ordered)
        else:
            beats, downbeats = unify_level(beats, downbeats, [n["onset"] for n in ordered])
        if len(beats) < 2:  # cannot happen for a sane tracker; keep the guard simple
            t0 = ordered[0]["onset"] if ordered else 0.0
            beats, downbeats, beat_name = [t0, t0 + 0.5], [], beat_name + "+fallback120"
    if ordered:
        t_min = min(n["onset"] for n in ordered)
        t_max = max(max(n["onset"], n["offset"]) for n in ordered)
    else:
        t_min = t_max = beats[0]
    s3 = ternary_share([n["onset"] for n in ordered], beats) if len(beats) >= 2 else 0.0
    fired = bool(compound is True or (compound == "auto" and s3 >= compound_threshold)) or pulse_group == 3
    subdivided = fired and ternary == "subdivide"
    if subdivided:
        beats, downbeats = subdivide3(beats, downbeats)
    pg_info = None
    if pulse_group == 3:
        beats, num, fd, pg_info = group_pulses(beats, downbeats, ordered, compound_bar)
    elif meter == "anchored":
        beats, num, fd = anchor_beats(beats, downbeats)
    else:
        num, fd = infer_meter(beats, downbeats)
    covered, n_pre = cover(beats, t_min, t_max)
    fd = (fd + n_pre) % num
    use_compound = fired and not subdivided
    staves = split_tracking(ordered) if hands == "tracking" else split_fixed(ordered)
    # stage 9a: note ends from the sounding length (onsets untouched; the beats above were covered with the key-up times)
    qnotes = apply_offsets(ordered, pedal, offsets, staves) if offsets != "key" and pedal is not None else ordered
    qn = quantize(qnotes, covered, triplets=triplets, compound=use_compound)
    key = estimate_key_fifths(ordered, key_profile)
    for q in qn:
        q["staff"] = staves[q["src"]]
    doc = {
        "source": {"notes": source or "input note list", "ternary_share": s3, "method": f"beats={beat_name};hands={hands};meter={meter}" + (f";beat_fix={beat_fix}" if beat_fix else "") + method_suffix(triplets, voices, max_gap, offsets) + (f";pulse_group=3x{compound_bar}" if pulse_group == 3 else _compound_suffix(compound, compound_threshold, fired, ternary))},
        "time_signature": [3 * num, 8] if use_compound else [num, 4],
        "key_fifths": key,
        "beats": covered,
        "first_downbeat": fd,
        "notes": qn,
    }
    if pedal is not None and clean_spans(pedal):
        ped = spans_to_ticks(pedal, covered)
        if ped:
            doc["pedal"] = ped
    if regrid_info is not None:
        doc["source"]["regrid"] = regrid_info
    if pg_info is not None:
        doc["source"]["pulse_group"] = pg_info
    if voices != "single":  # the default writes no "voice" key: the doc is exactly the pre-6b one
        doc = assign_voices(doc, voices)
    doc = tidy(doc, max_gap)
    if cents is not None:
        from mt.score.cents import attach_cents

        attach_cents(doc, ordered, [cents[i] for i in order])
    validate_score(doc)
    return doc
