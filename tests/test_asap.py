import json, os, sys, random
from pathlib import Path
import pytest, pretty_midi
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
from fetch_asap_subset import select_rows, select_folders, warp_and_match

CACHE = Path(__file__).parent.parent / "data/_downloads/asap"


def mk(i, comp="A", **kw):
    r = {"composer": comp, "folder": f"{comp}/p{i}", "midi_performance": f"{comp}/{i}.mid", "maestro_midi_performance": f"{{maestro}}/m{i}.midi",
         "start": "", "end": ""}
    r.update(kw)
    return r

M = [{"midi_filename": f"m{i}.midi", "split": "test", "duration": "200"} for i in range(10)]
A = {f"{c}/{i}.mid": {"score_and_performance_aligned": True, "perf_time_signatures": {"0": 1}, "perf_key_signatures": {"0": 1}}
     for i in range(10) for c in "ABCDEFG"}


def sel(rows, maestro=M, ann=A, n=5):
    return [r["midi_performance"] for r in select_rows(rows, maestro, ann, n)]


def test_each_condition_excludes():
    assert sel([mk(0)]) == ["A/0.mid"]
    assert sel([mk(0, start="1")]) == [] and sel([mk(0, end="1")]) == []
    assert sel([mk(0)], [dict(M[0], split="train")]) == []
    assert sel([mk(0)], [dict(M[0], duration="89")]) == [] and sel([mk(0)], [dict(M[0], duration="421")]) == []
    a = dict(A); a["A/0.mid"] = dict(A["A/0.mid"], score_and_performance_aligned=False)
    assert sel([mk(0)], ann=a) == []
    a["A/0.mid"] = dict(A["A/0.mid"], perf_time_signatures={"0": 1, "5": 2})
    assert sel([mk(0)], ann=a) == []
    a["A/0.mid"] = dict(A["A/0.mid"], perf_key_signatures={})
    assert sel([mk(0)], ann=a) == []
    assert sel([mk(0)], ann={}) == []


def test_order_composer_and_n():
    rows = [mk(3, "B"), mk(1, "A"), mk(2, "A"), mk(4, "C"), mk(5, "D")]
    assert sel(rows) == ["A/1.mid", "B/3.mid", "C/4.mid", "D/5.mid"]
    assert sel(rows, n=2) == ["A/1.mid", "B/3.mid"]


def test_warp_and_match():
    random.seed(1)
    pm = pretty_midi.PrettyMIDI()
    for prog, base in ((0, 72), (0, 48)):
        inst = pretty_midi.Instrument(prog)
        for k in range(4):
            inst.notes.append(pretty_midi.Note(80, base + k, 0.5 * k, 0.5 * k + 0.4))
        pm.instruments.append(inst)
    sbeats = [0.5 * k for k in range(4)]
    pbeats = [0.65 * k for k in range(4)]
    # performance: slower, jitter; drop (hand 2, k=2); add extra wrong note
    perf, truth = [], {}
    for h, base in ((1, 72), (2, 48)):
        for k in range(4):
            if (h, k) == (2, 2):
                continue
            on = 0.65 * k + random.uniform(-0.02, 0.02)
            perf.append({"pitch": base + k, "onset": on, "offset": on + 0.5, "velocity": 80})
            truth[base + k] = (h, k)
    perf.append({"pitch": 100, "onset": 1.0, "offset": 1.3, "velocity": 80})
    perf.sort(key=lambda n: (n["onset"], n["pitch"]))
    hand, beat = warp_and_match(pm, perf, sbeats, pbeats)
    for n, h, b in zip(perf, hand, beat):
        if n["pitch"] == 100:
            assert h is None and b is None
        else:
            assert h == truth[n["pitch"]][0] and abs(b - truth[n["pitch"]][1]) < 0.05


