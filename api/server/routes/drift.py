from fastapi import APIRouter, HTTPException
import pickle
from pathlib import Path
import numpy as np
from src.features.text_features import TextFeatureExtractor
from src.models.temporal_transformer import TemporalDriftDetector
from src.data.anonymizer import Anonymizer

router = APIRouter()
anonymizer = Anonymizer()
MODEL_DIR = Path("demo/models")

@router.get("/{user_id}")
async def get_drift_status(user_id: str, text_sample: str = None):
    # In a real scenario, we'd fetch recent data from DB.
    # Here, we allow passing a sample text to test the model "live" 
    # or we just return the last known state if we had a state DB.
    
    # For the demo, let's simulate checking a new text against the baseline.
    
    hashed_user = anonymizer.hash_user_id(user_id)
    model_path = MODEL_DIR / f"{hashed_user}_model.pkl"
    
    if not model_path.exists():
        # Try unhashed if not found (for demo convenience if user passes hashed ID)
        model_path = MODEL_DIR / f"{user_id}_model.pkl"
        if not model_path.exists():
            raise HTTPException(status_code=404, detail="User model not found")
    
    with open(model_path, "rb") as f:
        detector: TemporalDriftDetector = pickle.load(f)
        
    if not text_sample:
        return {
            "user_id": user_id,
            "status": "unknown", 
            "message": "Provide 'text_sample' query param to test drift."
        }
        
    # Extract features
    extractor = TextFeatureExtractor()
    feats = extractor.extract_features(text_sample)
    vec = [
        feats["sentiment_proxy"],
        feats["aggression_proxy"],
        feats["loneliness_proxy"]
    ]
    
    result = detector.detect_drift(vec)
    
    # Add explainability
    explanation = []
    if result["status"] in ["warning", "critical"]:
        if feats["aggression_proxy"] > 0:
            explanation.append("Detected aggressive keywords.")
        if feats["loneliness_proxy"] > 0:
            explanation.append("Detected loneliness keywords.")
        if abs(feats["sentiment_proxy"]) > 2:
            explanation.append("High sentiment volatility.")
            
    return {
        "user_id": user_id,
        "drift_result": result,
        "features": feats,
        "explanation": explanation
    }
