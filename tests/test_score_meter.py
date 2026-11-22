from mt.score.meter import infer_meter


def beats(n=40, d=0.5):
    return [i * d for i in range(n)]


def test_44_with_pickup():
    b = beats()
    downs = [b[i] for i in range(1, 40, 4)]
    assert infer_meter(b, downs) == (4, 1)


def test_34():
    b = beats()
    assert infer_meter(b, [b[i] for i in range(0, 40, 3)]) == (3, 0)


def test_34_phase2():
    b = beats()
    assert infer_meter(b, [b[i] for i in range(2, 40, 3)]) == (3, 2)


def test_missing_and_spurious_downbeats():
    b = beats()
    idx = [i for i in range(2, 40, 4) if i not in (10, 26)]  # two missing
    downs = [b[i] for i in idx] + [b[7] + 0.2, b[19] + 0.01]  # one far (ignored), one near duplicate-ish
    num, fd = infer_meter(b, downs)
    assert (num, fd) == (4, 2)


def test_downbeat_far_from_beats_ignored():
    b = beats()
    assert infer_meter(b, [0.25]) == (4, 0)


def test_empty():
    assert infer_meter(beats(), []) == (4, 0)


def test_unsupported_spacing_falls_back_to_4():
    b = beats()
    assert infer_meter(b, [b[i] for i in range(0, 40, 5)])[0] == 4


# ---- anchor_beats ----
from mt.score.meter import anchor_beats  # noqa: E402


def _bar_starts(b2, downs):
    return [int(min(range(len(b2)), key=lambda i: abs(b2[i] - d))) for d in downs]


def test_anchor_fixes_drifting_grid():
    b = beats(48)
    downs = [b[i] for i in range(0, 48, 4)]
    # delete one beat in bar 5 (index 17) and insert one in bar 9 (between 33 and 34)
    damaged = [x for i, x in enumerate(b) if i != 17]
    k = damaged.index(b[33])
    damaged.insert(k + 1, (b[33] + b[34]) / 2)
    b2, num, fd = anchor_beats(damaged, downs)
    assert num == 4
    for i in _bar_starts(b2, downs):
        assert (i - fd) % num == 0
    assert all(y > x for x, y in zip(b2, b2[1:]))
    # the global method leaves later downbeats off the grid
    num_g, fd_g = infer_meter(damaged, downs)
    off = [i for i in _bar_starts(damaged, downs) if (i - fd_g) % num_g != 0]
    assert off


def test_anchor_clean_grid_unchanged():
    b = beats(40)
    b2, num, fd = anchor_beats(b, [b[i] for i in range(1, 40, 4)])
    assert b2 == b and (num, fd) == (4, 1)


def test_anchor_missing_downbeat_becomes_two_bars():
    b = beats(40)
    downs = [b[i] for i in (0, 4, 8, 16, 20, 24)]  # downbeat at 12 missing: a segment of 8 beats
    b2, num, fd = anchor_beats(b, downs)
    assert b2 == b and num == 4 and fd == 0


def test_anchor_fallback_few_downbeats():
    b = beats(20)
    assert anchor_beats(b, [b[5]]) == (b, *infer_meter(b, [b[5]]))
    assert anchor_beats(b, []) == (b, 4, 0)
