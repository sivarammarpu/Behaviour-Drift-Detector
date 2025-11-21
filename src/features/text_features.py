import numpy as np
import re

class TextFeatureExtractor:
    def __init__(self, use_mock_embedding=True):
        self.use_mock_embedding = use_mock_embedding
        if not use_mock_embedding:
            try:
                from sentence_transformers import SentenceTransformer
                self.model = SentenceTransformer('all-MiniLM-L6-v2')
            except ImportError:
                print("Warning: sentence-transformers not found. Using mock embeddings.")
                self.use_mock_embedding = True

    def get_embedding(self, text: str) -> np.ndarray:
        if self.use_mock_embedding:
            # Return a random vector of size 384 (standard for MiniLM)
            # In a real mock, we might hash the text to get a deterministic vector
            np.random.seed(len(text)) 
            return np.random.rand(384).tolist()
        else:
            return self.model.encode(text).tolist()

    def extract_features(self, text: str) -> dict:
        """Extracts scalar features from text."""
        words = text.split()
        return {
            "char_count": len(text),
            "word_count": len(words),
            "avg_word_length": sum(len(w) for w in words) / len(words) if words else 0,
            "sentiment_proxy": self._simple_sentiment(text),
            "aggression_proxy": self._simple_keyword_match(text, ["hate", "stupid", "idiot", "kill", "angry"]),
            "loneliness_proxy": self._simple_keyword_match(text, ["alone", "sad", "miss", "nobody", "depressed"])
        }

    def _simple_sentiment(self, text: str) -> float:
        # Very basic heuristic for demo purposes
        positive = ["good", "great", "happy", "love", "excellent"]
        negative = ["bad", "sad", "hate", "terrible", "awful"]
        score = 0
        text_lower = text.lower()
        for w in positive:
            if w in text_lower: score += 1
        for w in negative:
            if w in text_lower: score -= 1
        return score

    def _simple_keyword_match(self, text: str, keywords: list) -> int:
        text_lower = text.lower()
        count = 0
        for k in keywords:
            if k in text_lower:
                count += 1
        return count
