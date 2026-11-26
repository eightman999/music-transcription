"""Context-aware procedural motif- and sequence-based DSL drafter.

Synthesizes original, seed-dependent 2-bar motifs using:
  - 2-beat Japanese metric foot alignment (4/4 = Foot 1 [0..2] + Foot 2 [2..4])
  - Harmonic context (strong beats, >=1.0-beat sustains, phrase tails, and leaps land on chord tones)
  - Stepwise passing/neighbor motion (<= 2 semitones) on short weak-beat non-chord tones
  - Diatonic sequences across 2-bar phrases (A -> A' transposed -> B -> tonic cadence)
  - Gap-Fill recovery after leaps (>= 5 semitones recover in opposite direction)
"""

import hashlib
import random
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from compose.dsl import MAJOR_SCALE, MINOR_SCALE, chord_context, parse_chord, parse_key


def _scale_midis(key: str, lo: int, hi: int) -> List[int]:
    tonic, mode = parse_key(key)
    intervals = MAJOR_SCALE if mode == "major" else MINOR_SCALE
    out = []
    for midi in range(lo, hi + 1):
        if (midi - tonic) % 12 in intervals:
            out.append(midi)
    return out


def _seed_for(slug: str, extra: Optional[int] = None) -> int:
    h = hashlib.sha256(f"{slug}:{extra if extra is not None else ''}".encode())
    return int.from_bytes(h.digest()[:8], "big")


def _is_instrumental(sec_name: str) -> bool:
    low = sec_name.lower()
    return any(tok in low for tok in ("intro", "outro", "interlude", "solo"))


def _is_sabi(sec_name: str) -> bool:
    low = sec_name.lower()
    return any(tok in low for tok in ("sabi", "chorus", "サビ"))


def _is_b_section(sec_name: str) -> bool:
    low = sec_name.lower()
    return low in ("b", "pre", "bridge") or (len(low) == 2 and low[0] == "b" and low[1].isdigit())


