"""Tests for scripts/make_summary.py decision logic."""

import os
import sys
import json
import tempfile
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestDecisionLogic:
    """Test the decision logic from make_summary.py."""
    
    def test_clear_winner(self):
        """Test decision with a clear winner."""
        # Simulate results where transkun is clearly the best
        # We'll test the logic directly by importing the function
        from scripts.make_summary import make_decision_section
        
        # Create mock all_metrics
        all_metrics = {
            'maestro_test5': {
                'naive': {'onset_only_f1': 0.25},
                'basic_pitch': {'onset_only_f1': 0.65},
                'kong': {'onset_only_f1': 0.97, 'rt_factor': 0.40},
                'transkun': {'onset_only_f1': 0.99, 'rt_factor': 0.10},
            },
            'smd5': {
                'naive': {'onset_only_f1': 0.20},
                'basic_pitch': {'onset_only_f1': 0.60},
                'kong': {'onset_only_f1': 0.95, 'rt_factor': 0.40},
                'transkun': {'onset_only_f1': 0.98, 'rt_factor': 0.10},
            },
        }
        
        decision_text, status = make_decision_section(all_metrics)
        
        # Should be "採用" (adopted) since smd5 is available
        assert status == "採用"
        # Should select transkun (highest F1)
        assert "transkun" in decision_text
    
    def test_tie_breaks_by_rt(self):
        """Test that when two candidates are within 1.0 point, the faster one is selected."""
        from scripts.make_summary import make_decision_section
        
        # Create mock all_metrics where kong and transkun are tied on smd5
        all_metrics = {
            'maestro_test5': {
                'naive': {'onset_only_f1': 0.25},
                'kong': {'onset_only_f1': 0.97, 'rt_factor': 0.40},
                'transkun': {'onset_only_f1': 0.98, 'rt_factor': 0.10},
            },
            'smd5': {
                'naive': {'onset_only_f1': 0.20},
                'kong': {'onset_only_f1': 0.97, 'rt_factor': 0.40},  # Same as transkun within 0.01
                'transkun': {'onset_only_f1': 0.975, 'rt_factor': 0.10},  # Within 0.01 of kong
            },
        }
        
        decision_text, status = make_decision_section(all_metrics)
        
        # Both should be in tied set, and transkun should be adopted (lower RT)
        assert status == "採用"
        assert "transkun" in decision_text
        assert "同率" in decision_text
    
    def test_smd5_missing_provisional(self):
        """Test that when smd5 is missing, decision is provisional."""
        from scripts.make_summary import make_decision_section
        
        # Create mock all_metrics without smd5
        all_metrics = {
            'maestro_test5': {
                'naive': {'onset_only_f1': 0.25},
                'kong': {'onset_only_f1': 0.97, 'rt_factor': 0.40},
                'transkun': {'onset_only_f1': 0.98, 'rt_factor': 0.10},
            },
            # smd5 is missing
        }
        
        decision_text, status = make_decision_section(all_metrics)
        
        # Should be "暫定採用" (provisional adoption)
        assert status == "暫定採用"
        assert "暫定採用" in decision_text
    
    def test_missing_dataset_shown_as_unmeasured(self):
        """Test that missing datasets are shown as 未測定."""
        from scripts.make_summary import get_unmeasured_datasets
        
        # Create a temporary directory without the result files
        with tempfile.TemporaryDirectory() as tmpdir:
            # Change to temp directory
            orig_dir = os.getcwd()
            os.chdir(tmpdir)
            
            try:
                # Create results directory but no files
                Path("results").mkdir(exist_ok=True)
                
                unmeasured = get_unmeasured_datasets()
                
                # All datasets should be unmeasured
                assert "synth" in unmeasured
                assert "maestro_test5" in unmeasured
                assert "smd5" in unmeasured
                assert "maestro_test5_degraded" in unmeasured
            finally:
                os.chdir(orig_dir)
    
    def test_overview_table_with_missing(self):
        """Test that overview table shows 未測定 for missing datasets."""
        from scripts.make_summary import make_overview_table
        
        # Create mock all_metrics with only some datasets
        all_metrics = {
            'maestro_test5': {
                'naive': {'onset_only_f1': 0.25, 'rt_factor': 0.02, 'rss_mb': 100.0},
                'transkun': {'onset_only_f1': 0.98, 'rt_factor': 0.10, 'rss_mb': 200.0},
            },
            # synth, smd5, maestro_test5_degraded are missing
        }
        
        table = make_overview_table(all_metrics)
        
        # Should contain 未測定 for missing datasets
        assert "未測定" in table
        # Should contain the available data
        assert "0.2500" in table or "0.25" in table
        assert "0.9800" in table or "0.98" in table


