import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location("eval_score", Path(__file__).resolve().parent.parent / "scripts/eval_score.py")
es = importlib.util.module_from_spec(spec)
spec.loader.exec_module(es)


def _piece(ckpt):
    return {"slug": "x", "audio_checkpoint": ckpt}


def test_method_labels():
    assert "参考: 学習データを含む" in es.method_label("ours_audio_final0", _piece("fold2"))
    assert "分割表に無し" in es.method_label("ours_audio", _piece("final0"))
    assert "分割表に無し" not in es.method_label("ours_audio", _piece("fold2"))


def test_summarize_means():
    mk = lambda f: {"beat_f1": f, "downbeat_f1": f, "hand_acc": None, "hand_coverage": None, "subbeat_acc": f,
                    "barpos_acc": f, "ts_exact": f > 0.5, "ts_numerator": True, "key_exact": True, "key_diff": 0,
                    "hand_n": 1, "pos_n": 2, "offgrid_n": 0, "check_problems": 0, "musescore_loads": True}
    pieces = [{"methods": {"m": mk(0.2)}}, {"methods": {"m": mk(0.8)}}]
    s = es.summarize(pieces, "m")
    assert abs(s["beat_f1"] - 0.5) < 1e-9 and s["ts_exact"] == 1 and s["hand_acc"] is None and s["pos_n"] == 4


def test_variants_are_defined():
    assert set(es.VARIANTS) <= set(es.ALL_METHODS) and len(es.VARIANTS) == 10
    assert es.VARIANTS["bt_none_anchored"] == ("beat_this", None, "anchored")


def _gt(means, ts=None):
    ts = ts or {}
    pieces = [{"slug": f"p{i}", "ref_time_signature": ts.get(i, [4, 4]),
               "methods": {v: {"barpos_acc": b} for v, b in means[i].items()}} for i in range(len(means))]
    return {"pieces": pieces}


def test_choice_rule(monkeypatch):
    sys_path = str(Path(__file__).resolve().parent.parent / "scripts")
    import sys
    sys.path.insert(0, sys_path)
    import make_summary_1b as ms

    base = {v: 0.5 for v in es.VARIANTS}
    # winner above margin, with a tie: prefers no DBN, then none < dedupe < unify, then anchored
    a = dict(base, bt_unify_anchored=0.62, bt_dedupe_anchored=0.618, dbn_none_global=0.62)
    d = ms.decide_beat_fix(_gt([a, a]))
    assert d["winner"] == "bt_dedupe_anchored" and d["replaces"] and d["chosen"] == "bt_dedupe_anchored"
    # within the margin of the default: the default stays
    b = dict(base, bt_unify_anchored=0.505)
    d = ms.decide_beat_fix(_gt([b]))
    assert d["chosen"] == "bt_none_anchored" and not d["replaces"]
    # out-of-scope pieces (denominator 8) do not count for scope "in"
    c = dict(base, dbn_none_global=0.9)
    gt = _gt([base, c], ts={1: [3, 8]})
    assert ms.decide_beat_fix(gt, "in")["chosen"] == "bt_none_anchored"
    assert ms.decide_beat_fix(gt, "all")["winner"] != "bt_none_anchored"


def test_hybrid_counts_as_dbn_in_ties():
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
    import make_summary_1b as ms

    assert ms.preference("bt_unify_anchored") < ms.preference("hyb_anchored")
    assert ms.preference("hyb_anchored") < ms.preference("hyb_global")


def test_cli_combine_beats_and_defaults():
    from mt.cli import combine_beats

    d = combine_beats({"beats": [0.0, 0.5, 1.0], "downbeats": [0.0], "name": "dbn"}, {"beats": [9.0], "downbeats": [0.52], "name": "plain"})
    assert d["beats"] == [0.0, 0.5, 1.0] and d["downbeats"] == [0.52] and d["name"] == "dbn+downbeats:plain"
    assert es.DEFAULT_BEAT_BACKEND == "hybrid"


def test_readability_variant_names_and_merge():
    assert es.parse_rd("rd_both_sustain3_g12") == ("rd", "both", "sustain3", 12)
    assert es.parse_rd("ord_t0_single_g3") == ("ord", "t0", "single", 3)
    assert es.parse_rd("rd_x_single_g3") is None and es.parse_rd("ours_default") is None
    mk = lambda v: {"beat_f1": v, "downbeat_f1": v, "hand_acc": None, "hand_coverage": None, "subbeat_acc": v, "barpos_acc": v,
                    "ts_exact": True, "ts_numerator": True, "key_exact": True, "key_diff": 0, "hand_n": 1, "pos_n": 1,
                    "offgrid_n": 0, "check_problems": 0, "musescore_loads": True}
    old = {"methods": ["a", "b"], "pieces": [{"slug": "p", "methods": {"a": mk(0.1), "b": mk(0.2)}}]}
    new = {"methods": ["b", "c"], "pieces": [{"slug": "p", "methods": {"b": mk(0.9), "c": mk(0.3)}}], "dataset": "d"}
    r = es.merge_results(old, new)
    assert r["methods"] == ["a", "b", "c"]
    assert r["pieces"][0]["methods"]["a"]["beat_f1"] == 0.1 and r["pieces"][0]["methods"]["b"]["beat_f1"] == 0.9
    assert abs(r["means"]["c"]["beat_f1"] - 0.3) < 1e-9
