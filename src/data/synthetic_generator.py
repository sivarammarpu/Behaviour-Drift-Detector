import argparse
import json
import random
import uuid
from datetime import datetime, timedelta
from pathlib import Path

# Simple word lists to simulate personality dimensions
AGGRESSIVE_WORDS = ["hate", "stupid", "idiot", "fight", "angry", "kill", "worst", "shut up"]
LONELY_WORDS = ["alone", "sad", "miss", "nobody", "quiet", "empty", "depressed", "isolated"]
CONFIDENT_WORDS = ["sure", "definitely", "great", "accomplished", "proud", "strong", "leader"]
NEUTRAL_WORDS = ["the", "is", "at", "which", "on", "today", "went", "saw", "food", "weather"]

class SyntheticGenerator:
    def __init__(self, n_users=10, weeks=12):
        self.n_users = n_users
        self.weeks = weeks
        self.output_dir = Path("demo/demo_data")
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def generate_message(self, drift_type=None, intensity=0.0):
        """Generates a message with optional drift intensity."""
        words = NEUTRAL_WORDS.copy()
        
        if drift_type == "aggression":
            # Inject aggressive words based on intensity
            n_inject = int(intensity * 5)
            words.extend(random.choices(AGGRESSIVE_WORDS, k=n_inject))
        elif drift_type == "loneliness":
            n_inject = int(intensity * 5)
            words.extend(random.choices(LONELY_WORDS, k=n_inject))
        
        # Shuffle and form a sentence
        random.shuffle(words)
        length = random.randint(5, 15)
        sentence = " ".join(words[:length]) + "."
        return sentence

    def generate(self):
        users = []
        all_messages = []

        print(f"Generating data for {self.n_users} users over {self.weeks} weeks...")

        for _ in range(self.n_users):
            user_id = str(uuid.uuid4())
            drift_type = random.choice(["aggression", "loneliness", None])
            
            user_meta = {
                "id": user_id,
                "consent_status": True,
                "consent_date": datetime.now().isoformat(),
                "drift_scenario": drift_type
            }
            users.append(user_meta)

            start_date = datetime.now() - timedelta(weeks=self.weeks)

            for w in range(self.weeks):
                week_date = start_date + timedelta(weeks=w)
                
                # Calculate drift intensity (0.0 to 1.0)
                # Drift starts happening after week 4
                intensity = 0.0
                if drift_type and w > 4:
                    intensity = min(1.0, (w - 4) * 0.15)

                # Generate 5-10 messages per week per user
                n_msgs = random.randint(5, 10)
                for _ in range(n_msgs):
                    msg_time = week_date + timedelta(days=random.randint(0, 6), hours=random.randint(0, 23))
                    text = self.generate_message(drift_type, intensity)
                    
                    all_messages.append({
                        "id": str(uuid.uuid4()),
                        "user_id": user_id,
                        "timestamp": msg_time.isoformat(),
                        "content": text,
                        "source": "text",
                        "is_encrypted": False # For demo purposes, we keep it plain
                    })

        # Save to files
        with open(self.output_dir / "users.json", "w") as f:
            json.dump(users, f, indent=2)
        
        with open(self.output_dir / "messages.json", "w") as f:
            json.dump(all_messages, f, indent=2)

        print(f"Saved {len(users)} users and {len(all_messages)} messages to {self.output_dir}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--n_users", type=int, default=10)
    parser.add_argument("--weeks", type=int, default=12)
    args = parser.parse_args()

    gen = SyntheticGenerator(args.n_users, args.weeks)
    gen.generate()