def _strong_beats(bpb: int) -> List[float]:
    if bpb == 4:
        return [0.0, 2.0]
    if bpb >= 2 and bpb % 2 == 0:
        return [0.0, float(bpb // 2)]
    return [0.0]


def _nearest_scale_idx(scale: List[int], midi: int) -> int:
    return min(range(len(scale)), key=lambda idx: abs(scale[idx] - midi))


def _snap_chord_midi(
    target_midi: int,
    chord_pcs: List[int],
    scale_set: set[int],
    lo: int,
    hi: int,
    max_midi: Optional[int] = None,
    min_midi: Optional[int] = None,
) -> int:
    cands = [m for m in range(lo, hi + 1) if (m % 12) in chord_pcs]
    if not cands:
        return max(lo, min(hi, target_midi))
    filtered = [
        m for m in cands
        if (max_midi is None or m <= max_midi) and (min_midi is None or m >= min_midi)
    ]
    pool = filtered or cands
    return min(
        pool,
        key=lambda m: (0 if (m % 12) in scale_set else 1, abs(m - target_midi)),
    )


def _nearest_pitch_class_midi(target_midi: int, pc: int, lo: int, hi: int) -> int:
    cands = [m for m in range(lo, hi + 1) if (m % 12) == (pc % 12)]
    if not cands:
        return max(lo, min(hi, target_midi))
    return min(cands, key=lambda m: abs(m - target_midi))


def _foot_blocks_for_style(style_name: str) -> Tuple[List[List[float]], List[List[float]]]:
    """Return 2-beat Japanese metric foot patterns for (normal_foot, phrase_end_foot)."""
    if style_name in ("ballad", "lofi"):
        foot1 = [
            [0.5, 0.5, 1.0],
            [1.0, 0.5, 0.5],
            [1.0, 1.0],
            [0.5, 0.5, 0.5, 0.5],
        ]
    else:  # march, pop, emo
        foot1 = [
            [0.5, 0.5, 0.5, 0.5],
            [0.5, 0.5, 1.0],
            [1.0, 0.5, 0.5],
            [1.0, 1.0],
        ]
    return foot1, foot1


def _build_bar_rhythm(
    bpb: int,
    style_name: str,
    is_phrase_end: bool,
    rng: random.Random,
) -> List[Tuple[float, bool]]:
    """Assemble a 2-beat foot-aligned rhythm [(beats, is_rest), ...] summing to bpb."""
    foot1_pool, foot2_pool = _foot_blocks_for_style(style_name)

    if bpb == 4:
        f1 = [(d, False) for d in rng.choice(foot1_pool)]
        if is_phrase_end:
            end_kind = rng.choice(["rest_1", "rest_half_3mora", "rest_half_2mora"])
            if end_kind == "rest_1":
                f2 = [(1.0, False), (1.0, True)]
            elif end_kind == "rest_half_3mora":
                f2 = [(0.5, False), (0.5, False), (0.5, False), (0.5, True)]
            else:
                f2 = [(0.5, False), (0.5, False), (1.0, True)]
        else:
            f2 = [(d, False) for d in rng.choice(foot2_pool)]

        rhythm = f1 + f2
        if sum(1 for _, is_r in rhythm if not is_r) < 3 and not is_phrase_end:
            rhythm = [(0.5, False), (0.5, False), (1.0, False), (0.5, False), (0.5, False), (1.0, False)]
        return rhythm

    if bpb == 3:
        one = [[1.0], [0.5, 0.5]]
        b0 = [(d, False) for d in rng.choice(one)]
        b1 = [(d, False) for d in rng.choice(one)]
        b2 = [(1.0, True)] if is_phrase_end else [(d, False) for d in rng.choice(one)]
        return b0 + b1 + b2

    one = [[1.0], [0.5, 0.5]]
    out: List[Tuple[float, bool]] = []
    for b_idx in range(bpb):
        if is_phrase_end and b_idx == bpb - 1:
            out.append((1.0, True))
        else:
            out.extend((d, False) for d in rng.choice(one))
    return out


def _assign_roles(
    rhythm: List[Tuple[float, bool]],
    contour_shape: str,
    is_phrase_end: bool,
    bpb: int,
    high_register: bool,
    rng: random.Random,
) -> List[Tuple[float, str]]:
    """Assign melodic contour roles respecting 2-beat foot heads, chord sustains, and gap-fill."""
    strong = _strong_beats(bpb)
    pitched_positions = [idx for idx, (_, is_r) in enumerate(rhythm) if not is_r]
    mid_pitched = len(pitched_positions) // 2

    roles: List[Tuple[float, str]] = []
    pos = 0.0
    prev_role: Optional[str] = None
    leap_used = False
    pitched_seen = 0

    for idx, (dur, is_rest) in enumerate(rhythm):
        if is_rest:
            roles.append((dur, "rest"))
            prev_role = "rest"
            pos += dur
            continue

        is_strong = any(abs(pos - sb) < 1e-6 for sb in strong)
        is_tail = (idx == len(rhythm) - 1) or rhythm[idx + 1][1]
        has_next_pitched = any(not r_is_r for _, r_is_r in rhythm[idx + 1:])
        must_be_chord = is_strong or dur >= 1.0 or is_tail

        if must_be_chord:
            if high_register and (pos == 0.0 or contour_shape == "ascending"):
                role = "high_chord"
            elif contour_shape == "ascending" and pos > 0.0:
                role = "chord_rise"
            else:
                role = "chord"
        elif prev_role == "leap_up":
            role = "recover_down"
        elif contour_shape == "triad_leap" and not leap_used and has_next_pitched:
            role = "leap_up"
            leap_used = True
        elif contour_shape == "arch":
            if pitched_seen < mid_pitched:
                if not leap_used and has_next_pitched and rng.random() < 0.65:
                    role = "leap_up"
                    leap_used = True
                else:
                    role = "step_up"
            else:
                role = "step_down"
        elif contour_shape == "ascending":
            role = "step_up"
        elif contour_shape == "cascade":
            role = "step_down" if pitched_seen > 0 else "step_up"
        else:  # wave
            role = "step_up" if pitched_seen % 2 == 0 else "step_down"

        roles.append((dur, role))
        prev_role = role
        pitched_seen += 1
        pos += dur

    return roles


def _build_cadence_cell(bpb: int, rng: random.Random) -> List[Tuple[float, str]]:
    """Build a 2-beat foot-aligned cadence bar landing cleanly on tonic."""
    if bpb == 4:
        if rng.random() < 0.5:
            return [(0.5, "chord"), (0.5, "step_to_tonic"), (1.0, "chord"), (1.0, "tonic_hold"), (1.0, "rest")]
        return [(1.0, "chord"), (1.0, "chord"), (1.0, "tonic_hold"), (1.0, "rest")]
    if bpb == 3:
        return [(1.0, "chord"), (1.0, "tonic_hold"), (1.0, "rest")]
    if bpb >= 2:
        return [(1.0, "chord"), (float(bpb) - 1.0, "tonic_hold")]
    return [(float(bpb), "tonic_hold")]


def _realize_bar(
    cell: List[Tuple[float, str]],
    chord_name: str,
    key: str,
    scale: List[int],
    tonic_pc: int,
    anchor_idx: int,
    bpb: int,
    lo: int,
    hi: int,
    velocity: int,
    prev_midi: Optional[int] = None,
    last_interval: int = 0,
    unison_run: int = 0,
) -> Tuple[List[Dict[str, Any]], int, Optional[int], int, int]:
    """Realize a rhythm+contour cell using harmonic context (chord anchors + stepwise passing tones)."""
    ctx = chord_context(chord_name, key)
    chord_pcs = ctx["chord_pcs"]
    scale_set = set(ctx["scale_pcs"])
    avoid_set = set(ctx["avoid_pcs"])
    strong = _strong_beats(bpb)

    notes: List[Dict[str, Any]] = []
    pos = 0.0
    cur_idx = max(0, min(len(scale) - 1, anchor_idx))
    cur_midi = prev_midi
    cur_interval = last_interval
    cur_unison = unison_run

    for idx, (dur, role) in enumerate(cell):
        is_strong = any(abs(pos - sb) < 1e-6 for sb in strong)
        is_tail = (idx == len(cell) - 1) or (cell[idx + 1][1] == "rest")
        must_be_chord = is_strong or dur >= 1.0 or is_tail

        if role == "rest":
            notes.append({"rest": True, "len": dur, "_beats": dur, "_midi": None})
            cur_interval = 0
            pos += dur
            continue

        max_m: Optional[int] = None
        min_m: Optional[int] = None

        if role == "chord":
            target_midi = scale[cur_idx]
            if cur_interval >= 5 and cur_midi is not None:
                max_m = cur_midi - 1 if cur_midi > lo else cur_midi
            elif cur_interval <= -5 and cur_midi is not None:
                min_m = cur_midi + 1 if cur_midi < hi else cur_midi
            midi = _snap_chord_midi(target_midi, chord_pcs, scale_set, lo, hi, max_midi=max_m, min_midi=min_m)
        elif role == "high_chord":
            hi_idx = min(len(scale) - 1, cur_idx + 1)
            target = scale[hi_idx]
            if cur_interval >= 5 and cur_midi is not None:
                max_m = cur_midi - 1 if cur_midi > lo else cur_midi
            elif cur_interval <= -5 and cur_midi is not None:
                min_m = cur_midi + 1 if cur_midi < hi else cur_midi
            midi = _snap_chord_midi(target, chord_pcs, scale_set, lo, hi, max_midi=max_m, min_midi=min_m)
        elif role == "chord_rise":
            if cur_interval >= 5 and cur_midi is not None:
                midi = _snap_chord_midi(scale[max(0, cur_idx - 1)], chord_pcs, scale_set, lo, hi, max_midi=cur_midi)
            else:
                rise_idx = min(len(scale) - 1, cur_idx + 1)
                midi = _snap_chord_midi(scale[rise_idx], chord_pcs, scale_set, lo, hi, min_midi=cur_midi)
        elif role == "leap_up":
            # Leaps must land on chord tones to avoid passing-tone dissonances
            if cur_interval >= 4 and cur_midi is not None:
                leap_idx = max(0, cur_idx - 1)
                midi = _snap_chord_midi(scale[leap_idx], chord_pcs, scale_set, lo, hi, max_midi=cur_midi)
            else:
                leap_idx = min(len(scale) - 1, cur_idx + 3)
                if leap_idx - cur_idx < 2 and cur_idx >= 3:
                    leap_idx = max(0, cur_idx - 3)
                midi = _snap_chord_midi(scale[leap_idx], chord_pcs, scale_set, lo, hi)
        elif role == "recover_down":
            step_dir = -1 if cur_interval >= 0 else 1
            rec_idx = max(0, min(len(scale) - 1, cur_idx + step_dir))
            midi = scale[rec_idx]
            if must_be_chord or (cur_midi is not None and abs(midi - cur_midi) >= 3 and (midi % 12) not in chord_pcs):
                midi = _snap_chord_midi(
                    midi, chord_pcs, scale_set, lo, hi,
                    max_midi=cur_midi if step_dir < 0 else None,
                    min_midi=cur_midi if step_dir > 0 else None,
                )
        elif role == "step_up":
            if cur_interval >= 5 and cur_midi is not None:
                nxt_idx = max(0, cur_idx - 1)
                midi = scale[nxt_idx]
            else:
                nxt_idx = min(len(scale) - 1, cur_idx + 1)
                midi = scale[nxt_idx]
            if must_be_chord or (cur_midi is not None and abs(midi - cur_midi) >= 3 and (midi % 12) not in chord_pcs):
                midi = _snap_chord_midi(midi, chord_pcs, scale_set, lo, hi, min_midi=cur_midi if cur_interval < 5 else None)
        elif role == "step_down":
            if cur_interval <= -5 and cur_midi is not None:
                nxt_idx = min(len(scale) - 1, cur_idx + 1)
                midi = scale[nxt_idx]
            else:
                nxt_idx = max(0, cur_idx - 1)
                midi = scale[nxt_idx]
            if must_be_chord or (cur_midi is not None and abs(midi - cur_midi) >= 3 and (midi % 12) not in chord_pcs):
                midi = _snap_chord_midi(midi, chord_pcs, scale_set, lo, hi, max_midi=cur_midi if cur_interval > -5 else None)
        elif role == "step_to_tonic":
            ref_midi = cur_midi if cur_midi is not None else scale[cur_idx]
            tonic_target = _nearest_pitch_class_midi(ref_midi, tonic_pc, lo, hi)
            t_idx = _nearest_scale_idx(scale, tonic_target)
            step_idx = min(len(scale) - 1, t_idx + 1) if (cur_midi is None or tonic_target <= cur_midi) else max(0, t_idx - 1)
            midi = scale[step_idx]
            if must_be_chord or (cur_midi is not None and abs(midi - cur_midi) >= 3 and (midi % 12) not in chord_pcs):
                midi = _snap_chord_midi(midi, chord_pcs, scale_set, lo, hi)
        elif role == "tonic_hold":
            ref_midi = cur_midi if cur_midi is not None else scale[cur_idx]
            midi = _nearest_pitch_class_midi(ref_midi, tonic_pc, lo, hi)
            if must_be_chord and (midi % 12) not in chord_pcs:
                midi = _snap_chord_midi(midi, chord_pcs, scale_set, lo, hi)
        else:
            midi = _snap_chord_midi(scale[cur_idx], chord_pcs, scale_set, lo, hi)

        # Final harmonic safety: enforce chord tone on strong beats, sustains (>=1.0), tails, or avoid tones on sustains
        if (must_be_chord or ((midi % 12) in avoid_set and dur >= 0.75)) and (midi % 12) not in chord_pcs:
            if not (role == "tonic_hold" and not must_be_chord):
                midi = _snap_chord_midi(midi, chord_pcs, scale_set, lo, hi, max_midi=max_m, min_midi=min_m)

        # Avoid >= 3 consecutive identical pitches (both on weak beats and repeated chord anchors)
        if cur_midi is not None and midi == cur_midi and cur_unison >= 2 and role != "tonic_hold":
            if must_be_chord:
                alt_cands = [m for m in range(lo, hi + 1) if (m % 12) in chord_pcs and m != cur_midi]
                if alt_cands:
                    midi = min(alt_cands, key=lambda m: (0 if (m % 12) in scale_set else 1, abs(m - cur_midi)))
            else:
                alt_idx = cur_idx + 1 if cur_idx + 1 < len(scale) else max(0, cur_idx - 1)
                cand = scale[alt_idx]
                if abs(cand - cur_midi) <= 2 or (cand % 12) in chord_pcs:
                    midi = cand

        if cur_midi is not None:
            cur_interval = midi - cur_midi
            cur_unison = (cur_unison + 1) if midi == cur_midi else 1
        else:
            cur_interval = 0
            cur_unison = 1
        cur_midi = midi
        cur_idx = _nearest_scale_idx(scale, midi)
        notes.append({
            "pitch": midi,
            "len": dur,
            "_beats": dur,
            "_midi": midi,
            "velocity": velocity,
        })
        pos += dur

    return notes, cur_idx, cur_midi, cur_interval, cur_unison


def _build_section_bars(
    sec_name: str,
    n_bars: int,
    chords: List[str],
    key: str,
    scale: List[int],
    tonic_pc: int,
    bpb: int,
    lo: int,
    hi: int,
    style_name: str,
    next_is_vocal: bool,
    is_final_vocal: bool,
    rng: random.Random,
    prev_midi: Optional[int] = None,
    last_interval: int = 0,
    unison_run: int = 0,
) -> Tuple[List[Dict[str, Any]], Optional[int], int, int]:
    """Build foot-aligned, harmonically grounded bars for one song section."""
    bars: List[Dict[str, Any]] = []
    if n_bars <= 0:
        return bars, prev_midi, last_interval, unison_run

    if _is_instrumental(sec_name):
        for k in range(n_bars):
            ch = chords[k % len(chords)]
            notes = [{"rest": True, "len": float(bpb), "_beats": float(bpb), "_midi": None}]
            last_interval = 0
            unison_run = 0
            bars.append({"chord": ch, "notes": notes})
        return bars, prev_midi, last_interval, unison_run

    is_sabi = _is_sabi(sec_name)
    is_b = _is_b_section(sec_name)

    if is_sabi:
        base_anchor = min(len(scale) - 1, max(0, int(len(scale) * 0.60)))
        vel = 96
    elif is_b:
        base_anchor = min(len(scale) - 1, max(0, int(len(scale) * 0.50)))
        vel = 90
    else:
        base_anchor = min(len(scale) - 1, max(0, int(len(scale) * 0.42)))
        vel = 86

    shapes_a = ["arch", "triad_leap", "ascending"]
    shapes_b = ["arch", "ascending", "wave", "cascade"]
    shape_a = rng.choice(shapes_a)
    shape_b = "ascending" if is_sabi else rng.choice([s for s in shapes_b if s != shape_a] or shapes_b)
    shape_c = rng.choice(shapes_a + ["wave"])

    cell_a = _assign_roles(
        _build_bar_rhythm(bpb, style_name, is_phrase_end=False, rng=rng),
        contour_shape=shape_a, is_phrase_end=False, bpb=bpb, high_register=is_sabi, rng=rng,
    )
    cell_b = _assign_roles(
        _build_bar_rhythm(bpb, style_name, is_phrase_end=True, rng=rng),
        contour_shape=shape_b, is_phrase_end=True, bpb=bpb, high_register=is_sabi, rng=rng,
    )
    cell_c = _assign_roles(
        _build_bar_rhythm(bpb, style_name, is_phrase_end=False, rng=rng),
        contour_shape=shape_c, is_phrase_end=False, bpb=bpb, high_register=is_sabi, rng=rng,
    )
    cell_d = _assign_roles(
        _build_bar_rhythm(bpb, style_name, is_phrase_end=True, rng=rng),
        contour_shape="cascade" if not is_sabi else "ascending",
        is_phrase_end=True, bpb=bpb, high_register=is_sabi, rng=rng,
    )
    cadence_cell = _build_cadence_cell(bpb, rng)

    seq_dir = rng.choice([-2, -1, 1, 2]) if len(scale) >= 8 else rng.choice([-1, 1])

    for k in range(n_bars):
        ch = chords[k % len(chords)]
        pos_in_8 = k % 8
        is_last_bar = (k == n_bars - 1)

        if is_last_bar and is_final_vocal:
            cell = cadence_cell
            anchor = _nearest_scale_idx(scale, prev_midi) if prev_midi is not None else max(0, base_anchor - 1)
            # Resolve the final cadence chord to a chord containing tonic if needed
            if tonic_pc not in parse_chord(ch)[1]:
                tonic_chords = [c for c in chords if tonic_pc in parse_chord(c)[1]]
                if tonic_chords:
                    ch = tonic_chords[0]
        elif is_sabi:
            if k % 2 == 0:
                cell = cell_a
                bump = {0: 0, 2: 1, 4: 2, 6: 1}.get(pos_in_8, 0)
                anchor = max(0, min(len(scale) - 1, base_anchor + bump))
            else:
                cell = cell_b
                anchor = max(0, min(len(scale) - 1, base_anchor - 1))
        else:
            if pos_in_8 in (0, 2, 6):
                cell = cell_a
                shift = seq_dir if pos_in_8 == 2 else 0
                anchor = max(0, min(len(scale) - 1, base_anchor + shift))
            elif pos_in_8 in (1, 3, 7):
                cell = cell_b
                shift = seq_dir if pos_in_8 == 3 else 0
                anchor = max(0, min(len(scale) - 1, base_anchor + shift))
            elif pos_in_8 == 4:
                cell = cell_c
                anchor = max(0, min(len(scale) - 1, base_anchor + 2))
            else:
                cell = cell_d
                anchor = max(0, min(len(scale) - 1, base_anchor + 1))

        notes, _, prev_midi, last_interval, unison_run = _realize_bar(
            cell=cell,
            chord_name=ch,
            key=key,
            scale=scale,
            tonic_pc=tonic_pc,
            anchor_idx=anchor,
            bpb=bpb,
            lo=lo,
            hi=hi,
            velocity=vel,
            prev_midi=prev_midi,
            last_interval=last_interval,
            unison_run=unison_run,
        )
        bars.append({"chord": ch, "notes": notes})

    return bars, prev_midi, last_interval, unison_run


def draft_song(
    style: Dict[str, Any],
    slug: str = "song",
    seed: Optional[int] = None,
    title: str = "",
) -> Dict[str, Any]:
    """Generate a context-aware motif-and-sequence DSL doc from a style preset."""
    rng = random.Random(_seed_for(slug, seed))
    chords: List[str] = list(style["chords"])
    sections = [dict(s) for s in style["sections"]]
    bpb = int(style.get("beats_per_bar", 4))
    lo, hi = style.get("vocal_range", [55, 79])
    scale = _scale_midis(style["key"], lo, hi)
    if not scale:
        scale = list(range(lo, hi + 1))
    tonic_pc, _ = parse_key(style["key"])
    style_name = str(style.get("name", "")).lower()

    vocal_indices = [idx for idx, s in enumerate(sections) if not _is_instrumental(str(s.get("name", "")))]
    last_vocal_idx = vocal_indices[-1] if vocal_indices else -1

    bars: List[Dict[str, Any]] = []
    prev_midi: Optional[int] = None
    last_interval = 0
    unison_run = 0
    for idx, sec in enumerate(sections):
        sec_name = str(sec.get("name", "A"))
        n_bars = int(sec.get("bars", 0))
        next_is_vocal = (
            idx + 1 < len(sections)
            and not _is_instrumental(str(sections[idx + 1].get("name", "")))
        )
        sec_bars, prev_midi, last_interval, unison_run = _build_section_bars(
            sec_name=sec_name,
            n_bars=n_bars,
            chords=chords,
            key=style["key"],
            scale=scale,
            tonic_pc=tonic_pc,
            bpb=bpb,
            lo=lo,
            hi=hi,
            style_name=style_name,
            next_is_vocal=next_is_vocal,
            is_final_vocal=(idx == last_vocal_idx),
            rng=rng,
            prev_midi=prev_midi,
            last_interval=last_interval,
            unison_run=unison_run,
        )
        bars.extend(sec_bars)

    return {
        "meta": {"title": title or slug, "style": style.get("name", "")},
        "key": style["key"],
        "bpm": style["bpm"],
        "time": f"{bpb}/4",
        "vocal_range": [lo, hi],
        "accompaniment": style.get("accompaniment", "block"),
        "sections": sections,
        "bars": bars,
    }


def write_draft(doc: Dict[str, Any], song_dir: str) -> Path:
    """Serialize a drafted DSL doc as YAML (internal keys stripped)."""
    from compose.dsl import save_song

    path = Path(song_dir) / "song.yaml"
    save_song(doc, str(path))
    return path
