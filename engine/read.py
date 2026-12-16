"""Reads dated writing: a table with a date and a text column, or a WhatsApp chat export."""
import io
import re

import pandas as pd

# 16/12/2026, 2:45 pm - Name: text   and   [16/12/26, 14:45:10] Name: text
CHAT = re.compile(r"^‎?\[?(\d{1,4}[/.-]\d{1,2}[/.-]\d{1,4}),?\s+(\d{1,2}[:.]\d{2}(?:[:.]\d{2})?\s*(?:[ap]\.?\s?m\.?)?)\]?\s*(?:-\s*)?([^:]{1,60}):\s(.*)$", re.I)
SKIP = re.compile(r"<media omitted>|image omitted|video omitted|sticker omitted|audio omitted|this message was deleted|you deleted this message|end-to-end encrypted", re.I)


class ReadError(Exception):
    """A problem worth showing to the user, already in plain words."""


def _text(data):
    for code in ("utf-8-sig", "cp1252"):
        try:
            return data.decode(code)
        except UnicodeDecodeError:
            pass
    return data.decode("latin-1")


def _dates(values):
    """Dates in the order that fits: day first unless that fails for some rows."""
    values = values.astype(str).str.replace(" ", " ", regex=False).str.replace(r"([ap])\.?\s?m\.?", r"\1m", regex=True, case=False)
    iso = values.str.match(r"^\d{4}-\d{2}-\d{2}").mean() > .9
    best = None
    for day_first in ([False] if iso else [True, False]):
        got = pd.to_datetime(values, errors="coerce", dayfirst=day_first, format="ISO8601" if iso else "mixed", utc=iso)
        got = got.dt.tz_localize(None) if iso else got
        if best is None or got.notna().sum() > best.notna().sum():
            best = got
    return best


def chat(text):
    rows = []
    for line in text.replace("\r", "").split("\n"):
        if m := CHAT.match(line.replace(" ", " ")):
            rows.append([f"{m[1]} {m[2].replace('.', ':') if ':' not in m[2] else m[2]}", m[3].strip(), m[4].strip()])
        elif rows and line.strip():
            rows[-1][2] += "\n" + line.strip()
    d = pd.DataFrame(rows, columns=["date", "person", "text"])
    return d[~d.text.str.contains(SKIP)]


def load(name, data):
    """A table with date, person and text. person is empty for a plain table."""
    if name.lower().endswith(".txt"):
        d = chat(_text(data))
        if d.empty:
            raise ReadError("This text file does not look like a WhatsApp export. In the chat, choose Export chat, then Without media.")
    else:
        try:
            raw = pd.read_csv(io.StringIO(_text(data)), sep=None, engine="python") if name.lower().endswith(".csv") else pd.read_excel(io.BytesIO(data))
        except Exception as err:
            raise ReadError("The table could not be opened. Save it as a CSV file and try again.") from err
        low = {str(c).lower().strip(): c for c in raw.columns}
        when = next((low[k] for k in low if re.search(r"date|time|day|created|timestamp", k)), None)
        what = next((low[k] for k in low if k != when and re.search(r"text|message|content|entry|note|journal|body|post", k)), None)
        if when is None or what is None:
            raise ReadError("The table needs one column called date and one called text.")
        who = next((low[k] for k in low if re.fullmatch(r"person|name|author|sender|user|from", k)), None)
        d = pd.DataFrame({"date": raw[when], "person": raw[who].astype(str) if who is not None else "", "text": raw[what].astype(str)})
    d["date"] = _dates(d["date"])
    d = d.dropna(subset=["date"])
    d = d[d.text.str.strip().str.len() > 1].sort_values("date").reset_index(drop=True)
    if len(d) < 30:
        raise ReadError(f"Only {len(d)} dated messages were found. At least 30 are needed, over eight weeks or more.")
    return d
