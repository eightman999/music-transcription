"""JUCE ValueTree binary codec & VoiSona (.tssln) reader / writer.

VoiSona project files (.tssln) use JUCE's binary ValueTree serialization
format, with each singer track's PluginData storing a nested ValueTree
(StateInformation) as a MemoryBlock (var type 8).

Capabilities:
- Byte-exact read/write round-trip for existing .tssln projects
- Direct generation of VoiSona .tssln projects from compose DSL (song.yaml)
  with Chis-A (知声) voice config, lyrics, phonemes, tempo, and optional
  backing WAV audio track
- Updating lyrics/phonemes and audio clip paths inside an existing .tssln
"""

import struct
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Tuple

from compose.dsl import parse_key

TICKS_PER_BEAT = 960
APP_VERSION = "1.16.0.4"

# Default Chis-A (知声) voice library metadata (verified from VoiSona 1.16.0.4)
DEFAULT_VOICE = {
    "CharacterName": "Chis-A",
    "VoiceFileName": "nitech-jp_ja_JP_f008_svss.tsnvoice",
    "Language": "ja_JP",
    "VoiceVersion": "2.1.0",
    "ActiveAfterThisVersion": "1.11.0",
    "TrialOnly": False,
}

# Key tonic pitch class -> MusicXML/VoiSona circle-of-fifths value
_MAJOR_FIFTHS = {0: 0, 7: 1, 2: 2, 9: 3, 4: 4, 11: 5, 6: 6, 5: -1, 10: -2, 3: -3, 8: -4, 1: -5}
_MINOR_FIFTHS = {9: 0, 4: 1, 11: 2, 6: 3, 1: 4, 8: 5, 3: 6, 2: -1, 7: -2, 0: -3, 5: -4, 10: -5}

# Japanese kana -> VoiSona/CeVIO phoneme sequence
_KANA_PHONEMES: Dict[str, str] = {
    # Vowels & small vowels
    "あ": "a", "い": "i", "う": "u", "え": "e", "お": "o",
    "ぁ": "a", "ぃ": "i", "ぅ": "u", "ぇ": "e", "ぉ": "o",
    # K / G
    "か": "k,a", "き": "k,i", "く": "k,u", "け": "k,e", "こ": "k,o",
    "が": "g,a", "ぎ": "g,i", "ぐ": "g,u", "げ": "g,e", "ご": "g,o",
    # S / Z
    "さ": "s,a", "し": "sh,i", "す": "s,u", "せ": "s,e", "そ": "s,o",
    "ざ": "z,a", "じ": "j,i", "ず": "z,u", "ぜ": "z,e", "ぞ": "z,o",
    # T / D
    "た": "t,a", "ち": "ch,i", "つ": "ts,u", "て": "t,e", "と": "t,o",
    "だ": "d,a", "ぢ": "j,i", "づ": "z,u", "で": "d,e", "ど": "d,o",
    # N
    "な": "n,a", "に": "n,i", "ぬ": "n,u", "ね": "n,e", "の": "n,o",
    # H / B / P
    "は": "h,a", "ひ": "h,i", "ふ": "f,u", "へ": "h,e", "ほ": "h,o",
    "ば": "b,a", "び": "b,i", "ぶ": "b,u", "べ": "b,e", "ぼ": "b,o",
    "ぱ": "p,a", "ぴ": "p,i", "ぷ": "p,u", "ぺ": "p,e", "ぽ": "p,o",
    # M / Y / R / W / N
    "ま": "m,a", "み": "m,i", "む": "m,u", "め": "m,e", "も": "m,o",
    "や": "y,a", "ゆ": "y,u", "よ": "y,o",
    "ら": "r,a", "り": "r,i", "る": "r,u", "れ": "r,e", "ろ": "r,o",
    "わ": "w,a", "を": "o", "ん": "N", "っ": "cl",
    # Yoon (digraphs)
    "きゃ": "ky,a", "きゅ": "ky,u", "きょ": "ky,o",
    "ぎゃ": "gy,a", "ぎゅ": "gy,u", "ぎょ": "gy,o",
    "しゃ": "sh,a", "しゅ": "sh,u", "しょ": "sh,o", "しぇ": "sh,e",
    "じゃ": "j,a", "じゅ": "j,u", "じょ": "j,o", "じぇ": "j,e",
    "ちゃ": "ch,a", "ちゅ": "ch,u", "ちょ": "ch,o", "ちぇ": "ch,e",
    "にゃ": "ny,a", "にゅ": "ny,u", "にょ": "ny,o",
    "ひゃ": "hy,a", "ひゅ": "hy,u", "ひょ": "hy,o",
    "びゃ": "by,a", "びゅ": "by,u", "びょ": "by,o",
    "ぴゃ": "py,a", "ぴゅ": "py,u", "ぴょ": "py,o",
    "みゃ": "my,a", "みゅ": "my,u", "みょ": "my,o",
    "りゃ": "ry,a", "りゅ": "ry,u", "りょ": "ry,o",
    "ふぁ": "f,a", "ふぃ": "f,i", "ふぇ": "f,e", "ふぉ": "f,o",
    "てぃ": "t,i", "でぃ": "d,i", "うぃ": "w,i", "うぇ": "w,e", "うぉ": "w,o",
    "ゔ": "v,u", "ゔぁ": "v,a", "ゔぃ": "v,i", "ゔぇ": "v,e", "ゔぉ": "v,o",
}