def _rdm(est_c, est_n, ref_f, ref_n, acc=0.5, vl=0.5):
    p = est_c / est_n if est_n else None
    r = ref_f / ref_n if ref_n else None
    return {"triplet_pooled_precision": p, "triplet_pooled_recall": r, "notevalue_acc": acc, "voice_link_f1": vl}


def _sc(sub, errors=0):
    return {"pieces": [{"slug": "p", "ref_time_signature": [4, 4], "methods": {}}], "means": {}}


def test_decide_triplets_and_voices():
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
    import make_summary_1b as ms

    ok = {"check_problems": 0, "musescore_loads": True}
    mk_score = lambda subs: {"pieces": [{"slug": "p", "ref_time_signature": [4, 4],
                                         "methods": {m: dict(ok, subbeat_acc=s, barpos_acc=0, downbeat_f1=0, beat_f1=0, ts_exact=True,
                                                             ts_numerator=True, key_exact=True, key_diff=0, hand_n=0, pos_n=0, offgrid_n=0)
                                                     for m, s in subs.items()}}]}
    sc = mk_score({"rd_t0_single_g3": 0.70, "rd_both_single_g3": 0.70, "rd_none_single_g3": 0.60})
    rd = {"means": {"rd_t0_single_g3": _rdm(30, 100, 30, 100), "rd_both_single_g3": _rdm(30, 60, 30, 100),
                    "rd_none_single_g3": _rdm(0, 0, 0, 100)}}
    d = ms.decide_triplets(sc, rd)
    assert d["T"] == "both" and "rd_none_single_g3" not in d["candidates"]
    rd["means"]["rd_both_single_g3"] = _rdm(30, 95, 30, 100)  # gain below 0.02: t0 stays
    assert ms.decide_triplets(sc, rd)["T"] == "t0"
    sc = mk_score({"rd_t0_single_g3": 0.70, "rd_both_single_g3": 0.60, "rd_none_single_g3": 0.60})  # sub-beat drop disqualifies
    rd["means"]["rd_both_single_g3"] = _rdm(30, 40, 30, 100)
    assert ms.decide_triplets(sc, rd)["T"] == "t0"

    names = {(v, g): ms.rd_name("t0", v, g) for v in ms.RD_VOICES for g in ms.RD_GAPS}
    means = {n: _rdm(0, 0, 0, 0) for n in names.values()}
    ords = {ms.rd_name("t0", v, g, "ord"): _rdm(0, 0, 0, 0, acc=0.5) for v, g in names}
    means[names[("sustain3", 6)]].update(notevalue_acc=0.70, voice_link_f1=0.5)  # best, passes
    means[names[("sustain6", 3)]].update(notevalue_acc=0.69)
    score = {"pieces": [{"methods": {n: dict(ok) for n in names.values()}}]}
    r = ms.decide_voices("t0", score, score, {"means": means}, {"means": ords})
    assert r["chosen_variant"] == names[("sustain3", 6)]
    ords[ms.rd_name("t0", "sustain3", 6, "ord")]["notevalue_acc"] = 0.4  # condition 3 fails -> next in rank
    r = ms.decide_voices("t0", score, score, {"means": means}, {"means": ords})
    assert r["chosen_variant"] == names[("sustain6", 3)] and "fails: 3_" in r["trace"][0]["result"]
    score["pieces"][0]["methods"][names[("sustain6", 3)]]["musescore_loads"] = False  # condition 4 fails -> keep the default
    r = ms.decide_voices("t0", score, score, {"means": means}, {"means": ords})
    assert r["chosen_variant"] == names[("single", 3)]
