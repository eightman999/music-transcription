"""Multi-track accompaniment arranger and stereo renderer.

Turns a validated song DSL into a structured 4-part arrangement
(keys, bass, pad, drums) that scales dynamically across sections
(intro / A / B / sabi / outro) and style presets (ballad / pop / emo / lofi).

Outputs:
- `backing.mid`  : GM multi-instrument MIDI (usable in DAW / MuseScore / VoiSona guide)
- `backing.wav`  : stereo 44.1 kHz instrumental WAV (exact bar-0 timeline)
"""

import itertools
import math
import shutil
import subprocess
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pretty_midi
import soundfile as sf
from scipy.signal import butter, sosfilt

from compose.dsl import parse_chord, scale_pcs

# General MIDI drum note numbers (channel 10)
KICK = 36
SNARE = 38
RIM = 37
CHH = 42  # closed hi-hat
OHH = 46  # open hi-hat
CRASH = 49


def _section_for_bar(doc: Dict[str, Any]) -> List[Tuple[str, int]]:
    """Return [(section_name, bar_offset_within_section), ...] per bar."""
    total = len(doc["bars"])
    result: List[Tuple[str, int]] = []
    for sec in doc.get("sections", []):
        name = str(sec.get("name", "A"))
        bars = int(sec.get("bars", 0))
        for k in range(bars):
            if len(result) < total:
                result.append((name, k))
    while len(result) < total:
        result.append(("A", len(result)))
    return result


def _section_energy(name: str) -> float:
    low = name.lower()
    if "sabi" in low or "chorus" in low:
        return 1.0
    if low in ("b", "pre", "bridge", "interlude") or (len(low) == 2 and low[0] == "b" and low[1].isdigit()):
        return 0.78
    if "intro" in low or "outro" in low:
        return 0.42
    return 0.65


def _chord_voicing(
    chord_name: str,
    base_octave: int = 3,
    prev_voicing: Optional[List[int]] = None,
) -> Tuple[int, List[int]]:
    """Return (root_pc, sorted MIDI voicing around base_octave) with smooth voice leading."""
    root_pc, pcs = parse_chord(chord_name)
    unique_pcs = sorted(set(pcs))
    lo, hi = 48, 76  # C3..E5

    if not prev_voicing:
        base = (base_octave + 1) * 12  # C3 = 48
        notes = sorted(base + ((pc - root_pc) % 12) + root_pc for pc in unique_pcs)
        adjusted: List[int] = []
        for p in notes:
            while p > 74:
                p -= 12
            while p < lo:
                p += 12
            adjusted.append(p)
        return root_pc, sorted(set(adjusted))

    per_pc_cands: List[List[int]] = []
    for pc in unique_pcs:
        cands = [m for m in range(lo, hi + 1) if (m % 12) == pc]
        if not cands:
            cands = [lo + pc]
        per_pc_cands.append(cands)

    prev_center = sum(prev_voicing) / len(prev_voicing)

    def _cost(combo: Tuple[int, ...]) -> Tuple[float, float]:
        vo = sorted(set(combo))
        if len(vo) == len(prev_voicing):
            move = sum(abs(a - b) for a, b in zip(vo, prev_voicing)) / len(vo)
        else:
            move = sum(min(abs(a - b) for b in prev_voicing) for a in vo) / len(vo)
        span = vo[-1] - vo[0]
        span_pen = max(0, span - 14) * 1.5
        center_pen = abs((sum(vo) / len(vo)) - 60.0) * 0.15
        # Slight preference to stay close to previous center when ambiguous
        drift_pen = abs((sum(vo) / len(vo)) - prev_center) * 0.05
        return (move + span_pen + center_pen + drift_pen, float(span))

    best = min(itertools.product(*per_pc_cands), key=_cost)
    return root_pc, sorted(set(best))


def _bass_midi(root_pc: int) -> int:
    """Place bass root cleanly in E1..Eb2 / C2..B2 range (MIDI 36..47)."""
    p = 36 + (root_pc % 12)
    if p > 45:  # A2 -> drop to A1 for fuller bottom end
        p -= 12
    return p


def _passing_bass_note(
    cur_bass: int,
    next_bass: int,
    fifth: int,
    scale_set: set[int],
) -> int:
    """Pick a smooth diatonic or chromatic approach note from cur_bass to next_bass."""
    diff = next_bass - cur_bass
    if diff == 0:
        return fifth
    direction = 1 if diff > 0 else -1
    if abs(diff) >= 3:
        for step in (2, 1):
            cand = next_bass - direction * step
            if 34 <= cand <= 52 and (cand % 12) in scale_set:
                return cand
        cand = next_bass - direction
        if 34 <= cand <= 52:
            return cand
    return fifth


