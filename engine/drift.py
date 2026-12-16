"""Compares each week of someone's writing with how they usually write.

Every measure is a number per message. A week is judged by how far its average is from the first weeks, in units of what
chance alone would give (z). Small shifts that last add up in a running sum (CUSUM); one odd week does not raise an alarm.
"""
import re
from collections import Counter
from functools import lru_cache

import numpy as np
import pandas as pd

BASE = 8          # weeks that define "usual"
SLACK, ALARM = .5, 7.5  # chosen on simulated people that evaluate.py does not use
MEASURES = {"tone": "Tone of the words", "length": "Words per message", "self": "Talk about oneself", "night": "Written between 11 pm and 5 am", "often": "Messages a day"}
UP_DOWN = {"tone": ("more positive", "more negative"), "length": ("longer messages", "shorter messages"), "self": ("more talk about oneself", "less talk about oneself"),
           "night": ("more writing at night", "less writing at night"), "often": ("writing more often", "writing less often")}
SELF = {"i", "im", "i'm", "ive", "i've", "ill", "i'll", "id", "i'd", "me", "my", "mine", "myself"}
WORD = re.compile(r"[^\W\d_]+(?:'[^\W\d_]+)?", re.UNICODE)
COMMON = set("the a an and or but so to of in on at for with is are was were be been am it its this that these those as by from have has had do does did will would can "
             "could not no yes you your we our they them he she his her there here just then than what when how who all any some very too also if out up about i im me my ive dont".split())


@lru_cache(maxsize=1)
def _vader():
    from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
    return SentimentIntensityAnalyzer()


def measure(d):
    """One row per message with its measures. night is left out when the file has dates without times."""
    words = d.text.map(lambda t: [w.lower() for w in WORD.findall(t)])
    hour = d.date.dt.hour
    timed = (d.date.dt.hour + d.date.dt.minute).gt(0).mean() > .2
    return pd.DataFrame({"date": d.date, "text": d.text, "words": words,
                         "tone": d.text.map(lambda t: _vader().polarity_scores(t)["compound"]),
                         "length": np.log1p(words.map(len)),
                         "self": words.map(lambda w: sum(x in SELF for x in w) / max(len(w), 1)),
                         "night": ((hour >= 23) | (hour < 5)).astype(float) if timed else np.nan})


def weeks(m):
    """Average, spread and count per calendar week. Weeks with under three messages are kept for counting only."""
    start = m.date.min().normalize() - pd.Timedelta(days=int(m.date.min().weekday()))
    week = (m.date - start).dt.days // 7
    g = m.groupby(week)
    full = range(int(week.max()) + 1)
    out = {"start": [start + pd.Timedelta(weeks=i) for i in full], "n": g.size().reindex(full, fill_value=0).to_numpy()}
    for k in ("tone", "length", "self", "night"):
        out[k] = g[k].mean().reindex(full).to_numpy()
        out[k + "_sd"] = g[k].std().reindex(full).to_numpy()
    w = pd.DataFrame(out)
    days = np.full(len(w), 7.0)
    days[0], days[-1] = 7 - m.date.min().weekday(), m.date.max().weekday() + 1
    w["often"] = w.n / days
    return w


def scores(w):
    """z per week and measure against the first weeks, then the running sums in both directions."""
    base = w.iloc[:BASE]
    z = pd.DataFrame(index=w.index)
    for k in ("tone", "length", "self", "night"):
        if not base[k].notna().sum() >= 3:
            continue
        usable = w.n >= 3
        nb = base.n[base[k].notna()].sum()
        mean = np.average(base[k].dropna(), weights=base.n[base[k].notna()])
        inside = np.sqrt(np.nansum(base[k + "_sd"] ** 2 * (base.n - 1)) / max((base.n - 1).clip(lower=0).sum(), 1)) or .01
        if k == "night":
            inside = max(inside, .12)
        between = max(0.0, np.nanvar(base[k], ddof=1) - inside ** 2 * np.nanmean(1 / base.n.replace(0, np.nan)))
        z[k] = ((w[k] - mean) / np.sqrt(inside ** 2 * (1 / w.n.replace(0, np.nan) + 1 / nb) + between * (1 + 1 / BASE))).where(usable)
    often = np.sqrt(w.often)
    z["often"] = (often - often.iloc[:BASE].mean()) / max(often.iloc[:BASE].std() * np.sqrt(1 + 1 / BASE), .25)
    z.iloc[:BASE] = 0.0
    z = z.clip(-4, 4)
    up, down = pd.DataFrame(0.0, z.index, z.columns), pd.DataFrame(0.0, z.index, z.columns)
    for k in z:
        u = v = 0.0
        for i, x in enumerate(z[k].fillna(0.0)):
            if i >= BASE:
                u, v = max(0.0, u + x - SLACK), max(0.0, v - x - SLACK)
            up.loc[i, k], down.loc[i, k] = u, v
    return z, up, down


def find(w):
    """Changes that lasted: the measure, its direction, the week it began and the week it was certain."""
    z, up, down = scores(w)
    out = []
    for k in z:
        for run, sign in ((up[k], 1), (down[k], -1)):
            hit = np.flatnonzero(run.to_numpy() > ALARM)
            if len(hit):
                sure = int(hit[0])
                began = sure
                while began > BASE and run[began - 1] > 0:
                    began -= 1
                out.append({"measure": k, "what": UP_DOWN[k][0 if sign > 0 else 1], "began": began, "sure": sure, "still": bool(run.iloc[-1] > ALARM), "size": float(z[k].iloc[began:].mean())})
    return sorted(out, key=lambda c: c["sure"])


def new_words(m, date, k=12):
    """Words used clearly more after the change than before it (log odds with a prior)."""
    a = Counter(w for ws in m.words[m.date >= date] for w in ws if len(w) > 2 and w not in COMMON)
    b = Counter(w for ws in m.words[m.date < date] for w in ws if len(w) > 2 and w not in COMMON)
    na, nb, both = sum(a.values()), sum(b.values()), a + b
    total = sum(both.values()) or 1
    out = {}
    for w, c in a.items():
        if c >= 3:
            p = 20 * both[w] / total
            va, vb = c + p, b[w] + p
            out[w] = (np.log(va / (na + 20 - va)) - np.log(vb / (nb + 20 - vb))) / np.sqrt(1 / va + 1 / vb)
    return [(w, a[w], b[w]) for w, s in sorted(out.items(), key=lambda t: -t[1]) if s > 1.4][:k]
