# Behaviour Drift Detector

Add your own journal, notes or WhatsApp export and see whether the way you write changed, when it began, and whether it lasted.

**Live app: https://sivaram-behaviour-drift.streamlit.app**

![Screenshot](docs/screenshot.png)

It follows five things week by week: the tone of the words, words per message, talk about oneself, writing at night, and messages a day. It is for your own writing, or with the writer's permission. It is not a medical tool and it cannot say why something changed.

## How it works

1. The first eight weeks show what is usual for you.
2. Each later week is compared with that. The difference is measured against what chance would give for that number of messages, so a quiet week cannot shout.
3. Small differences in one direction add up (a CUSUM chart). One bad week does not raise an alarm. A change that stays does.
4. It then lists the words you use clearly more often since the change.

## How well it works

People were simulated with real messages: 20,000 tweets labelled by feeling, from [dair-ai/emotion](https://huggingface.co/datasets/dair-ai/emotion). Each row is 300 people over 20 weeks. From week 10, the given share of their messages moves to sadness or anger. Settings were chosen on other simulated people.

| Messages a week | Share that moved | Darker tone noticed | Any alarm |
|---|---|---|---|
| 40 | 0% | 0% | 7% (false alarms) |
| 40 | 30% | 29% | 34% |
| 40 | 50% | 70% | 72% |
| 40 | 70% | 93% | 94% |
| 15 | 0% | 0% | 5% (false alarms) |
| 15 | 50% | 32% | 37% |
| 15 | 70% | 67% | 69% |

A noticed change took about 5 to 8 weeks to confirm. Small changes and short files are often missed. Simulated people are simpler than real ones, so expect less on real data.

## Run it

```bash
git clone https://github.com/sivarammarpu/Behaviour-Drift-Detector
cd Behaviour-Drift-Detector
pip install -r requirements.txt
streamlit run streamlit_app.py
```

## Limits

- Tone and self-talk read English. For other languages, only length, night and frequency mean something.
- Tone comes from [VADER](https://github.com/cjhutto/vaderSentiment), a word list. It misses sarcasm and context.
- It needs at least 11 weeks.

Built by [Sivaram Marpu](https://github.com/sivarammarpu).
