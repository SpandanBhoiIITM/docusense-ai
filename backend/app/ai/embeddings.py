"""
Text -> vector embeddings, via Gemini's embedding endpoint.

Kept as a separate module from vector_store.py: this one only knows how to
turn text into numbers; vector_store.py only knows how to index/query numbers.
Neither needs to know the other exists, which means we could swap the
embedding model (e.g. to a local sentence-transformers model) without
touching FAISS code at all.
"""
import logging

import numpy as np
from google import genai
from tenacity import retry, stop_after_attempt, wait_exponential

from app.config.settings import settings

logger = logging.getLogger(__name__)

_client = genai.Client(api_key=settings.GEMINI_API_KEY)
EMBEDDING_MODEL = "gemini-embedding-001"
EMBEDDING_DIM = 768  # must match FAISS index dimension in vector_store.py


@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
def embed_text(text: str) -> np.ndarray:
    """
    Returns a normalized float32 vector. We truncate to ~8000 chars — enough
    to capture a document's semantic content for similarity search without
    paying embedding cost/latency on extremely long documents where the
    marginal value of extra tokens toward "what is this document about" is low.
    """
    sample = text[:8000] if text else ""
    if not sample.strip():
        return np.zeros(EMBEDDING_DIM, dtype="float32")

    result = _client.models.embed_content(
        model=EMBEDDING_MODEL,
        contents=sample,
        config={"output_dimensionality": EMBEDDING_DIM},
    )
    vector = np.array(result.embeddings[0].values, dtype="float32")
    # Normalize so FAISS inner-product search behaves like cosine similarity —
    # cheaper at query time than computing cosine similarity manually per pair.
    norm = np.linalg.norm(vector)
    return vector / norm if norm > 0 else vector
