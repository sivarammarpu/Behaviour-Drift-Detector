import argparse
import json
import pickle
from pathlib import Path
import numpy as np
from src.features.text_features import TextFeatureExtractor
from src.models.temporal_transformer import TemporalDriftDetector

def train_baseline(data_dir: str, output_dir: str):
    data_path = Path(data_dir)
    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)

    print(f"Loading data from {data_path}...")
    with open(data_path / "messages.json", "r") as f:
        messages = json.load(f)

    # Group by user
    user_msgs = {}
    for m in messages:
        uid = m["user_id"]
        if uid not in user_msgs:
            user_msgs[uid] = []
        user_msgs[uid].append(m)

    extractor = TextFeatureExtractor()
    
    print("Training baselines...")
    for uid, msgs in user_msgs.items():
        # Sort by time
        msgs.sort(key=lambda x: x["timestamp"])
        
        # Use first 4 weeks as baseline
        # For simplicity, we just take the first 30% of messages as baseline
        split_idx = int(len(msgs) * 0.3)
        baseline_msgs = msgs[:split_idx]
        
        # Extract features for baseline
        baseline_vectors = []
        for m in baseline_msgs:
            feats = extractor.extract_features(m["content"])
            # Vectorize: [sentiment, aggression, loneliness]
            vec = [
                feats["sentiment_proxy"],
                feats["aggression_proxy"],
                feats["loneliness_proxy"]
            ]
            baseline_vectors.append(vec)
            
        # Create and fit detector
        detector = TemporalDriftDetector()
        detector.update_baseline(baseline_vectors)
        
        # Save detector
        with open(out_path / f"{uid}_model.pkl", "wb") as f:
            pickle.dump(detector, f)
            
    print(f"Saved baseline models to {out_path}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=str, default="demo/demo_data")
    parser.add_argument("--output", type=str, default="demo/models")
    args = parser.parse_args()
    
    train_baseline(args.data, args.output)
