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
