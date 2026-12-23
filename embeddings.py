import numpy as np
from sentence_transformers import SentenceTransformer

from config import EMBEDDING_MODEL


class Embedder:
    """Wraps a sentence-transformers model. Vectors are L2-normalised, so
    inner product equals cosine similarity."""

    def __init__(self, model_name=EMBEDDING_MODEL):
        self.model = SentenceTransformer(model_name)

    def embed_texts(self, texts, batch_size=32):
        vectors = self.model.encode(
            texts,
            batch_size=batch_size,
            show_progress_bar=len(texts) > 100,
            normalize_embeddings=True,
        )
        return np.asarray(vectors, dtype="float32")

    def embed_query(self, query):
        return self.embed_texts([query])