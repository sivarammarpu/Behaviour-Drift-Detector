"""Writes the sample journal. The person is invented. From week 12 the entries turn darker, later and shorter."""
import csv
import random
from datetime import datetime, timedelta

GOOD = ["Finished the lab work early and had tea with friends.", "Good class today, I finally understood recursion.", "Played cricket in the evening, we won by two wickets!",
        "Amma called, she was happy about my marks.", "Read forty pages of the novel before sleeping. Loving it.", "Cooked lemon rice for my roommates and they liked it.",
        "Long walk by the lake with Arun, talked about our project ideas.", "The library was quiet and I got a lot done.", "Helped a junior with her assignment, felt nice.",
        "Project demo went well, the professor smiled for once.", "Watched a funny film with everyone in the common room.", "Nice breeze today, sat outside and sketched for an hour."]
PLAIN = ["Classes till four, then groceries.", "Laundry and some reading, nothing special.", "Rain all day so we stayed in and played cards.", "Bus was late again, reached just in time.", "Wrote the report for Monday.", "Cleaned the room and fixed the cycle."]
LOW = ["Couldn't sleep again.", "I skipped class, I was too tired.", "I feel useless, the project is going nowhere.", "I did not talk to anyone today.", "Bad marks. I failed the test.", "I missed dinner, no energy.",
       "I keep worrying about the placement test.", "I am tired of this and I feel alone.", "Headache and no sleep. I hate this week.", "I should call Arun but I can't.", "Everything feels heavy. Awful day.", "I lost my notes and I felt stupid."]
rng, rows = random.Random(4), []
start = datetime(2026, 6, 1)
for week in range(22):
    low = 0 if week < 11 else .75
    for _ in range(rng.randint(8, 12) if week < 11 else rng.randint(6, 10)):
        sad = rng.random() < low
        when = start + timedelta(days=7 * week + rng.randrange(7), hours=rng.choice([0, 1, 2, 23]) if sad and rng.random() < .6 else rng.randint(17, 22), minutes=rng.randrange(60))
        rows.append((when, rng.choice(LOW) if sad else rng.choice(GOOD + PLAIN) + (" " + rng.choice(PLAIN) if rng.random() < .4 else "")))
with open("samples/journal.csv", "w", newline="", encoding="utf-8") as f:
    out = csv.writer(f)
    out.writerow(["date", "text"])
    out.writerows((w.strftime("%Y-%m-%d %H:%M"), t) for w, t in sorted(rows))