def _katakana_to_hiragana(text: str) -> str:
    out = []
    for ch in text:
        code = ord(ch)
        if 0x30A1 <= code <= 0x30F6:
            out.append(chr(code - 0x60))
        else:
            out.append(ch)
    return "".join(out)


def lyric_to_phoneme(lyric: str, prev_phoneme: str = "a") -> str:
    """Convert a Japanese kana lyric (or vowel continuation) to VoiSona phonemes."""
    s = lyric.strip()
    if not s:
        return "a"
    # VoiSona explicit vowel continuation syntax: "-a", "-i", "-u", "-e", "-o"
    if len(s) == 2 and s[0] == "-" and s[1] in "aiueo":
        return s[1]
    if s in ("ー", "-"):
        # Sustain previous vowel
        parts = [p for p in prev_phoneme.split(",") if p in ("a", "i", "u", "e", "o", "N")]
        return parts[-1] if parts else "a"

    hira = _katakana_to_hiragana(s)
    if hira in _KANA_PHONEMES:
        return _KANA_PHONEMES[hira]

    # Multi-mora tokenization (greedy 2-char then 1-char)
    tokens: List[str] = []
    i = 0
    while i < len(hira):
        if i + 1 < len(hira) and hira[i : i + 2] in _KANA_PHONEMES:
            tokens.append(_KANA_PHONEMES[hira[i : i + 2]])
            i += 2
        elif hira[i] in _KANA_PHONEMES:
            tokens.append(_KANA_PHONEMES[hira[i]])
            i += 1
        else:
            i += 1
    return ",".join(tokens) if tokens else "a"


# ---- JUCE ValueTree binary codec -----------------------------------------

class _StreamReader:
    def __init__(self, data: bytes):
        self.data = data
        self.pos = 0

    def read_bytes(self, n: int) -> bytes:
        b = self.data[self.pos : self.pos + n]
        if len(b) != n:
            raise EOFError(f"Expected {n} bytes at {self.pos}, got {len(b)}")
        self.pos += n
        return b

    def read_cstring(self) -> str:
        end = self.data.index(0, self.pos)
        s = self.data[self.pos : end].decode("utf-8", errors="replace")
        self.pos = end + 1
        return s

    def read_compressed_int(self) -> int:
        num_bytes = self.read_bytes(1)[0]
        if num_bytes == 0:
            return 0
        raw = self.read_bytes(num_bytes)
        val = 0
        for i, b in enumerate(raw):
            val |= b << (8 * i)
        return val

    def read_var(self) -> Any:
        size = self.read_compressed_int()
        if size == 0:
            return None
        payload = self.read_bytes(size)
        vtype = payload[0]
        body = payload[1:]
        if vtype == 1:
            return struct.unpack("<i", body[:4])[0]
        if vtype == 2:
            return True
        if vtype == 3:
            return False
        if vtype == 4:
            return struct.unpack("<d", body[:8])[0]
        if vtype == 5:
            return body.rstrip(b"\x00").decode("utf-8", errors="replace")
        if vtype == 6:
            return ("int64", struct.unpack("<q", body[:8])[0])
        if vtype == 7:
            return ("binary", body)
        return (f"type_{vtype}", body)

    def read_value_tree(self) -> Dict[str, Any]:
        tag = self.read_cstring()
        num_props = self.read_compressed_int()
        props: Dict[str, Any] = {}
        for _ in range(num_props):
            k = self.read_cstring()
            props[k] = self.read_var()
        num_children = self.read_compressed_int()
        children = [self.read_value_tree() for _ in range(num_children)]
        return {"tag": tag, "props": props, "children": children}


def _write_compressed_int(n: int) -> bytes:
    if n == 0:
        return b"\x00"
    out = bytearray()
    while n > 0:
        out.append(n & 0xFF)
        n >>= 8
    return bytes([len(out)]) + bytes(out)