def _has_vocal_tail_space(bar: Dict[str, Any]) -> bool:
    """Return True if no new pitched vocal note attacks during beats 2.25..4.0."""
    pos = 0.0
    for note in bar.get("notes", []):
        if note.get("_midi") is not None and 2.25 <= pos < 4.0:
            return False
        pos += float(note.get("_beats", note.get("len", 0.0)))
    return True


def _drum_pattern(style: str, sec_name: str, bar_in_sec: int, bpb: float) -> List[Tuple[float, int, int]]:
    """Return [(beat_offset, drum_pitch, velocity), ...] for one bar."""
    low = sec_name.lower()
    is_intro_outro = ("intro" in low or "outro" in low)
    is_sabi = ("sabi" in low or "chorus" in low)
    is_b = (low in ("b", "pre", "bridge"))

    events: List[Tuple[float, int, int]] = []
    beats = int(round(bpb))
    if beats < 2:
        return events

    if style == "ballad":
        if is_intro_outro:
            return events
        if is_sabi:
            events.append((0.0, KICK, 74))
            if beats >= 4:
                events.append((2.0, RIM, 62))
                events.append((2.5, KICK, 58))
            for step in range(beats * 2):
                events.append((step * 0.5, CHH, 42 if step % 2 == 0 else 32))
            if bar_in_sec == 0:
                events.append((0.0, CRASH, 64))
        elif is_b:
            events.append((0.0, KICK, 60))
            if beats >= 4:
                events.append((2.0, RIM, 54))
        return events

    if style == "lofi":
        if is_intro_outro:
            # Gentle hi-hat pulse only on bar 1+
            if bar_in_sec > 0:
                for step in range(beats * 2):
                    events.append((step * 0.5, CHH, 38 if step % 2 == 0 else 28))
            return events
        events.append((0.0, KICK, 84 if is_sabi else 74))
        if beats >= 4:
            events.append((1.0, SNARE, 70 if is_sabi else 60))
            events.append((2.25, KICK, 66))
            events.append((2.5, KICK, 76 if is_sabi else 66))
            events.append((3.0, SNARE, 74 if is_sabi else 64))
        elif beats == 3:
            events.append((2.0, SNARE, 66))
        for step in range(beats * 2):
            vel = 48 if step % 2 == 0 else 34
            if is_sabi and step == beats * 2 - 1:
                events.append((step * 0.5, OHH, 46))
            else:
                events.append((step * 0.5, CHH, vel))
        return events

    if style == "emo":
        if is_intro_outro:
            events.append((0.0, KICK, 82))
            if beats >= 4:
                events.append((2.0, SNARE, 76))
            return events
        if is_sabi and bar_in_sec == 0:
            events.append((0.0, CRASH, 92))
        events.append((0.0, KICK, 96 if is_sabi else 86))
        if beats >= 4:
            events.append((1.0, SNARE, 92 if is_sabi else 82))
            events.append((1.5, KICK, 78))
            events.append((2.0, KICK, 90 if is_sabi else 80))
            events.append((2.5, KICK, 82))
            events.append((3.0, SNARE, 96 if is_sabi else 86))
        for step in range(beats * 2):
            if is_sabi:
                events.append((step * 0.5, OHH if step % 2 == 0 else CHH, 68 if step % 2 == 0 else 54))
            else:
                events.append((step * 0.5, CHH, 62 if step % 2 == 0 else 48))
        return events

    if style == "march":
        is_interlude = ("interlude" in low)
        if bar_in_sec == 0 and (is_sabi or is_interlude or "intro" in low or "outro" in low):
            events.append((0.0, CRASH, 92 if is_sabi else 78))
        # Parade bass drum on beats 1 and 3
        events.append((0.0, KICK, 96 if is_sabi else 84))
        if beats >= 4:
            events.append((2.0, KICK, 92 if is_sabi else 80))
        # Crisp military marching snare cadence
        sn_hi = 94 if is_sabi else (84 if (is_b or is_interlude) else 74)
        sn_lo = max(48, sn_hi - 22)
        if beats >= 4:
            events.append((1.0, SNARE, sn_hi))
            events.append((1.75, SNARE, sn_lo))
            events.append((2.0, SNARE, sn_lo))
            events.append((3.0, SNARE, sn_hi))
            if is_sabi or is_b or is_interlude or "intro" in low:
                events.append((3.5, SNARE, sn_lo))
                events.append((3.75, SNARE, sn_lo + 6))
        else:
            events.append((1.0, SNARE, sn_hi))
        return events

    # Default: pop (crisp 8-beat)
    if is_intro_outro:
        for b in range(beats):
            events.append((float(b), CHH, 42))
        return events
    if is_sabi and bar_in_sec == 0:
        events.append((0.0, CRASH, 82))
    events.append((0.0, KICK, 90 if is_sabi else 80))
    if beats >= 4:
        events.append((1.0, SNARE, 82 if is_sabi else 74))
        events.append((2.0, KICK, 82 if is_sabi else 72))
        events.append((2.5, KICK, 76 if is_sabi else 64))
        events.append((3.0, SNARE, 86 if is_sabi else 76))
    for step in range(beats * 2):
        events.append((step * 0.5, CHH, 56 if step % 2 == 0 else 42))
    return events


