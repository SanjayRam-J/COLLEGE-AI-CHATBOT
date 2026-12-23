import json
import logging

import faiss

from config import (
    CHUNK_OVERLAP,
    CHUNK_SIZE,
    CHUNKS_PATH,
    DATA_DIR,
    FAISS_INDEX_PATH,
    TOP_K,
    VECTORSTORE_DIR,
)
from src.document_loader import load_documents
from src.embeddings import Embedder
from src.text_splitter import split_documents

logger = logging.getLogger(__name__)


def _data_signature():
    """Fingerprint of the PDFs, so the index rebuilds when they change."""
    parts = []
    for pdf in sorted(DATA_DIR.glob("*.pdf")):
        stat = pdf.stat()
        parts.append(f"{pdf.name}:{stat.st_size}:{int(stat.st_mtime)}")
    return "|".join(parts) + f"|{CHUNK_SIZE}|{CHUNK_OVERLAP}"


class Retriever:
    def __init__(self):
        self.embedder = Embedder()
        self.index = None
        self.chunks = []
        self._load_or_build()

    def _load_or_build(self):
        signature = _data_signature()

        if FAISS_INDEX_PATH.exists() and CHUNKS_PATH.exists():
            try:
                saved = json.loads(CHUNKS_PATH.read_text(encoding="utf-8"))
                if saved.get("signature") == signature:
                    self.index = faiss.read_index(str(FAISS_INDEX_PATH))
                    self.chunks = saved["chunks"]
                    logger.info("Loaded vectorstore (%d chunks)", len(self.chunks))
                    return
                logger.info("PDFs changed, rebuilding vectorstore")
            except Exception:
                logger.exception("Could not load vectorstore, rebuilding")

        self._build(signature)

    def _build(self, signature):
        documents = load_documents(DATA_DIR)
        self.chunks = split_documents(documents, CHUNK_SIZE, CHUNK_OVERLAP)

        if not self.chunks:
            raise ValueError("No text could be extracted from the PDFs.")

        logger.info("Embedding %d chunks...", len(self.chunks))
        vectors = self.embedder.embed_texts([c["text"] for c in self.chunks])

        self.index = faiss.IndexFlatIP(vectors.shape[1])
        self.index.add(vectors)

        VECTORSTORE_DIR.mkdir(parents=True, exist_ok=True)
        faiss.write_index(self.index, str(FAISS_INDEX_PATH))
        CHUNKS_PATH.write_text(
            json.dumps({"signature": signature, "chunks": self.chunks}),
            encoding="utf-8",
        )
        logger.info("Vectorstore built and saved")

    def retrieve(self, query, k=TOP_K):
        """Return the top-k chunks (with a 'score') for the query."""
        query_vec = self.embedder.embed_query(query)
        scores, ids = self.index.search(query_vec, min(k, len(self.chunks)))

        results = []
        for score, idx in zip(scores[0], ids[0]):
            if idx == -1:
                continue
            chunk = dict(self.chunks[idx])
            chunk["score"] = float(score)
            results.append(chunk)
        return results