def _write_var(val: Any) -> bytes:
    if val is None:
        return b"\x00"
    if isinstance(val, bool):
        payload = b"\x02" if val else b"\x03"
    elif isinstance(val, int):
        if -2147483648 <= val <= 2147483647:
            payload = b"\x01" + struct.pack("<i", val)
        else:
            payload = b"\x06" + struct.pack("<q", val)
    elif isinstance(val, float):
        payload = b"\x04" + struct.pack("<d", val)
    elif isinstance(val, str):
        payload = b"\x05" + val.encode("utf-8") + b"\x00"
    elif isinstance(val, tuple) and val[0] == "int64":
        payload = b"\x06" + struct.pack("<q", val[1])
    elif isinstance(val, tuple) and val[0] == "binary":
        payload = b"\x07" + val[1]
    elif isinstance(val, tuple) and val[0].startswith("type_"):
        vtype = int(val[0].split("_")[1])
        payload = bytes([vtype]) + val[1]
    else:
        raise TypeError(f"Unsupported JUCE var: {type(val)} {val!r}")
    return _write_compressed_int(len(payload)) + payload


def read_valuetree(data: bytes) -> Dict[str, Any]:
    """Decode JUCE binary ValueTree bytes into a nested dict."""
    return _StreamReader(data).read_value_tree()


def write_valuetree(node: Dict[str, Any]) -> bytes:
    """Encode a nested ValueTree dict into JUCE binary bytes."""
    out = bytearray()
    out += node["tag"].encode("utf-8") + b"\x00"
    props = node.get("props", {})
    out += _write_compressed_int(len(props))
    for k, v in props.items():
        out += k.encode("utf-8") + b"\x00"
        out += _write_var(v)
    children = node.get("children", [])
    out += _write_compressed_int(len(children))
    for c in children:
        out += write_valuetree(c)
    return bytes(out)


def load_tssln(path: str) -> Dict[str, Any]:
    return read_valuetree(Path(path).read_bytes())


def save_tssln(tree: Dict[str, Any], path: str) -> str:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(write_valuetree(tree))
    return str(p)


def iter_nodes(node: Dict[str, Any], tag: str) -> Iterable[Dict[str, Any]]:
    if node.get("tag") == tag:
        yield node
    for c in node.get("children", []):
        yield from iter_nodes(c, tag)


