"""How often does it notice a real change, and how often does it raise an alarm for nothing?

People are simulated, but every message is a real one: 20,000 tweets labelled by feeling (dair-ai/emotion, not included).
A person has a usual mix of feelings. In the 'change' runs, that mix moves towards sadness or anger at week 10 of 20.
"""
import json
import sys

import numpy as np
import pandas as pd

from engine import drift

d = pd.concat(pd.read_parquet(f"{sys.argv[1]}/emo_{s}.parquet") for s in ("train", "validation", "test")).reset_index(drop=True)
m = drift.measure(pd.DataFrame({"date": pd.Timestamp("2026-01-01 12:00"), "text": d.text}))
for c in ("tone", "length", "self"):
    d[c] = m[c]
BY = {k: g[["tone", "length", "self"]].to_numpy() for k, g in d.groupby("label")}
LABELS = sorted(BY)


def person(rng, per_week, shift, weeks=20, at=10):
    """shift is the share of messages that move to sadness or anger after week `at`."""
    usual = rng.dirichlet(np.array([2.9, 3.4, .8, 1.4, 1.2, .4]) * 2)
    night = rng.uniform(0, .25)
    rows = []
    for w in range(weeks):
        mix = rng.dirichlet(usual * 40 + .05)  # people vary from week to week
        for _ in range(max(1, rng.poisson(per_week * rng.lognormal(0, .2)))):
            feeling = rng.choice(LABELS, p=mix)
            if w >= at and rng.random() < shift:
                feeling = rng.choice([0, 3])
            day = pd.Timestamp("2026-01-05") + pd.Timedelta(days=int(7 * w + rng.integers(7)))
            hour = rng.choice([23, 0, 1]) if rng.random() < night else rng.integers(7, 22)
            rows.append((day + pd.Timedelta(hours=int(hour), minutes=1), *BY[feeling][rng.integers(len(BY[feeling]))], float(hour >= 23 or hour < 5)))
    return pd.DataFrame(rows, columns=["date", "tone", "length", "self", "night"])


out = {}
for per_week in (15, 40):
    for shift in (0, .3, .5, .7):
        rng, seen, tone, wait, early, alarms = np.random.default_rng(7), 0, 0, [], 0, 0
        runs = 300
        for _ in range(runs):
            hits = drift.find(drift.weeks(person(rng, per_week, shift)))
            alarms += bool(hits)
            t = [h for h in hits if h["measure"] == "tone" and h["what"] == "more negative"]
            if t:
                tone += t[0]["sure"] >= 10
                early += t[0]["sure"] < 10
                wait.append(t[0]["sure"] - 9)
        out[f"{per_week} messages a week, {int(shift * 100)}% moved"] = {"any alarm": round(alarms / runs, 3), "noticed the darker tone": round(tone / runs, 3),
                                                                        "weeks until noticed (middle)": float(np.median([x for x in wait if x > 0])) if any(x > 0 for x in wait) else None}
        print(list(out)[-1], list(out.values())[-1], flush=True)
json.dump(out, open("docs/evaluation.json", "w"), indent=1)
