#!/usr/bin/env python3
"""Stage 10a measurements of `mt.score.cents.measure_cents`.

  python scripts/eval_cents.py synth --out results          # known truth: clean / noise 20 dB / noise 10 dB / stiff strings / reverberant tails
  python scripts/eval_cents.py dev --out results            # the ten recordings of data/asap_dev (no truth: repeatability only)

The numbers of the measurement (window, bands, thresholds) are fixed in mt/score/cents.py and are not tuned here.
"""

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from mt.score.cents import QUARTER_THRESHOLD, load_mono, measure_cents, tuning_summary  # noqa: E402

SR = 44100
SEED = 20260101
N_EVENTS = 150
SNRS = (20.0, 10.0)
STIFF_B = 0.0005


def make_events(seed=SEED, n=N_EVENTS):
    """A fixed pseudo-random piece: n events 0.5 s apart; each event is a single note (60 %) or a chord of 2 to 4 notes; pitches 40..92,
    every note detuned by its own uniform random cents in -50..+50 from equal temperament at A = 440 Hz."""
    rng = np.random.default_rng(seed)
    events = []
    for i in range(n):
        size = 1 if rng.random() < 0.6 else int(rng.integers(2, 5))
        pitches = sorted(rng.choice(np.arange(40, 93), size=size, replace=False).tolist())
        for p in pitches:
            events.append({"pitch": int(p), "cents": float(rng.uniform(-50, 50)), "onset": 0.3 + 0.5 * i})
    return events


def tone(pitch, cents, dur, decay, B=0.0, nharm=8, sr=SR, phase=0.0):
    t = np.arange(int(round(dur * sr))) / sr
    f = 440.0 * 2.0 ** ((pitch - 69 + cents / 100.0) / 12.0)
    x = np.zeros_like(t)
    for h in range(1, nharm + 1):
        x += (1.0 / h) * np.sin(2 * np.pi * h * f * np.sqrt(1.0 + B * h * h) * t + phase * h)
    return x * np.exp(-decay * t)


def render(events, tone_len, decay, B=0.0, snr_db=None, seed=SEED):
    total = events[-1]["onset"] + max(tone_len, 0.5) + 1.0
    x = np.zeros(int(round(total * SR)))
    rng = np.random.default_rng(seed + 1)
    for ev in events:
        s = tone(ev["pitch"], ev["cents"], tone_len, decay, B=B, phase=float(rng.uniform(0, 6.28)))
        a = int(round(ev["onset"] * SR))
        x[a:a + len(s)] += s[:len(x) - a]
    if snr_db is not None:
        p_sig = float(np.mean(x ** 2))
        x = x + np.random.default_rng(seed + 2).standard_normal(len(x)) * np.sqrt(p_sig / 10.0 ** (snr_db / 10.0))
    notes = [{"pitch": e["pitch"], "onset": e["onset"], "offset": e["onset"] + 0.45} for e in events]  # key-up 0.45 s after the onset
    return x, notes


def summarize(events, got):
    truth = np.array([e["cents"] for e in events])
    meas = np.array([np.nan if g is None else g for g in got])
    ok = ~np.isnan(meas)
    err = np.abs(meas[ok] - truth[ok])

    def klass(c):
        return np.where(c >= QUARTER_THRESHOLD, 1, np.where(c <= -QUARTER_THRESHOLD, -1, 0))

    return {
        "notes": int(len(events)),
        "measured": int(ok.sum()),
        "share_measured": float(ok.mean()),
        "err_p50": float(np.percentile(err, 50)) if len(err) else None,
        "err_p90": float(np.percentile(err, 90)) if len(err) else None,
        "err_max": float(err.max()) if len(err) else None,
        "share_within_5": float((err <= 5.0).mean()) if len(err) else None,
        "share_within_5_of_all": float((err <= 5.0).sum() / len(events)),
        "quarter_notes": int((klass(truth[ok]) != 0).sum()),
        "quarter_notes_correct": int(((klass(truth[ok]) != 0) & (klass(meas[ok]) == klass(truth[ok]))).sum()),
        "quarter_class_correct": int((klass(meas[ok]) == klass(truth[ok])).sum()),
        "quarter_class_rate": float((klass(meas[ok]) == klass(truth[ok])).mean()) if len(err) else None,
    }


def _before(path):
    """The stage 10a numbers: the previous result file, or the 'before_stage_10b' block it already carries."""
    p = Path(path)
    if not p.exists():
        return None
    d = json.loads(p.read_text())
    return d.get("before_stage_10b", d)