def arrange_song(doc: Dict[str, Any]) -> Dict[str, Any]:
    """Generate multi-track accompaniment events (times in seconds)."""
    bpm = float(doc["bpm"])
    bpb = float(doc["_beats_per_bar"])
    spb = 60.0 / bpm
    style = str(doc.get("meta", {}).get("style") or "pop").lower()
    accompaniment = str(doc.get("accompaniment") or "block").lower()
    sec_map = _section_for_bar(doc)

    keys: List[Dict[str, Any]] = []
    bass: List[Dict[str, Any]] = []
    pad: List[Dict[str, Any]] = []
    drums: List[Dict[str, Any]] = []
    scale_set = set(scale_pcs(doc["key"]))
    prev_voicing: Optional[List[int]] = None

    for i, bar in enumerate(doc["bars"]):
        sec_name, bar_in_sec = sec_map[i]
        energy = _section_energy(sec_name)
        bar_onset = i * bpb * spb
        bar_dur = bpb * spb
        root_pc, voicing = _chord_voicing(bar["chord"], base_octave=3, prev_voicing=prev_voicing)
        prev_voicing = voicing
        bass_root = _bass_midi(root_pc)
        fifth = bass_root + 7 if bass_root + 7 <= 52 else bass_root - 5
        next_bass_root = (
            _bass_midi(parse_chord(doc["bars"][i + 1]["chord"])[0])
            if i + 1 < len(doc["bars"]) else bass_root
        )
        passing_bass = _passing_bass_note(bass_root, next_bass_root, fifth, scale_set)

        # ---- Keys (piano / electric piano / brass for march) ----
        key_vel = int(round(48 + 30 * energy))
        if style == "march":
            # Bold military brass chord stabs & fanfare swells
            march_vel = int(round(68 + 26 * energy))
            if "intro" in sec_name.lower() or "outro" in sec_name.lower():
                hits = [(0.0, 2.0, 6), (2.0, 1.5, 2), (3.5, 0.5, 8)] if bpb >= 4.0 else [(0.0, bpb, 4)]
            elif energy >= 0.9:
                # Soaring heroic chorus stabs with march push
                hits = [(0.0, 1.5, 8), (1.5, 0.5, 0), (2.0, 1.5, 6), (3.5, 0.5, 4)] if bpb >= 4.0 else [(0.0, bpb, 6)]
            else:
                # Crisp 1-and-3 military march comping
                hits = [(0.0, 0.85, 4), (1.0, 0.65, -8), (2.0, 0.85, 2), (3.0, 0.65, -6)] if bpb >= 4.0 else [(0.0, bpb, 0)]
            for beat_pos, beat_len, dv in hits:
                for idx, p in enumerate(voicing):
                    keys.append({
                        "pitch": p,
                        "onset": round(bar_onset + beat_pos * spb, 6),
                        "offset": round(bar_onset + (beat_pos + beat_len) * spb - 0.02, 6),
                        "velocity": max(34, min(114, march_vel + dv - idx * 2)),
                    })
        elif accompaniment == "arp" and style != "lofi":
            step = 0.5 * spb
            n_steps = int(round(bpb * 2))
            pattern = voicing + voicing[-2:0:-1] if len(voicing) > 2 else voicing
            for k in range(n_steps):
                onset = bar_onset + k * step
                accent = 6 if k % 2 == 0 else -4
                keys.append({
                    "pitch": pattern[k % len(pattern)],
                    "onset": round(onset, 6),
                    "offset": round(onset + step * 1.15, 6),
                    "velocity": max(24, min(110, key_vel + accent)),
                })
        elif style == "lofi":
            # Warm Rhodes: chord on beat 1 + gentle syncopated re-hit on beat 2.5
            for idx, p in enumerate(voicing):
                strum = idx * 0.014
                keys.append({
                    "pitch": p,
                    "onset": round(bar_onset + strum, 6),
                    "offset": round(bar_onset + min(2.4, bpb) * spb, 6),
                    "velocity": max(24, key_vel - idx * 2),
                })
            if bpb >= 4.0:
                for idx, p in enumerate(voicing):
                    strum = idx * 0.012
                    keys.append({
                        "pitch": p,
                        "onset": round(bar_onset + 2.5 * spb + strum, 6),
                        "offset": round(bar_onset + bar_dur - 0.02, 6),
                        "velocity": max(22, key_vel - 8 - idx * 2),
                    })
        else:
            # Rhythmic chord comping: beat 1 + beat 3 (plus beat 4.5 push in sabi)
            hits = [(0.0, min(2.0, bpb), 0)]
            if bpb >= 4.0:
                hits.append((2.0, 2.0, -6))
            for beat_pos, beat_len, dv in hits:
                for idx, p in enumerate(voicing):
                    strum = idx * 0.008
                    keys.append({
                        "pitch": p,
                        "onset": round(bar_onset + beat_pos * spb + strum, 6),
                        "offset": round(bar_onset + (beat_pos + beat_len) * spb - 0.02, 6),
                        "velocity": max(24, min(110, key_vel + dv)),
                    })

        # Phrase-end obligato fill (ascending arpeggio in keys/brass when vocal breathes/holds)
        if (
            energy >= 0.75
            and bpb >= 4.0
            and i % 2 == 1
            and "intro" not in sec_name.lower()
            and "outro" not in sec_name.lower()
            and _has_vocal_tail_space(bar)
            and voicing
        ):
            fill_pitches = [min(84, p + 12) for p in voicing[:3]]
            for step_idx, beat_off in enumerate((2.5, 3.0, 3.5)):
                fp = fill_pitches[step_idx % len(fill_pitches)]
                keys.append({
                    "pitch": fp,
                    "onset": round(bar_onset + beat_off * spb, 6),
                    "offset": round(bar_onset + (beat_off + 0.45) * spb, 6),
                    "velocity": min(112, key_vel + 14 + step_idx * 4),
                })

        # ---- Bass ----
        if style == "march":
            # Tuba root-fifth parade march bass with passing/approach tone at phrase ends
            bass_vel = int(round(78 + 22 * energy))
            if bpb >= 4.0:
                bass.append({
                    "pitch": bass_root,
                    "onset": round(bar_onset, 6),
                    "offset": round(bar_onset + 1.65 * spb, 6),
                    "velocity": bass_vel,
                })
                bass.append({
                    "pitch": fifth,
                    "onset": round(bar_onset + 2.0 * spb, 6),
                    "offset": round(bar_onset + 3.45 * spb, 6),
                    "velocity": max(52, bass_vel - 6),
                })
                if energy >= 0.75 or (i % 2 == 1 and next_bass_root != bass_root):
                    bass.append({
                        "pitch": passing_bass if next_bass_root != bass_root else bass_root,
                        "onset": round(bar_onset + 3.5 * spb, 6),
                        "offset": round(bar_onset + 3.92 * spb, 6),
                        "velocity": max(50, bass_vel - 10),
                    })
            else:
                bass.append({
                    "pitch": bass_root,
                    "onset": round(bar_onset, 6),
                    "offset": round(bar_onset + bar_dur - 0.04, 6),
                    "velocity": bass_vel,
                })
        elif "intro" not in sec_name.lower() or bar_in_sec > 0:
            bass_vel = int(round(62 + 28 * energy))
            if style == "ballad":
                if bpb >= 4.0 and i % 2 == 1 and energy >= 0.6 and next_bass_root != bass_root:
                    bass.append({
                        "pitch": bass_root,
                        "onset": round(bar_onset, 6),
                        "offset": round(bar_onset + 3.45 * spb, 6),
                        "velocity": bass_vel,
                    })
                    bass.append({
                        "pitch": passing_bass,
                        "onset": round(bar_onset + 3.5 * spb, 6),
                        "offset": round(bar_onset + 3.95 * spb, 6),
                        "velocity": max(42, bass_vel - 12),
                    })
                else:
                    bass.append({
                        "pitch": bass_root,
                        "onset": round(bar_onset, 6),
                        "offset": round(bar_onset + bar_dur - 0.04, 6),
                        "velocity": bass_vel,
                    })
            elif style == "emo":
                # Driving 8th-note root bass with passing approach on bar end
                n_steps = int(round(bpb * 2))
                for k in range(n_steps):
                    if k == n_steps - 1 and next_bass_root != bass_root:
                        p = passing_bass
                    elif k == n_steps - 1 and energy >= 0.9:
                        p = fifth
                    else:
                        p = bass_root
                    bass.append({
                        "pitch": p,
                        "onset": round(bar_onset + k * 0.5 * spb, 6),
                        "offset": round(bar_onset + (k + 0.85) * 0.5 * spb, 6),
                        "velocity": max(40, bass_vel - (6 if k % 2 else 0)),
                    })
            else:
                # Groove: root (1..2.5), root/passing approach (2.5..4)
                if bpb >= 4.0:
                    bass.append({
                        "pitch": bass_root,
                        "onset": round(bar_onset, 6),
                        "offset": round(bar_onset + 2.35 * spb, 6),
                        "velocity": bass_vel,
                    })
                    bass.append({
                        "pitch": bass_root,
                        "onset": round(bar_onset + 2.5 * spb, 6),
                        "offset": round(bar_onset + 3.4 * spb, 6),
                        "velocity": max(40, bass_vel - 8),
                    })
                    bass.append({
                        "pitch": passing_bass if (i % 2 == 1 and next_bass_root != bass_root) else fifth,
                        "onset": round(bar_onset + 3.5 * spb, 6),
                        "offset": round(bar_onset + 3.95 * spb, 6),
                        "velocity": max(38, bass_vel - 12),
                    })
                else:
                    bass.append({
                        "pitch": bass_root,
                        "onset": round(bar_onset, 6),
                        "offset": round(bar_onset + bar_dur - 0.04, 6),
                        "velocity": bass_vel,
                    })

        # ---- Warm Pad / Orchestral Strings ----
        if energy >= 0.75 or (style == "march" and "intro" not in sec_name.lower()):
            pad_vel = int(round(36 + 22 * energy)) if style != "march" else int(round(46 + 24 * energy))
            for p in voicing[-3:]:
                pad.append({
                    "pitch": p + 12 if p < 60 else p,
                    "onset": round(bar_onset, 6),
                    "offset": round(bar_onset + bar_dur, 6),
                    "velocity": pad_vel,
                })

        # ---- Drums ----
        for beat_off, dpitch, dvel in _drum_pattern(style, sec_name, bar_in_sec, bpb):
            onset = bar_onset + beat_off * spb
            drums.append({
                "pitch": dpitch,
                "onset": round(onset, 6),
                "offset": round(onset + 0.12, 6),
                "velocity": dvel,
            })

    total_sec = round(len(doc["bars"]) * bpb * spb, 6)
    return {
        "bpm": bpm,
        "style": style,
        "total_sec": total_sec,
        "keys": keys,
        "bass": bass,
        "pad": pad,
        "drums": drums,
    }