def test_selection_options():
    two = [mk(1, "A"), mk(2, "A"), mk(3, "B")]
    rows = lambda **kw: [r["midi_performance"] for r in select_rows(two, M, A, 5, **kw)]
    assert rows() == ["A/1.mid", "B/3.mid"]
    assert rows(one_per_piece=True) == ["A/1.mid", "A/2.mid", "B/3.mid"]
    assert rows(exclude_folders={"A/p1"}) == ["A/2.mid", "B/3.mid"]
    two2 = [mk(1, "A"), mk(1, "A", midi_performance="A/1b.mid")]
    a = dict(A, **{"A/1.mid": dict(A["A/1.mid"], perf_key_signatures={"0": [0, 1], "5": [0, 2]})})
    assert sel(two2[:1], ann=a) == []
    assert [r["midi_performance"] for r in select_rows(two2[:1], M, a, 5, allow_key_changes=True)] == ["A/1.mid"]
    a["A/1.mid"] = dict(a["A/1.mid"], perf_time_signatures={"0": 1, "5": 2})
    assert [r["midi_performance"] for r in select_rows(two2[:1], M, a, 5, allow_key_changes=True)] == []


@pytest.mark.skipif(not (CACHE / "asap_annotations.json").exists(), reason="no ASAP cache")
def test_real_selection():
    import csv
    meta = list(csv.DictReader(open(CACHE / "metadata.csv", encoding="utf-8")))
    mae = list(csv.DictReader(open(CACHE / "maestro-v3.0.0.csv", encoding="utf-8")))
    ann = json.load(open(CACHE / "asap_annotations.json"))
    assert sel(meta, mae, ann) == [
        "Beethoven/Piano_Sonatas/10-1/Hou02M.mid", "Chopin/Etudes_op_10/12/Bult-ItoS04M.mid",
        "Liszt/Transcendental_Etudes/10/CaoJ03M.mid", "Rachmaninoff/Preludes_op_23/6/Nikiforov14M.mid",
        "Schubert/Piano_Sonatas/664-1/BuiJL06M.mid"]


def test_select_folders():
    rows = [mk(2, "A"), mk(1, "A", folder="A/p2"), mk(3, "B")]
    rows[0]["folder"] = "A/p2"
    rows[1]["midi_performance"] = "A/1.mid"
    pick = lambda fl, maestro=M, ann=A, **kw: [r["midi_performance"] for r, _ in select_folders(rows, maestro, ann, fl, **kw)]
    assert pick(["B/p3", "A/p2"]) == ["B/3.mid", "A/1.mid"]  # order of the list; first by midi_performance
    # any MAESTRO split is fine
    assert pick(["B/p3"], [dict(m, split="train") for m in M]) == ["B/3.mid"]
    # key changes allowed
    a = dict(A, **{"B/3.mid": dict(A["B/3.mid"], perf_key_signatures={"0": [0, 1], "5": [0, 2]})})
    assert pick(["B/p3"], ann=a) == ["B/3.mid"]
    # a failing first performance is skipped, the next one taken
    m2 = [dict(M[1], duration="10")] + [M[2]]
    assert pick(["A/p2"], m2, A) == ["A/2.mid"]
    # durations
    assert pick(["B/p3"], [dict(M[3], duration="50")], A, min_duration=40) == ["B/3.mid"]
    with pytest.raises(ValueError, match=r"B/p3.*outside"):
        pick(["B/p3"], [dict(M[3], duration="50")], A)
    with pytest.raises(ValueError, match=r"B/p3.*time signatures"):
        pick(["B/p3"], ann=dict(A, **{"B/3.mid": dict(A["B/3.mid"], perf_time_signatures={"0": 1, "5": 2})}))
    with pytest.raises(ValueError, match=r"B/p3.*not aligned"):
        pick(["B/p3"], ann=dict(A, **{"B/3.mid": dict(A["B/3.mid"], score_and_performance_aligned=False)}))
    with pytest.raises(ValueError, match=r"B/p3.*no MAESTRO row"):
        pick(["B/p3"], [])
    with pytest.raises(ValueError, match="Z/p9"):
        pick(["Z/p9"])