def _synth_table(rows):
    f = lambda v, fmt: "-" if v is None else format(v, fmt)  # noqa: E731
    lines = ["| condition | notes | measured | share measured | error p50 (cents) | p90 | max | within 5 cents (of measured) | class correct, all measured notes | class correct, quarter-tone notes only |",
             "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for name, r in rows.items():
        qa = r.get("quarter_notes_correct")
        lines.append(f"| {name} | {r['notes']} | {r['measured']} | {100 * r['share_measured']:.1f} % | {f(r['err_p50'], '.3f')} | {f(r['err_p90'], '.3f')} | {f(r['err_max'], '.3f')} | "
                     f"{f(None if r['share_within_5'] is None else 100 * r['share_within_5'], '.1f')} % | {r['quarter_class_correct']} / {r['measured']} | "
                     f"{'-' if qa is None else qa} / {r['quarter_notes']} |")
    return lines


def run_synth(out):
    events = make_events()
    conditions = [
        ("clean", dict(tone_len=0.45, decay=4.0)),
        (f"noise {SNRS[0]:g} dB", dict(tone_len=0.45, decay=4.0, snr_db=SNRS[0])),
        (f"noise {SNRS[1]:g} dB", dict(tone_len=0.45, decay=4.0, snr_db=SNRS[1])),
        (f"stiff strings (B = {STIFF_B})", dict(tone_len=0.45, decay=4.0, B=STIFF_B)),
        ("reverberant tails (2 s)", dict(tone_len=2.0, decay=6.9 / 2.0)),
    ]
    rows = {}
    for name, kw in conditions:
        t0 = time.time()
        x, notes = render(events, **kw)
        got = measure_cents(x, SR, notes)
        rows[name] = summarize(events, got)
        rows[name]["seconds"] = round(time.time() - t0, 1)
        print(name, rows[name], flush=True)
    meta = {"seed": SEED, "events": len(events), "tone": "8 harmonics with amplitude 1/h, exponential decay (4 / s; 6.9 / 2 s for the tails), random phases",
            "snr": "noise power relative to the mean power of the whole mixture", "key_up": "0.45 s after the onset (also for the 2 s tails)",
            "truth": "uniform in -50..+50 cents per note; quarter-tone class: >= +25 / <= -25 / between (offset 0)"}
    Path(out).mkdir(parents=True, exist_ok=True)
    before = _before(Path(out) / "cents_synth.json")
    (Path(out) / "cents_synth.json").write_text(json.dumps({"meta": meta, "conditions": rows, "before_stage_10b": before}, indent=1) + "\n")
    lines = ["# Cents measurement on synthetic audio (known pitches)", "",
             f"{len(events)} notes in {N_EVENTS} events (singles and chords of 2 to 4 notes, pitches 40..92, 0.5 s apart), each detuned by its own random "
             "amount in -50..+50 cents; measured on the true notes (no detection errors). Fixed parameters of `mt.score.cents`; nothing here is tuned against these numbers.", "",
             "## After stage 10b (a value is kept only when the partials support it)", ""] + _synth_table(rows)
    lines += ["", "- error = |measured - true| in cents over the measured notes; the quarter-tone class is +1 / -1 for a value of at least +25 / at most -25 cents and 0 between, "
              "compared over the measured notes; \"quarter-tone notes\" are the measured notes whose true class is not 0.",
              f"- {meta['tone']}; SNR: {meta['snr']}; stiff strings: partial h at h f sqrt(1 + B h^2) (the true pitch is f, so the first partial is {1200 * np.log2(np.sqrt(1 + STIFF_B)):.2f} cents sharp by construction); key-up {meta['key_up']}.",
              f"- seed {SEED}."]
    if before:
        lines += ["", "## Before stage 10b (stage 10a: the lowest clear, unblocked partial)", ""] + _synth_table(before["conditions"]) + [""]
    (Path(out) / "cents_synth.md").write_text("\n".join(lines))


def dev_rows(data_dir):
    rows = {}
    for gt in sorted(Path(data_dir).glob("*.gt.json")):
        slug = gt.name[:-len(".gt.json")]
        wav = Path(data_dir) / f"{slug}.wav"
        if not wav.exists():
            continue
        d = json.loads(gt.read_text())
        notes = sorted(d["notes"], key=lambda n: (n["onset"], n["pitch"]))
        x, sr = load_mono(wav)
        t0 = time.time()
        cents = measure_cents(x, sr, notes, pedal=d.get("pedal"))
        s = tuning_summary(notes, cents)
        keys = s["per_key"]
        med = {int(k): v["median"] for k, v in keys.items()}
        iqr = [v["iqr"] for v in keys.values()]
        far = 0
        in_keys = 0
        for n, c in zip(notes, cents):
            if c is not None and n["pitch"] in med:
                in_keys += 1
                far += abs(c - med[n["pitch"]]) > 25.0
        quarter = sum(1 for c in cents if c is not None and abs(c - s["offset_cents"]) >= QUARTER_THRESHOLD)
        rows[slug] = {
            "notes": s["notes"], "measured": s["measured"], "share_measured": s["measured"] / max(1, s["notes"]),
            "offset_cents": s["offset_cents"], "a4_hz": s["a4_hz"], "spread_50": s["spread_50"], "spread_90": s["spread_90"],
            "keys_with_5": len(keys), "repeatability_median_iqr": float(np.median(iqr)) if iqr else None,
            "key_to_key_std": float(np.std(list(med.values()))) if med else None,
            "notes_in_keys_with_5": in_keys, "far_from_key_median_25": int(far), "quarter_tone_notes": int(quarter),
            "sample_rate": sr, "seconds": round(time.time() - t0, 1),
        }
        print(slug, rows[slug], flush=True)
    return rows


def _dev_table(rows):
    f = lambda v, fmt: "-" if v is None else format(v, fmt)  # noqa: E731
    lines = ["| piece | notes | share measured | measured | offset (cents) | A4 (Hz) | repeatability: median over keys of the IQR (cents) | key-to-key spread: std of the key medians (cents) | notes > 25 cents from their key's median | notes with a quarter-tone accidental (deviation >= 25 cents) |",
             "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for slug, r in rows.items():
        q = r.get("quarter_tone_notes")
        lines.append(f"| {slug} | {r['notes']} | {100 * r['share_measured']:.1f} % | {r['measured']} | {r['offset_cents']:+.2f} | {r['a4_hz']:.3f} | {f(r['repeatability_median_iqr'], '.2f')} | "
                     f"{f(r['key_to_key_std'], '.2f')} | {r['far_from_key_median_25']} of {r['notes_in_keys_with_5']} | {'not recorded in stage 10a' if q is None else q} |")
    tot = lambda k: sum(r[k] for r in rows.values())  # noqa: E731
    qt = "-" if any("quarter_tone_notes" not in r for r in rows.values()) else tot("quarter_tone_notes")
    lines.append(f"| **total** | {tot('notes')} | {100 * tot('measured') / max(1, tot('notes')):.1f} % | {tot('measured')} | | | | | {tot('far_from_key_median_25')} of {tot('notes_in_keys_with_5')} | {qt} |")
    return lines


def run_dev(out, data_dir, data_dir2="data/asap_dev2"):
    before = _before(Path(out) / "cents_dev.json")
    if before and "asap_dev" in before:
        before = before["asap_dev"]
    rows = dev_rows(data_dir)
    rows2 = dev_rows(data_dir2)
    Path(out).mkdir(parents=True, exist_ok=True)
    (Path(out) / "cents_dev.json").write_text(json.dumps({"asap_dev": rows, "asap_dev2": rows2, "before_stage_10b": before}, indent=1) + "\n")
    lines = ["# Cents measurement on the development recordings", "",
             "No ground truth for the pitch of a real piano note: these tables show **repeatability** (the same key measured again and again, and the spread of the keys "
             "around the instrument's tuning), **not accuracy**. Measured on the notes of `gt.json` with their pedal spans (the score's ground truth, not a detector output). "
             "Fixed parameters of `mt.score.cents`. Repeatability and key-to-key spread use the keys with at least 5 measured notes; \"notes > 25 cents\" counts measured notes in such keys "
             "(a piano has no microtones, so these are measurement errors).", "",
             "## After stage 10b: data/asap_dev (the recordings the selection rule was designed on)", ""] + _dev_table(rows) + [
             "", "## After stage 10b: data/asap_dev2 (not used to design the rule)", ""] + _dev_table(rows2)
    if before:
        lines += ["", "## Before stage 10b (stage 10a rule), data/asap_dev", ""] + _dev_table(before)
    lines.append("")
    (Path(out) / "cents_dev.md").write_text("\n".join(lines))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", choices=["synth", "dev"])
    ap.add_argument("--out", default="results")
    ap.add_argument("--data", default="data/asap_dev")
    args = ap.parse_args()
    if args.what == "synth":
        run_synth(args.out)
    else:
        run_dev(args.out, args.data)


if __name__ == "__main__":
    main()
