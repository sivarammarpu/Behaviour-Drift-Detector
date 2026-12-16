from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from engine import drift, read

ROOT = Path(__file__).parent.parent
SAMPLE = (ROOT / "samples" / "journal.csv").read_bytes()


def study(d):
    m = drift.measure(d)
    w = drift.weeks(m)
    return m, w, drift.find(w)


def test_sample_change_is_found_near_the_true_week():
    m, w, c = study(read.load("journal.csv", SAMPLE))
    tone = next(x for x in c if x["measure"] == "tone")
    assert tone["what"] == "more negative" and abs(tone["began"] - 11) <= 2
    assert any(word in ("sleep", "tired", "feel", "felt", "alone") for word, _, _ in drift.new_words(m, w.start[tone["began"]]))


def test_no_alarm_before_the_change():
    d = read.load("journal.csv", SAMPLE)
    assert study(d[d.date < "2026-08-17"])[2] == []


@pytest.mark.parametrize("text", [
    "16/12/2026, 2:45 pm - Ravi: hello\nsecond line\n17/12/2026, 9:05 am - Sita: hi there",
    "[16/12/26, 14:45:10] Ravi: hello\nsecond line\n[17/12/26, 09:05:00] Sita: hi there"])
def test_whatsapp_formats(text):
    d = read.chat(text)
    assert list(d.person) == ["Ravi", "Sita"] and d.text[0] == "hello\nsecond line"
    assert list(read._dates(d.date).dt.strftime("%Y-%m-%d %H:%M")) == ["2026-12-16 14:45", "2026-12-17 09:05"]


def test_dates_without_times_skip_the_night_measure():
    d = pd.DataFrame({"date": pd.date_range("2026-01-05", periods=100).repeat(2), "text": "a plain day at work"})
    m, w, c = study(d)
    assert w.night.isna().all() and c == []


def test_gaps_and_very_quiet_weeks_do_not_break_it():
    d = read.load("journal.csv", SAMPLE)
    d = d[(d.date < "2026-07-01") | (d.date > "2026-07-28")]
    assert np.isfinite(drift.scores(drift.weeks(drift.measure(d)))[1].to_numpy()).all()


@pytest.mark.parametrize("name, data", [("a.csv", b"x,y\n1,2"), ("a.txt", b"just words"), ("a.csv", b"date,text\n2026-01-01,hi"), ("a.xlsx", b"junk")])
def test_bad_files_get_a_clear_message(name, data):
    with pytest.raises(read.ReadError):
        read.load(name, data)


def test_app_runs_the_sample():
    at = AppTest.from_file(str(ROOT / "streamlit_app.py"), default_timeout=90).run()
    at.button[0].click().run()
    assert not at.exception and any("Something changed" in x.value for x in at.markdown)
