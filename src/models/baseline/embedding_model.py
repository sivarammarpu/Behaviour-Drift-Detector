from src.features.text_features import TextFeatureExtractor

class EmbeddingModel:
    def __init__(self):
        self.extractor = TextFeatureExtractor()

    def encode(self, texts: list) -> list:
        """Encodes a list of texts into embeddings."""
        return [self.extractor.get_embedding(t) for t in texts]