def arrangement_to_midi(doc: Dict[str, Any], arrangement: Optional[Dict[str, Any]] = None) -> pretty_midi.PrettyMIDI:
    """Convert arrangement into a GM multi-instrument PrettyMIDI."""
    arr = arrangement or arrange_song(doc)
    style = arr["style"]
    pm = pretty_midi.PrettyMIDI(initial_tempo=float(arr["bpm"]))

    if style == "march":
        key_program, bass_program, pad_program = 61, 58, 48  # Brass Section / Tuba / String Ensemble 1
    else:
        key_program = 4 if style == "lofi" else (27 if style == "emo" else 0)  # EP / Clean Guitar / Grand Piano
        bass_program = 33  # Electric Bass (finger)
        pad_program = 89   # Warm Pad
    keys_inst = pretty_midi.Instrument(program=key_program, name="brass" if style == "march" else "keys")
    for n in arr["keys"]:
        keys_inst.notes.append(pretty_midi.Note(
            velocity=n["velocity"], pitch=n["pitch"], start=n["onset"], end=n["offset"]))
    pm.instruments.append(keys_inst)

    bass_inst = pretty_midi.Instrument(program=bass_program, name="tuba" if style == "march" else "bass")
    for n in arr["bass"]:
        bass_inst.notes.append(pretty_midi.Note(
            velocity=n["velocity"], pitch=n["pitch"], start=n["onset"], end=n["offset"]))
    pm.instruments.append(bass_inst)

    if arr["pad"]:
        pad_inst = pretty_midi.Instrument(program=pad_program, name="strings" if style == "march" else "pad")
        for n in arr["pad"]:
            pad_inst.notes.append(pretty_midi.Note(
                velocity=n["velocity"], pitch=n["pitch"], start=n["onset"], end=n["offset"]))
        pm.instruments.append(pad_inst)

    if arr["drums"]:
        drum_inst = pretty_midi.Instrument(program=0, is_drum=True, name="drums")
        for n in arr["drums"]:
            drum_inst.notes.append(pretty_midi.Note(
                velocity=n["velocity"], pitch=n["pitch"], start=n["onset"], end=n["offset"]))
        pm.instruments.append(drum_inst)

    return pm


