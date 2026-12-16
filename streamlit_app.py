"""See when your own writing changed.  Run:  streamlit run streamlit_app.py"""
import json
from pathlib import Path

import numpy as np
import plotly.graph_objects as go
import streamlit as st

from engine import drift, read
from engine.look import esc, footer, html, style

st.set_page_config(page_title="Behaviour Drift Detector", page_icon="📈", layout="wide")
INK, MUTED, LINE, HOT = "#EAF2EF", "#9DB3AE", "#2B4540", "#FFB547"
style("""
.head{font-size:clamp(1.6rem,3.4vw,2.5rem)!important;font-weight:600;line-height:1.15;letter-spacing:-.03em;text-wrap:balance;margin:1.2rem 0 .6rem} .head em{font-style:normal;color:#ffb547}
.row{display:grid;grid-template-columns:minmax(0,1.2fr) minmax(0,1fr) minmax(0,1fr);gap:.2rem 1.4rem;padding:.8rem 0;border-top:1px solid #2b4540;font-size:1.06rem} .row b{font-weight:600;color:#ffb547} .row b::first-letter{text-transform:uppercase}
.words{display:flex;flex-wrap:wrap;gap:.5rem} .words span{background:#1d342f;border-radius:99px;padding:.35rem .9rem} .words b{color:#ffb547;font-weight:600;margin-left:.4rem}
@media(max-width:640px){.row{grid-template-columns:1fr}}
""", "1040px")
state = st.session_state
SAMPLE = Path(__file__).parent / "samples" / "journal.csv"
SCALE = {"tone": (1, "{:+.2f}", "from -1 (negative) to +1 (positive)"), "length": (None, "{:.0f}", "words"), "self": (100, "{:.0f}%", "of words are I, me or my"),
         "night": (100, "{:.0f}%", "of messages"), "often": (1, "{:.1f}", "messages a day")}


@st.cache_data(show_spinner="Measuring every message", max_entries=4)
def study(d):
    m = drift.measure(d)
    w = drift.weeks(m)
    return m, w, (drift.find(w) if len(w) >= drift.BASE + 3 else None)


def shown(k, v):
    s = SCALE[k][0]
    return np.expm1(v) if s is None else v * s


def line(w, k, change):
    y = shown(k, w[k])
    fig = go.Figure()
    base = y[:drift.BASE]
    fig.add_vrect(x0=w.start[0], x1=w.start[drift.BASE - 1], fillcolor="#1D342F", line_width=0, layer="below")
    fig.add_hline(y=float(np.nanmean(base)), line=dict(color=MUTED, width=1, dash="dot"))
    fig.add_scatter(x=w.start, y=y, mode="lines+markers", line=dict(color=INK, width=2), marker=dict(size=6, color=INK), connectgaps=True,
                    hovertemplate="Week of %{x|%d %b %Y}<br>%{y:.2f}<extra></extra>")
    if change:
        i = change["began"]
        fig.add_scatter(x=w.start[i:], y=y[i:], mode="lines+markers", line=dict(color=HOT, width=3), marker=dict(size=7, color=HOT), connectgaps=True, hoverinfo="skip")
    fig.update_layout(height=230, margin=dict(l=0, r=6, t=8, b=0), showlegend=False, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font=dict(color=MUTED, size=13), dragmode=False)
    fig.update_xaxes(showgrid=False, linecolor=LINE, fixedrange=True, tickformat="%b", automargin=True, tickfont_color=MUTED)
    fig.update_yaxes(gridcolor=LINE, zeroline=False, fixedrange=True, automargin=True, nticks=5, tickfont_color=MUTED)
    return fig


st.title("When did your writing change?")
html('<p class="lead">Add your own journal, notes or chat export. The app learns how you usually write in the first eight weeks, then shows when that changed and stayed changed.</p>')
a, b = st.columns([2.2, 1], vertical_alignment="center")
up = a.file_uploader("Journal (CSV or Excel with date and text) or WhatsApp export (TXT)", type=["csv", "xlsx", "txt"])
if b.button("Try a sample journal", icon=":material/menu_book:", width="stretch"):
    state["sample"] = True
