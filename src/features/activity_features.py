from datetime import datetime
from collections import defaultdict

class ActivityFeatureExtractor:
    def __init__(self):
        pass

    def calculate_weekly_stats(self, messages: list) -> dict:
        """Aggregates message metadata into weekly stats."""
        if not messages:
            return {
                "msg_count": 0,
                "avg_length": 0,
                "active_days": 0
            }

        total_len = sum(len(m.get("content", "")) for m in messages)
        
        # Count unique days
        days = set()
        for m in messages:
            ts = datetime.fromisoformat(m["timestamp"])
            days.add(ts.date())

        return {
            "msg_count": len(messages),
            "avg_length": total_len / len(messages),
            "active_days": len(days)
        }