# ---- Stereo multi-timbral synthesizer -----------------------------------

def _midi_to_hz(midi: int) -> float:
    return 440.0 * (2.0 ** ((midi - 69) / 12.0))


def _synth_brass_note(pitch: int, dur: float, velocity: int, fs: int) -> np.ndarray:
    """Bold orchestral brass-section voice with horn swell and bright odd/even harmonics."""
    rel = 0.14
    total = max(0.05, dur + rel)
    n = int(total * fs)
    t = np.arange(n, dtype=np.float64) / fs
    f0 = _midi_to_hz(pitch)

    partials = [(1, 1.0), (2, 0.72), (3, 0.52), (4, 0.34), (5, 0.22), (6, 0.12)]
    sig = np.zeros(n, dtype=np.float64)
    for k, amp in partials:
        if k * f0 < fs * 0.45:
            # Slight brass bloom on upper harmonics
            bloom = 1.0 - 0.55 * np.exp(-t / (0.04 + 0.012 * k))
            sig += amp * bloom * np.sin(2.0 * np.pi * k * f0 * t)

    env = np.ones(n, dtype=np.float64)
    atk = min(n, max(1, int(0.032 * fs)))
    env[:atk] = np.linspace(0.0, 1.0, atk) ** 1.1
    rel_start = min(n, int(dur * fs))
    if rel_start < n:
        env[rel_start:] = np.linspace(1.0, 0.0, n - rel_start) ** 1.4

    return (velocity / 127.0) * 0.65 * env * sig


