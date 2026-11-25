"""Multi-track MIDI in real time for detections with several instruments (stage 12a)."""

from typing import Any, Dict, List, Optional, Sequence

MIN_LEN = 0.03  # seconds


def write_tracks_midi(notes: Sequence[Dict[str, Any]], path, velocities: Optional[Sequence[int]] = None) -> List[Dict[str, Any]]:
    """One instrument per (program, is_drum), more notes first then lower program. Note times are in seconds (tempo 120).
    Velocity = velocities[i] when given, else the note's "velocity"; clipped to 1..127. Returns one dict per track."""
    import pretty_midi

    groups: Dict[Any, List[int]] = {}
    for i, n in enumerate(notes):
        groups.setdefault((int(n.get("program", 0)), bool(n.get("is_drum", False))), []).append(i)
    order = sorted(groups, key=lambda key: (-len(groups[key]), key[0], key[1]))
    pm = pretty_midi.PrettyMIDI(initial_tempo=120, resolution=960)
    tracks = []
    for program, is_drum in order:
        idx = groups[(program, is_drum)]
        name = next((notes[i]["instrument"] for i in idx if notes[i].get("instrument")), None) or f"Program {program}"
        inst = pretty_midi.Instrument(program=0 if is_drum else min(program, 127), is_drum=is_drum, name=str(name))
        vels = []
        for i in idx:
            n = notes[i]
            v = int(velocities[i]) if velocities is not None else int(n["velocity"])
            v = min(127, max(1, v))
            vels.append(v)
            on = float(n["onset"])
            inst.notes.append(pretty_midi.Note(velocity=v, pitch=int(n["pitch"]), start=on, end=max(float(n["offset"]), on + MIN_LEN)))
        pm.instruments.append(inst)
        vels.sort()
        m = len(vels)
        med = float(vels[m // 2]) if m % 2 else 0.5 * (vels[m // 2 - 1] + vels[m // 2])
        tracks.append({"program": program, "is_drum": is_drum, "name": str(name), "notes": len(idx), "velocity_median": med})
    pm.write(str(path))
    return tracks
