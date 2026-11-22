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