def _synth_ep_note(pitch: int, dur: float, velocity: int, fs: int, warm: bool) -> np.ndarray:
    """Warm electric-piano / piano voice with tine attack and mellow sustain."""
    rel = 0.18
    total = max(0.05, dur + rel)
    n = int(total * fs)
    t = np.arange(n, dtype=np.float64) / fs
    f0 = _midi_to_hz(pitch)

    partials = [(1, 1.0, 2.2), (2, 0.36 if warm else 0.48, 1.1),
                (3, 0.14 if warm else 0.24, 0.55), (4, 0.06 if warm else 0.12, 0.28)]
    sig = np.zeros(n, dtype=np.float64)
    for k, amp, tau in partials:
        if k * f0 < fs * 0.45:
            sig += amp * np.exp(-t / tau) * np.sin(2.0 * np.pi * k * f0 * t)
    # Soft tine transient
    if 7 * f0 < fs * 0.45:
        sig += (0.04 if warm else 0.08) * np.exp(-t / 0.025) * np.sin(2.0 * np.pi * 7 * f0 * t)

    env = np.ones(n, dtype=np.float64)
    atk = max(1, int(0.008 * fs))
    env[:atk] = np.linspace(0.0, 1.0, atk)
    rel_start = min(n, int(dur * fs))
    if rel_start < n:
        env[rel_start:] = np.linspace(1.0, 0.0, n - rel_start) ** 1.6

    return (velocity / 127.0) * env * sig


def _synth_bass_note(pitch: int, dur: float, velocity: int, fs: int) -> np.ndarray:
    """Round, warm electric bass voice."""
    rel = 0.08
    total = max(0.05, dur + rel)
    n = int(total * fs)
    t = np.arange(n, dtype=np.float64) / fs
    f0 = _midi_to_hz(pitch)

    sig = (1.0 * np.exp(-t / 2.6) * np.sin(2.0 * np.pi * f0 * t)
           + 0.42 * np.exp(-t / 0.75) * np.sin(2.0 * np.pi * 2 * f0 * t)
           + 0.14 * np.exp(-t / 0.25) * np.sin(2.0 * np.pi * 3 * f0 * t))
    env = np.ones(n, dtype=np.float64)
    atk = max(1, int(0.010 * fs))
    env[:atk] = np.linspace(0.0, 1.0, atk)
    rel_start = min(n, int(dur * fs))
    if rel_start < n:
        env[rel_start:] = np.linspace(1.0, 0.0, n - rel_start)

    return (velocity / 127.0) * env * sig


