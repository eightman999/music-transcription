"""Score pipeline: beats -> meter -> quantisation -> key -> hands -> tidy -> validate."""

from typing import Any, Dict, List, Optional

from mt.score.beats import cover, midi_beats
from mt.score.hands import split_fixed, split_tracking
from mt.score.key import estimate_key_fifths
from mt.score.meter import anchor_beats, infer_meter
from mt.score.model import validate_score
from mt.score.quantize import quantize
from mt.score.tidy import tidy
from mt.score.voices import VOICE_METHODS, assign_voices


# stage 6c: chosen on asap_dev (results/readability_choice.json); the stage 5 default was ("t0", "single", 3)
DEFAULT_TRIPLETS, DEFAULT_VOICES, DEFAULT_MAX_GAP = "both", "single", 12


def method_suffix(triplets: str = DEFAULT_TRIPLETS, voices: str = DEFAULT_VOICES, max_gap: int = DEFAULT_MAX_GAP) -> str:
    """Text appended to doc["source"]["method"] for each non-default stage 6b option."""
    return (f";triplets={triplets}" if triplets != DEFAULT_TRIPLETS else "") + (f";voices={voices}" if voices != DEFAULT_VOICES else "") \
        + (f";max_gap={max_gap}" if max_gap != DEFAULT_MAX_GAP else "")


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
    compound: bool = False,  # stage 7b: explicit switch; beats are the dotted-quarter beats, time signature [3 * beats per bar, 8]
) -> Dict[str, Any]:
    """Build a validated score JSON from note events (onset/offset in seconds).

    `src` indexes `notes` sorted by (onset, pitch). `beat_info` = {"beats", "downbeats"[, "name"]}
    from a beat backend; None -> `midi_beats(notes)`."""
    if hands not in ("tracking", "fixed"):
        raise ValueError(f"unknown hands method {hands!r}")
    if meter not in ("global", "anchored"):
        raise ValueError(f"unknown meter mode {meter!r}")
    if beat_fix not in (None, "dedupe", "unify"):
        raise ValueError(f"unknown beat_fix {beat_fix!r}")
    if triplets not in ("t0", "both", "none"):
        raise ValueError(f"unknown triplets rule {triplets!r}")
    if voices not in VOICE_METHODS:
        raise ValueError(f"unknown voices method {voices!r}")
    if not isinstance(max_gap, int) or isinstance(max_gap, bool) or max_gap < 0:
        raise ValueError(f"max_gap must be a non-negative integer, got {max_gap!r}")
    ordered = sorted(notes, key=lambda n: (n["onset"], n["pitch"]))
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
    if beat_fix is not None and len(beats) >= 3:
        from mt.score.beat_fix import dedupe, unify_level

        if beat_fix == "dedupe":
            beats, downbeats = dedupe(beats, downbeats)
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
    if meter == "anchored":
        beats, num, fd = anchor_beats(beats, downbeats)
    else:
        num, fd = infer_meter(beats, downbeats)
    covered, n_pre = cover(beats, t_min, t_max)
    fd = (fd + n_pre) % num
    qn = quantize(ordered, covered, triplets=triplets, compound=compound)
    key = estimate_key_fifths(ordered, key_profile)
    staves = split_tracking(ordered) if hands == "tracking" else split_fixed(ordered)
    for q in qn:
        q["staff"] = staves[q["src"]]
    doc = {
        "source": {"notes": source or "input note list", "method": f"beats={beat_name};hands={hands};meter={meter}" + (f";beat_fix={beat_fix}" if beat_fix else "") + method_suffix(triplets, voices, max_gap) + (";compound" if compound else "")},
        "time_signature": [3 * num, 8] if compound else [num, 4],
        "key_fifths": key,
        "beats": covered,
        "first_downbeat": fd,
        "notes": qn,
    }
    if voices != "single":  # the default writes no "voice" key: the doc is exactly the pre-6b one
        doc = assign_voices(doc, voices)
    doc = tidy(doc, max_gap)
    validate_score(doc)
    return doc