def get_singer_state(track: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """Decode a singer track's embedded StateInformation ValueTree."""
    pd = track.get("props", {}).get("PluginData")
    if isinstance(pd, tuple) and pd[0] == "type_8":
        return read_valuetree(pd[1])
    return None


def set_singer_state(track: Dict[str, Any], state: Dict[str, Any]) -> None:
    """Re-encode a singer track's embedded StateInformation ValueTree."""
    track["props"]["PluginData"] = ("type_8", write_valuetree(state))


def update_singer_lyrics(
    tree: Dict[str, Any],
    lyric_updates: Dict[int, str],
    track_index: int = 0,
    phoneme_overrides: Optional[Dict[int, str]] = None,
) -> int:
    """Update Lyric / Phoneme properties by note index on a singer track.

    Clears `DoReMi` on updated notes so VoiSona sings the new Japanese lyrics.
    Returns the number of notes updated.
    """
    singer_tracks = [t for t in iter_nodes(tree, "Track") if t["props"].get("Type") == 0]
    if track_index >= len(singer_tracks):
        raise IndexError(f"singer track {track_index} not found")
    track = singer_tracks[track_index]
    state = get_singer_state(track)
    if state is None:
        raise ValueError("singer track has no StateInformation PluginData")

    notes = list(iter_nodes(state, "Note"))
    overrides = phoneme_overrides or {}
    updated = 0
    prev_ph = "a"

    for idx, n in enumerate(notes):
        pr = n["props"]
        if idx in lyric_updates:
            lyr = lyric_updates[idx]
            ph = overrides.get(idx) or lyric_to_phoneme(lyr, prev_phoneme=prev_ph)
            pr["Lyric"] = lyr
            pr["Syllabic"] = 3
            pr["NoteLanguage"] = 1
            pr["AnalyzedNoteLanguage"] = 1
            pr["Phoneme"] = ph
            pr["DefaultPhoneme"] = ph
            pr["PastAnalyzedPhoneme"] = ph
            pr.pop("DoReMi", None)
            prev_ph = ph
            updated += 1
        else:
            prev_ph = str(pr.get("Phoneme") or prev_ph)

    set_singer_state(track, state)
    return updated


def close_micro_gaps(
    tree: Dict[str, Any],
    max_gap: int = 160,
    track_index: int = 0,
    note_indices: Optional[Iterable[int]] = None,
) -> int:
    """Extend note durations to eliminate tiny inter-note gaps (0 < gap <= max_gap).

    MIDI-imported projects often have 120-160 tick gate-time gaps between
    adjacent notes inside a phrase, causing unwanted glottal stops in VoiSona.
    Phrase rests (> max_gap) and notes with Breath=True are preserved.
    """
    singer_tracks = [t for t in iter_nodes(tree, "Track") if t["props"].get("Type") == 0]
    if track_index >= len(singer_tracks):
        raise IndexError(f"singer track {track_index} not found")
    track = singer_tracks[track_index]
    state = get_singer_state(track)
    if state is None:
        raise ValueError("singer track has no StateInformation PluginData")

    notes = list(iter_nodes(state, "Note"))
    allowed = set(note_indices) if note_indices is not None else None
    closed = 0

    for idx in range(len(notes) - 1):
        if allowed is not None and idx not in allowed:
            continue
        pr = notes[idx]["props"]
        if pr.get("Breath"):
            continue
        clk = int(pr.get("Clock", 0))
        dur = int(pr.get("Duration", 0))
        nxt_clk = int(notes[idx + 1]["props"].get("Clock", 0))
        gap = nxt_clk - (clk + dur)
        if 0 < gap <= max_gap:
            pr["Duration"] = dur + gap
            closed += 1

    set_singer_state(track, state)
    return closed


def apply_slurs(
    tree: Dict[str, Any],
    ranges: Iterable[Tuple[int, int]],
    track_index: int = 0,
) -> int:
    """Set SlurStart / SlurStop on each (start_idx, end_idx) note range.

    Clears conflicting SlurStart/SlurStop flags inside each touched range so
    VoiSona treats each span cleanly.
    """
    singer_tracks = [t for t in iter_nodes(tree, "Track") if t["props"].get("Type") == 0]
    if track_index >= len(singer_tracks):
        raise IndexError(f"singer track {track_index} not found")
    track = singer_tracks[track_index]
    state = get_singer_state(track)
    if state is None:
        raise ValueError("singer track has no StateInformation PluginData")

    notes = list(iter_nodes(state, "Note"))
    applied = 0

    for start_idx, end_idx in ranges:
        if start_idx < 0 or end_idx >= len(notes) or end_idx <= start_idx:
            raise IndexError(f"invalid slur range ({start_idx}, {end_idx}) for {len(notes)} notes")
        for i in range(start_idx, end_idx + 1):
            notes[i]["props"].pop("SlurStart", None)
            notes[i]["props"].pop("SlurStop", None)
        notes[start_idx]["props"]["SlurStart"] = True
        notes[end_idx]["props"]["SlurStop"] = True
        applied += 1

    set_singer_state(track, state)
    return applied


def remap_audio_paths(tree: Dict[str, Any], path_map: Dict[str, str]) -> int:
    """Remap AudioEvent Path properties by filename or exact path match."""
    count = 0
    for ev in iter_nodes(tree, "AudioEvent"):
        orig = str(ev["props"].get("Path", ""))
        name = Path(orig).name
        if orig in path_map:
            ev["props"]["Path"] = path_map[orig]
            count += 1
        elif name in path_map:
            ev["props"]["Path"] = path_map[name]
            count += 1
    return count


# ---- Compose DSL -> VoiSona .tssln builder -------------------------------

def _parse_time_sig(time_str: str) -> Tuple[int, int]:
    parts = str(time_str or "4/4").split("/")
    if len(parts) == 2:
        return int(parts[0]), int(parts[1])
    return 4, 4


def _key_fifths_mode(key_str: str) -> Tuple[int, int]:
    tonic_pc, mode = parse_key(key_str)
    if mode == "minor":
        return _MINOR_FIFTHS.get(tonic_pc, 0), 1
    return _MAJOR_FIFTHS.get(tonic_pc, 0), 0


def dsl_to_tssln(
    doc: Dict[str, Any],
    backing_wav: Optional[str] = None,
    singer_name: str = "Vocal",
    voice: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Build a complete VoiSona .tssln ValueTree from a validated compose DSL."""
    bpm = float(doc["bpm"])
    bpb = float(doc["_beats_per_bar"])
    beats_num, beats_den = _parse_time_sig(doc.get("time", "4/4"))
    fifths, mode = _key_fifths_mode(doc["key"])
    voice_props = dict(DEFAULT_VOICE)
    if voice:
        voice_props.update(voice)

    score_children: List[Dict[str, Any]] = [
        {"tag": "Key", "props": {"Clock": 0, "Fifths": fifths, "Mode": mode}, "children": []},
        {"tag": "Dynamics", "props": {"Clock": 0, "Value": 5}, "children": []},
    ]

    prev_ph = "a"
    for bar_idx, bar in enumerate(doc["bars"]):
        bar_clock = bar_idx * bpb * TICKS_PER_BEAT
        pos_beats = 0.0
        for item in bar["notes"]:
            dur_beats = float(item["_beats"])
            midi = item["_midi"]
            if midi is not None:
                clock = int(round(bar_clock + pos_beats * TICKS_PER_BEAT))
                duration = max(60, int(round(dur_beats * TICKS_PER_BEAT)))
                lyric = (item.get("lyric") or "").strip() or "ら"
                ph = lyric_to_phoneme(lyric, prev_phoneme=prev_ph)
                prev_ph = ph
                note_props: Dict[str, Any] = {
                    "Clock": clock,
                    "Duration": duration,
                    "PitchStep": int(midi % 12),
                    "PitchOctave": int(midi // 12 - 1),
                    "Lyric": lyric,
                    "Syllabic": 3,
                    "NoteLanguage": 1,
                    "Phoneme": ph,
                    "AnalyzedNoteLanguage": 1,
                    "DefaultPhoneme": ph,
                    "PastAnalyzedPhoneme": ph,
                }
                slur_spec = item.get("slur")
                if (
                    item.get("_slur_start")
                    or (isinstance(slur_spec, str) and slur_spec.strip().lower() in ("start", "both"))
                    or slur_spec is True
                ):
                    note_props["SlurStart"] = True
                if (
                    item.get("_slur_stop")
                    or (isinstance(slur_spec, str) and slur_spec.strip().lower() in ("stop", "both"))
                ):
                    note_props["SlurStop"] = True
                score_children.append({
                    "tag": "Note",
                    "props": note_props,
                    "children": [],
                })
            pos_beats += dur_beats

    state_info = {
        "tag": "StateInformation",
        "props": {"VersionOfAppFileSaved": APP_VERSION},
        "children": [
            {"tag": "SongEditor", "props": {"EditorWidth": 1728, "EditorHeight": 400}, "children": []},
            {"tag": "ControlPanelStatus", "props": {
                "Quantization": 8, "RecordNote": True, "RecordTempo": True, "EditTool": 2,
            }, "children": []},
            {"tag": "AdjustToolBarStatus", "props": {"MainPanel": -1, "SubPanel": 3}, "children": []},
            {"tag": "MainPanelStatus", "props": {
                "ScaleX_V2": 3.5, "ScaleY": 0.5, "ScrollX": 0.0, "ScrollY": 0.0,
            }, "children": []},
            {"tag": "PanelControllerStatus", "props": {
                "TempoPanel": True, "BeatPanel": False, "KeyPanel": True,
                "DynamicsPanel": True, "GlobalParamPanel": False,
                "LyricPanel": False, "PropertyPanel": False,
            }, "children": []},
            {
                "tag": "VoiceInformation",
                "props": voice_props,
                "children": [
                    {"tag": "NeuralVocoderList", "props": {}, "children": []},
                    {"tag": "EmotionList", "props": {}, "children": [
                        {"tag": "Emotion", "props": {"Label": "Normal", "Ratio": 1.0}, "children": []},
                    ]},
                ],
            },
            {"tag": "GlobalParameters", "props": {
                "GlobalTune": 0.0, "GlobalVibAmp": 1.0, "GlobalVibFrq": 1.0,
                "GlobalAlpha": 0.0, "GlobalHusky": 0.0,
            }, "children": []},
            {
                "tag": "Song",
                "props": {},
                "children": [
                    {"tag": "Tempo", "props": {}, "children": [
                        {"tag": "Sound", "props": {"Clock": 0, "Tempo": bpm}, "children": []},
                    ]},
                    {"tag": "Beat", "props": {}, "children": [
                        {"tag": "Time", "props": {"Clock": 0, "Beats": beats_num, "BeatType": beats_den}, "children": []},
                    ]},
                    {"tag": "Score", "props": {}, "children": score_children},
                ],
            },
            {"tag": "Parameter", "props": {"VocoderLogF0": 0.0}, "children": []},
            {"tag": "SignerConfig", "props": {}, "children": []},
        ],
    }

    tracks: List[Dict[str, Any]] = [
        {
            "tag": "Track",
            "props": {
                "Type": 0,
                "Name": singer_name,
                "State": 0,
                "Volume": 0.0,
                "Pan": 0.0,
                "PluginData": ("type_8", write_valuetree(state_info)),
            },
            "children": [],
        }
    ]

    if backing_wav:
        tracks.append({
            "tag": "Track",
            "props": {
                "Type": 2,
                "Name": "Backing",
                "State": 0,
                "Volume": -3.0,
                "Pan": 0.0,
            },
            "children": [
                {"tag": "AudioEvent", "props": {"Path": str(backing_wav), "Offset": 0.0}, "children": []},
            ],
        })

    return {
        "tag": "TSSolution",
        "props": {"VersionOfAppFileSaved": APP_VERSION},
        "children": [
            {"tag": "PlayControl", "props": {
                "Loop": False, "LoopStart": 0.0, "LoopEnd": 0.0, "PlayPosition": 0.0,
            }, "children": []},
            {"tag": "Tracks", "props": {}, "children": tracks},
            {"tag": "GUIStatus", "props": {"ScaleX": 3.5, "ScaleY": 0.8, "GridMode": 1}, "children": []},
        ],
    }


def write_dsl_tssln(
    doc: Dict[str, Any],
    out_path: str,
    backing_wav: Optional[str] = None,
) -> str:
    """Compile a validated compose DSL directly into a VoiSona .tssln file."""
    rel_backing = None
    if backing_wav:
        p = Path(backing_wav)
        if p.parent.resolve() == Path(out_path).parent.resolve():
            rel_backing = p.name
        else:
            rel_backing = str(p.resolve())
    tree = dsl_to_tssln(doc, backing_wav=rel_backing)
    return save_tssln(tree, out_path)


# ---- VoiSona .tssln -> MusicXML (for NEUTRINO / MuseScore / OpenUtau) ----

_STEP_ALTER = [
    ("C", 0), ("C", 1), ("D", 0), ("E", -1), ("E", 0), ("F", 0),
    ("F", 1), ("G", 0), ("A", -1), ("A", 0), ("B", -1), ("B", 0),
]

_DYN_TAG = {
    1: "ppp", 2: "pp", 3: "p", 4: "mp", 5: "mf", 6: "f", 7: "ff", 8: "fff",
}

_SMALL_YOON = set("ゃゅょぁぃぅぇぉャュョァィゥェォ")


def _split_morae(text: str) -> List[str]:
    """Split Japanese kana string into morae (e.g. 'ひと' -> ['ひ', 'と'], 'きょう' -> ['きょ', 'う'])."""
    hira = _katakana_to_hiragana(text.strip())
    if not hira:
        return []
    morae: List[str] = []
    for ch in hira:
        if ch in _SMALL_YOON and morae and ch not in "ぁぃぅぇぉ":
            morae[-1] += ch
        else:
            morae.append(ch)
    return morae


def _dur_to_type(dur: int, divisions: int = TICKS_PER_BEAT) -> str:
    ratio = dur / float(divisions)
    if ratio >= 3.5:
        return "whole"
    if ratio >= 1.5:
        return "half"
    if ratio >= 0.75:
        return "quarter"
    if ratio >= 0.375:
        return "eighth"
    if ratio >= 0.1875:
        return "16th"
    return "32nd"


def tssln_to_musicxml(
    tree: Dict[str, Any],
    out_path: str,
    track_index: int = 0,
    transpose: int = 0,
    split_multi_mora: bool = True,
) -> str:
    """Export a singer track from a VoiSona .tssln tree to NEUTRINO-ready MusicXML.

    Preserves tempo map, key signature, time signature, slurs, dynamics, and
    barline ties at exact 960 divisions per quarter note.
    """
    import xml.etree.ElementTree as ET

    singer_tracks = [t for t in iter_nodes(tree, "Track") if t["props"].get("Type") == 0]
    if track_index >= len(singer_tracks):
        raise IndexError(f"singer track {track_index} not found")
    state = get_singer_state(singer_tracks[track_index])
    if state is None:
        raise ValueError("singer track has no StateInformation PluginData")

    # Time signature (default 4/4)
    times = list(iter_nodes(state, "Time"))
    beats = int(times[0]["props"].get("Beats", 4)) if times else 4
    beat_type = int(times[0]["props"].get("BeatType", 4)) if times else 4
    bar_ticks = int(beats * TICKS_PER_BEAT * (4 / beat_type))

    # Key signature
    keys = list(iter_nodes(state, "Key"))
    fifths = int(keys[0]["props"].get("Fifths", 0)) if keys else 0
    mode = "minor" if (keys and int(keys[0]["props"].get("Mode", 0)) == 1) else "major"

    # Tempo events (sorted by Clock)
    tempo_parent = next(iter_nodes(state, "Tempo"), None)
    tempo_events: List[Tuple[int, float]] = []
    if tempo_parent:
        for child in tempo_parent["children"]:
            if "Tempo" in child["props"]:
                tempo_events.append((int(child["props"].get("Clock", 0)), float(child["props"]["Tempo"])))
    if not tempo_events:
        tempo_events = [(0, 120.0)]
    tempo_events.sort(key=lambda x: x[0])

    # Dynamics events
    dyn_events = sorted(
        (int(d["props"].get("Clock", 0)), int(d["props"].get("Value", 5)))
        for d in iter_nodes(state, "Dynamics")
    )

    # Extract notes and optionally split multi-mora notes (e.g. 'ひと' -> 'ひ'+'と')
    raw_notes = list(iter_nodes(state, "Note"))
    events: List[Dict[str, Any]] = []
    for n in raw_notes:
        p = n["props"]
        clk = int(p["Clock"])
        dur = int(p["Duration"])
        midi = (int(p["PitchOctave"]) + 1) * 12 + int(p["PitchStep"]) + transpose
        lyr = str(p.get("Lyric") or "ら").strip()
        ph = str(p.get("Phoneme") or "")
        # Particle 'へ' with phoneme 'e' -> 'え' for literal-kana engines like NEUTRINO
        if lyr == "へ" and ph == "e":
            lyr = "え"
        slur_s = bool(p.get("SlurStart"))
        slur_e = bool(p.get("SlurStop"))

        if split_multi_mora and lyr not in ("ー", "-") and len(_split_morae(lyr)) > 1:
            parts = _split_morae(lyr)
            sub_dur = dur // len(parts)
            rem = dur - sub_dur * len(parts)
            cur = clk
            for j, part in enumerate(parts):
                d_j = sub_dur + (rem if j == len(parts) - 1 else 0)
                events.append({
                    "clock": cur,
                    "duration": d_j,
                    "midi": midi,
                    "lyric": part,
                    "slur_start": slur_s if j == 0 else False,
                    "slur_stop": slur_e if j == len(parts) - 1 else False,
                })
                cur += d_j
        else:
            events.append({
                "clock": clk,
                "duration": dur,
                "midi": midi,
                "lyric": lyr,
                "slur_start": slur_s,
                "slur_stop": slur_e,
            })
    events.sort(key=lambda e: e["clock"])

    # Determine total number of measures (cover all notes + 1 trailing bar)
    last_tick = max((e["clock"] + e["duration"] for e in events), default=bar_ticks)
    num_bars = (last_tick + bar_ticks - 1) // bar_ticks + 1

    # Build MusicXML DOM
    score = ET.Element("score-partwise", version="3.1")
    part_list = ET.SubElement(score, "part-list")
    sp = ET.SubElement(part_list, "score-part", id="P1")
    ET.SubElement(sp, "part-name").text = "Vocal"
    part = ET.SubElement(score, "part", id="P1")

    # Map tempo & dynamics to the earliest bar/tick where they occur
    tempo_idx = 0
    dyn_idx = 0

    def _emit_direction(measure_el, tempo_val=None, dyn_val=None):
        direction = ET.SubElement(measure_el, "direction", placement="above")
        if dyn_val is not None and dyn_val in _DYN_TAG:
            dt = ET.SubElement(direction, "direction-type")
            dyn_el = ET.SubElement(dt, "dynamics")
            ET.SubElement(dyn_el, _DYN_TAG[dyn_val])
        if tempo_val is not None:
            ET.SubElement(direction, "sound", tempo=f"{tempo_val:.2f}")

    def _emit_rest(measure_el, dur: int):
        if dur <= 0:
            return
        n_el = ET.SubElement(measure_el, "note")
        ET.SubElement(n_el, "rest")
        ET.SubElement(n_el, "duration").text = str(dur)
        ET.SubElement(n_el, "type").text = _dur_to_type(dur)

    def _emit_note(measure_el, ev: Dict[str, Any], dur: int, tie_start: bool, tie_stop: bool):
        n_el = ET.SubElement(measure_el, "note")
        pitch_el = ET.SubElement(n_el, "pitch")
        step, alter = _STEP_ALTER[ev["midi"] % 12]
        octave = ev["midi"] // 12 - 1
        ET.SubElement(pitch_el, "step").text = step
        if alter != 0:
            ET.SubElement(pitch_el, "alter").text = str(alter)
        ET.SubElement(pitch_el, "octave").text = str(octave)
        ET.SubElement(n_el, "duration").text = str(dur)
        if tie_stop:
            ET.SubElement(n_el, "tie", type="stop")
        if tie_start:
            ET.SubElement(n_el, "tie", type="start")
        ET.SubElement(n_el, "type").text = _dur_to_type(dur)

        notations_needed = tie_start or tie_stop or (ev["slur_start"] and not tie_stop) or (ev["slur_stop"] and not tie_start)
        if notations_needed:
            not_el = ET.SubElement(n_el, "notations")
            if tie_stop:
                ET.SubElement(not_el, "tied", type="stop")
            if tie_start:
                ET.SubElement(not_el, "tied", type="start")
            if ev["slur_start"] and not tie_stop:
                ET.SubElement(not_el, "slur", type="start", number="1")
            if ev["slur_stop"] and not tie_start:
                ET.SubElement(not_el, "slur", type="stop", number="1")

        if not tie_stop:
            lyr_el = ET.SubElement(n_el, "lyric", number="1")
            ET.SubElement(lyr_el, "syllabic").text = "single"
            ET.SubElement(lyr_el, "text").text = ev["lyric"]

    # Slice events per measure
    ev_idx = 0
    carry_ev: Optional[Dict[str, Any]] = None
    carry_rem = 0

    for b in range(num_bars):
        bar_start = b * bar_ticks
        bar_end = bar_start + bar_ticks
        m_el = ET.SubElement(part, "measure", number=str(b + 1))

        if b == 0:
            attr = ET.SubElement(m_el, "attributes")
            ET.SubElement(attr, "divisions").text = str(TICKS_PER_BEAT)
            k_el = ET.SubElement(attr, "key")
            ET.SubElement(k_el, "fifths").text = str(fifths)
            ET.SubElement(k_el, "mode").text = mode
            t_el = ET.SubElement(attr, "time")
            ET.SubElement(t_el, "beats").text = str(beats)
            ET.SubElement(t_el, "beat-type").text = str(beat_type)
            c_el = ET.SubElement(attr, "clef")
            ET.SubElement(c_el, "sign").text = "G"
            ET.SubElement(c_el, "line").text = "2"

        cursor = bar_start

        def _flush_directions(up_to_tick: int):
            nonlocal tempo_idx, dyn_idx
            while tempo_idx < len(tempo_events) and tempo_events[tempo_idx][0] <= up_to_tick + 30:
                _emit_direction(m_el, tempo_val=tempo_events[tempo_idx][1])
                tempo_idx += 1
            while dyn_idx < len(dyn_events) and dyn_events[dyn_idx][0] <= up_to_tick + 30:
                _emit_direction(m_el, dyn_val=dyn_events[dyn_idx][1])
                dyn_idx += 1

        _flush_directions(cursor)

        # Handle note tied across barline from previous measure
        if carry_ev is not None and carry_rem > 0:
            take = min(carry_rem, bar_end - cursor)
            still_more = carry_rem > take
            _emit_note(m_el, carry_ev, take, tie_start=still_more, tie_stop=True)
            cursor += take
            carry_rem -= take
            if not still_more:
                carry_ev = None

        while cursor < bar_end:
            if ev_idx >= len(events) or events[ev_idx]["clock"] >= bar_end:
                # Check if a tempo change occurs mid-rest inside this measure
                next_split = bar_end
                if tempo_idx < len(tempo_events) and cursor < tempo_events[tempo_idx][0] < bar_end:
                    next_split = tempo_events[tempo_idx][0]
                _emit_rest(m_el, next_split - cursor)
                cursor = next_split
                _flush_directions(cursor)
                continue

            ev = events[ev_idx]
            if ev["clock"] > cursor:
                gap_end = min(ev["clock"], bar_end)
                if tempo_idx < len(tempo_events) and cursor < tempo_events[tempo_idx][0] < gap_end:
                    gap_end = tempo_events[tempo_idx][0]
                _emit_rest(m_el, gap_end - cursor)
                cursor = gap_end
                _flush_directions(cursor)
                continue

            # Emit note starting at cursor (clamp if slight overlap)
            ev_idx += 1
            _flush_directions(cursor)
            avail = bar_end - cursor
            dur = ev["duration"]
            if dur <= avail:
                _emit_note(m_el, ev, dur, tie_start=False, tie_stop=False)
                cursor += dur
            else:
                _emit_note(m_el, ev, avail, tie_start=True, tie_stop=False)
                carry_ev = ev
                carry_rem = dur - avail
                cursor = bar_end

    ET.indent(score, space="  ")
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    xml_bytes = b'<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(score, encoding="utf-8")
    out.write_bytes(xml_bytes)
    return str(out)