def _synth_pad_note(pitch: int, dur: float, velocity: int, fs: int) -> Tuple[np.ndarray, np.ndarray]:
    """Lush detuned stereo pad voice."""
    rel = 0.45
    total = max(0.1, dur + rel)
    n = int(total * fs)
    t = np.arange(n, dtype=np.float64) / fs
    f0 = _midi_to_hz(pitch)

    left = (np.sin(2.0 * np.pi * f0 * 0.9985 * t)
            + 0.35 * np.sin(2.0 * np.pi * 2 * f0 * 0.999 * t))
    right = (np.sin(2.0 * np.pi * f0 * 1.0015 * t)
             + 0.35 * np.sin(2.0 * np.pi * 2 * f0 * 1.001 * t))

    env = np.ones(n, dtype=np.float64)
    atk = min(n, max(1, int(0.28 * fs)))
    env[:atk] = np.linspace(0.0, 1.0, atk) ** 1.3
    rel_start = min(n, int(dur * fs))
    if rel_start < n:
        env[rel_start:] = np.linspace(1.0, 0.0, n - rel_start) ** 1.5

    scale = (velocity / 127.0) * env
    return scale * left, scale * right


def _synth_drum_hit(pitch: int, velocity: int, fs: int, rng: np.random.Generator) -> np.ndarray:
    """Synthesize punchy kick / snare / rim / hi-hat / crash."""
    amp = velocity / 127.0
    if pitch == KICK:
        n = int(0.28 * fs)
        t = np.arange(n, dtype=np.float64) / fs
        freq = 48.0 + 115.0 * np.exp(-t / 0.022)
        phase = 2.0 * np.pi * np.cumsum(freq) / fs
        body = np.sin(phase) * np.exp(-t / 0.095)
        click = np.exp(-t / 0.004) * np.sin(2.0 * np.pi * 1200.0 * t) * 0.25
        return amp * np.tanh(1.5 * (body + click))

    if pitch == SNARE:
        n = int(0.22 * fs)
        t = np.arange(n, dtype=np.float64) / fs
        noise = rng.standard_normal(n)
        sos = butter(2, [900, 7500], btype="bandpass", fs=fs, output="sos")
        snare_wires = sosfilt(sos, noise) * np.exp(-t / 0.065) * 0.85
        tone = np.sin(2.0 * np.pi * (185.0 + 40.0 * np.exp(-t / 0.015)) * t) * np.exp(-t / 0.045) * 0.55
        return amp * (snare_wires + tone)

    if pitch == RIM:
        n = int(0.08 * fs)
        t = np.arange(n, dtype=np.float64) / fs
        return amp * 0.7 * np.exp(-t / 0.014) * (
            np.sin(2.0 * np.pi * 820.0 * t) + 0.5 * np.sin(2.0 * np.pi * 1950.0 * t))

    if pitch in (CHH, OHH, CRASH):
        dur = 0.065 if pitch == CHH else (0.28 if pitch == OHH else 0.95)
        tau = 0.018 if pitch == CHH else (0.095 if pitch == OHH else 0.34)
        hp = 6800 if pitch == CHH else (5200 if pitch == OHH else 3400)
        n = int(dur * fs)
        t = np.arange(n, dtype=np.float64) / fs
        noise = rng.standard_normal(n)
        sos = butter(2, hp, btype="highpass", fs=fs, output="sos")
        return amp * 0.45 * sosfilt(sos, noise) * np.exp(-t / tau)

    return np.zeros(int(0.05 * fs), dtype=np.float64)


def _add_stereo(buf: np.ndarray, sig_l: np.ndarray, sig_r: np.ndarray, start: int) -> None:
    end = start + len(sig_l)
    if start < 0 or start >= len(buf):
        return
    if end > len(buf):
        sig_l = sig_l[: len(buf) - start]
        sig_r = sig_r[: len(buf) - start]
        end = len(buf)
    buf[start:end, 0] += sig_l
    buf[start:end, 1] += sig_r


def _apply_simple_room(stereo: np.ndarray, fs: int, mix: float = 0.14) -> np.ndarray:
    """Lightweight stereo early-reflections / comb room glue."""
    if mix <= 0:
        return stereo
    wet = np.zeros_like(stereo)
    taps = [
        (0.023, 0.42, 0.25),
        (0.037, 0.24, 0.38),
        (0.053, 0.30, 0.18),
        (0.079, 0.16, 0.26),
        (0.113, 0.18, 0.12),
    ]
    for delay_s, gl, gr in taps:
        d = int(delay_s * fs)
        if d < len(stereo):
            wet[d:, 0] += stereo[:-d, 0] * gl + stereo[:-d, 1] * (gr * 0.4)
            wet[d:, 1] += stereo[:-d, 1] * gr + stereo[:-d, 0] * (gl * 0.4)
    sos = butter(2, 4200, btype="lowpass", fs=fs, output="sos")
    wet[:, 0] = sosfilt(sos, wet[:, 0])
    wet[:, 1] = sosfilt(sos, wet[:, 1])
    return stereo * (1.0 - mix * 0.35) + wet * mix


