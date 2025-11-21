import numpy as np
from collections import deque

class TemporalDriftDetector:
    def __init__(self, window_size=4, threshold=2.0):
        self.window_size = window_size
        self.threshold = threshold
        self.history = deque(maxlen=window_size)
        self.baseline_mean = None
        self.baseline_std = None

    def update_baseline(self, vectors: list):
        """Updates the baseline statistics from a list of historical vectors."""
        if not vectors:
            return
        matrix = np.array(vectors)
        self.baseline_mean = np.mean(matrix, axis=0)
        self.baseline_std = np.std(matrix, axis=0) + 1e-6 # Avoid div by zero

    def detect_drift(self, current_vector: list) -> dict:
        """Detects drift for a single time step vector."""
        if self.baseline_mean is None:
            return {"drift_score": 0.0, "status": "safe", "details": "No baseline"}

        curr = np.array(current_vector)
        # Z-score distance
        z_scores = np.abs((curr - self.baseline_mean) / self.baseline_std)
        mean_z = np.mean(z_scores)
        
        status = "safe"
        if mean_z > self.threshold * 1.5:
            status = "critical"
        elif mean_z > self.threshold:
            status = "warning"

        return {
            "drift_score": float(mean_z),
            "status": status,
            "details": f"Z-score: {mean_z:.2f}"
        }
