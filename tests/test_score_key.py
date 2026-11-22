import pytest

from mt.score.key import estimate_key_fifths

FIFTHS = {0: 0, 1: -5, 2: 2, 3: -3, 4: 4, 5: -1, 6: -6, 7: 1, 8: -4, 9: 3, 10: -2, 11: 5}


def passage(tonic, minor=False):
    """Scale up, scale down and a cadence (I IV V I) with long tonic and dominant."""
    steps = [0, 2, 3, 5, 7, 8, 10, 12] if minor else [0, 2, 4, 5, 7, 9, 11, 12]
    third = 3 if minor else 4
    base = 60 + tonic
    notes, t = [], 0.0
    for s in steps + steps[::-1][1:]:
        notes.append({"pitch": base + s, "onset": t, "offset": t + 0.5, "velocity": 80})
        t += 0.5
    for chord in ([0, third, 7], [5, 5 + third, 12], [7, 11, 14], [0, third, 7]):
        for s in chord:
            notes.append({"pitch": base + s, "onset": t, "offset": t + 1.5, "velocity": 80})
        t += 1.5
    return notes


@pytest.mark.parametrize("tonic", range(12))
def test_major_all_keys(tonic):
    assert estimate_key_fifths(passage(tonic)) == FIFTHS[tonic]


def test_a_minor_and_c_minor():
    assert estimate_key_fifths(passage(9, minor=True)) == 0
    assert estimate_key_fifths(passage(0, minor=True)) == -3


def test_empty():
    assert estimate_key_fifths([]) == 0


def test_profiles_equal_music21():
    from music21.analysis import discrete as d
    from mt.score import key as K

    for name, cls in (("krumhansl", d.KrumhanslSchmuckler), ("temperley", d.TemperleyKostkaPayne),
                      ("aarden", d.AardenEssen), ("bellman", d.BellmanBudge)):
        major, minor = K.PROFILES[name]
        assert list(major) == list(cls().getWeights("major")), name
        assert list(minor) == list(cls().getWeights("minor")), name


@pytest.mark.parametrize("profile", ["krumhansl", "temperley", "aarden", "bellman"])
def test_profiles_run(profile):
    assert estimate_key_fifths(passage(0), profile) == 0
    assert estimate_key_fifths(passage(2), profile) == 2


def test_unknown_profile():
    with pytest.raises(ValueError):
        estimate_key_fifths(passage(0), "x")