def render_arrangement_synth(
    arrangement: Dict[str, Any],
    fs: int = 44100,
    tail: float = 1.0,
) -> np.ndarray:
    """Render arrangement into a normalized stereo float64 array (N, 2)."""
    total_sec = float(arrangement["total_sec"]) + tail
    n_samples = max(1, int(math.ceil(total_sec * fs)))
    style = arrangement.get("style", "pop")
    warm_keys = style in ("lofi", "ballad")

    keys_bus = np.zeros((n_samples, 2), dtype=np.float64)
    bass_bus = np.zeros((n_samples, 2), dtype=np.float64)
    pad_bus = np.zeros((n_samples, 2), dtype=np.float64)
    drum_bus = np.zeros((n_samples, 2), dtype=np.float64)

    for n in arrangement["keys"]:
        dur = max(0.04, n["offset"] - n["onset"])
        if style == "march":
            sig = _synth_brass_note(n["pitch"], dur, n["velocity"], fs)
        else:
            sig = _synth_ep_note(n["pitch"], dur, n["velocity"], fs, warm=warm_keys)
        # Gentle stereo width based on pitch (low slightly left, high slightly right)
        pan = np.clip((n["pitch"] - 60) / 28.0, -0.45, 0.45)
        gl = math.cos((pan + 1.0) * math.pi / 4.0)
        gr = math.sin((pan + 1.0) * math.pi / 4.0)
        _add_stereo(keys_bus, sig * gl, sig * gr, int(n["onset"] * fs))

    for n in arrangement["bass"]:
        dur = max(0.04, n["offset"] - n["onset"])
        sig = _synth_bass_note(n["pitch"], dur, n["velocity"], fs)
        _add_stereo(bass_bus, sig * 0.707, sig * 0.707, int(n["onset"] * fs))

    for n in arrangement["pad"]:
        dur = max(0.08, n["offset"] - n["onset"])
        sl, sr = _synth_pad_note(n["pitch"], dur, n["velocity"], fs)
        _add_stereo(pad_bus, sl, sr, int(n["onset"] * fs))

    rng = np.random.default_rng(42)
    for n in arrangement["drums"]:
        sig = _synth_drum_hit(n["pitch"], n["velocity"], fs, rng)
        pan = 0.0
        if n["pitch"] in (CHH, OHH):
            pan = 0.22
        elif n["pitch"] == CRASH:
            pan = -0.25
        elif n["pitch"] == RIM:
            pan = -0.15
        gl = math.cos((pan + 1.0) * math.pi / 4.0)
        gr = math.sin((pan + 1.0) * math.pi / 4.0)
        _add_stereo(drum_bus, sig * gl, sig * gr, int(n["onset"] * fs))

    # Warm low-pass on lofi keys/pad for authentic mellow feel
    if style == "lofi":
        sos_lp = butter(2, 3200, btype="lowpass", fs=fs, output="sos")
        for ch in (0, 1):
            keys_bus[:, ch] = sosfilt(sos_lp, keys_bus[:, ch])

    # Bus levels + room glue on melodic buses
    melodic = keys_bus * 0.42 + pad_bus * 0.16
    melodic = _apply_simple_room(melodic, fs, mix=0.18 if style in ("ballad", "lofi") else 0.12)
    mix = melodic + bass_bus * 0.46 + drum_bus * 0.52

    # Gentle soft-clip and normalize to -1.5 dBFS headroom (leaves room for vocal)
    peak = float(np.max(np.abs(mix)))
    if peak > 0:
        mix = mix / peak * 0.84
    return mix


def render_backing_wav(
    doc: Dict[str, Any],
    wav_path: str,
    renderer: str = "synth",
    backing_midi_path: Optional[str] = None,
    fs: int = 44100,
) -> str:
    """Render accompaniment WAV using 'synth' (default) or 'mscore'."""
    arr = arrange_song(doc)
    if renderer == "mscore":
        mscore = shutil.which("mscore") or ("/opt/homebrew/bin/mscore" if Path("/opt/homebrew/bin/mscore").exists() else None)
        if not mscore:
            raise RuntimeError("mscore not found; use --renderer synth or install MuseScore")
        midi_p = backing_midi_path or str(Path(wav_path).with_suffix(".mid"))
        if not Path(midi_p).exists():
            arrangement_to_midi(doc, arr).write(midi_p)
        subprocess.run([mscore, "-o", wav_path, midi_p], check=True)
        return wav_path

    if renderer != "synth":
        raise ValueError(f"unknown backing renderer: {renderer!r} (expected 'synth' or 'mscore')")

    audio = render_arrangement_synth(arr, fs=fs)
    sf.write(wav_path, audio, fs, subtype="PCM_16")
    return wav_path