if up:
    state["sample"] = False
st.caption("Use it on your own writing, or with the writer's permission. The file stays in memory and is gone when you close the tab.")

if up or state.get("sample"):
    try:
        d = read.load(up.name, up.getvalue()) if up else read.load(SAMPLE.name, SAMPLE.read_bytes())
    except read.ReadError as err:
        st.error(str(err))
        st.stop()
    people = d.person.value_counts()
    if len(people) > 1:
        who = st.selectbox("Which one is you?", people.index, index=None, format_func=lambda p: f"{p} ({people[p]:,} messages)", placeholder="Choose your name")
        if who is None:
            st.stop()
        d = d[d.person == who].reset_index(drop=True)
    if len(d) < 30:
        st.error(f"Only {len(d)} messages here. At least 30 are needed.")
        st.stop()
    m, w, changes = study(d[["date", "text"]])
    if changes is None:
        st.error(f"This covers {len(w)} weeks. At least {drift.BASE + 3} are needed, because the first {drift.BASE} show what is usual for you.")
        st.stop()
    if up is None:
        st.caption("The sample is the journal of an invented student.")
    if not changes:
        html('<p class="head">No lasting change found</p>')
        st.write(f"Over {len(w)} weeks and {len(d):,} messages, the ups and downs look like ordinary variation.")
    else:
        first = sorted(changes, key=lambda c: c["began"])[(len(changes) - 1) // 2]  # the middle one, so one early wobble does not set the date
        html(f'<p class="head">Something changed around <em>{w.start[first["began"]]:%d %B %Y}</em></p>')
        html("".join(f'<div class="row"><b>{esc(c["what"])}</b><span>began about {w.start[c["began"]]:%d %b %Y}</span><span>{"still so at the end" if c["still"] else "went back to usual later"}</span></div>' for c in changes))
        if any(c["what"] == "more negative" for c in changes):
            st.info("Many things can make writing darker: exams, work, illness, or just the topic. If you have felt low for two weeks or more, talking to someone helps. In India, Tele-MANAS is free at any hour on 14416.", icon=":material/favorite:")
    st.subheader("Week by week")
    html('<p class="lead">The shaded weeks are the ones used as usual for you, and the dotted line is their average. Orange marks a lasting change.</p>')
    cols = st.columns(2)
    for n, k in enumerate(k for k in drift.MEASURES if w[k].notna().sum() >= 3):
        hit = next((c for c in changes if c["measure"] == k), None)
        with cols[n % 2]:
            now, then = np.nanmean(shown(k, w[k][drift.BASE:] if not hit else w[k][hit["began"]:])), np.nanmean(shown(k, w[k][:drift.BASE]))
            f = SCALE[k][1]
            st.markdown(f"**{drift.MEASURES[k]}**  \n{f.format(then)} before, {f.format(now)} {'since the change' if hit else 'after'}, {SCALE[k][2]}")
            st.plotly_chart(line(w, k, hit), width="stretch", key=k, theme=None, config={"displayModeBar": False})
    if changes:
        words = drift.new_words(m, w.start[first["began"]])
        if words:
            st.subheader("Words you use more since then")
            html('<div class="words">' + "".join(f"<span>{esc(x)}<b>{now}</b></span>" for x, now, _ in words) + "</div>")
            st.caption("The number is how often the word appears after the change.")

st.subheader("How far to trust it")
file = Path(__file__).parent / "docs" / "evaluation.json"
if file.exists():
    e = json.loads(file.read_text())
    q, s, l = e["40 messages a week, 0% moved"], e["40 messages a week, 50% moved"], e["15 messages a week, 50% moved"]
    html(f'<p class="lead">Tested on 300 simulated people in each case, built from real tweets. With 40 messages a week, it noticed a strong turn to sad or angry writing in {s["noticed the darker tone"]:.0%} of cases, and raised some alarm for {q["any alarm"]:.0%} of people who had not changed. '
         f'With only 15 messages a week it noticed {l["noticed the darker tone"]:.0%}. It measures words, not health, and it cannot say why something changed.</p>')
footer("Behaviour-Drift-Detector", "Not a medical tool")
