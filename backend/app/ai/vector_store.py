"""
FAISS-backed vector store for semantic search, persisted to S3.

Architecture note (also called out in Phase 1 docs): this is an MVP-scale
choice. FAISS is a library, not a service — there's no running server, no
concurrent-write coordination. We handle that by loading the index fresh in
each Celery worker task and rewriting the whole file back to S3 after an
update. This is correct and simple up to tens of thousands of vectors, and
is a documented, explicit place to graduate to pgvector or a hosted vector
DB (Pinecone/Weaviate) once index size or write concurrency grows past what
a "load whole file, mutate, save whole file" pattern can handle.

We also keep a parallel id-mapping list (extraction_id per row) since FAISS
indexes are just arrays of vectors with no concept of a document's identity.
"""
import io
import json
import logging
import threading

import faiss
import numpy as np

from app.ai.embeddings import EMBEDDING_DIM
from app.utils.s3_client import s3_client

logger = logging.getLogger(__name__)

INDEX_S3_KEY = "vector-index/faiss.index"
ID_MAP_S3_KEY = "vector-index/id_map.json"

# A single process-wide lock: FAISS index objects are not thread-safe for
# concurrent writes, and within one Celery worker process multiple task
# threads could otherwise race on load-mutate-save.
_lock = threading.Lock()


class VectorStore:
    def __init__(self):
        self._index: faiss.Index | None = None
        self._id_map: list[str] = []  # position i in index -> extraction_id

    def _load(self) -> None:
        try:
            buffer = io.BytesIO()
            s3_client.download_fileobj(INDEX_S3_KEY, buffer)
            buffer.seek(0)
            self._index = faiss.deserialize_index(np.frombuffer(buffer.read(), dtype="uint8"))

            id_buffer = io.BytesIO()
            s3_client.download_fileobj(ID_MAP_S3_KEY, id_buffer)
            self._id_map = json.loads(id_buffer.getvalue().decode("utf-8"))
        except Exception:
            # No index yet (first run) — start fresh. IndexFlatIP does exact
            # inner-product search; fine at MVP scale, no approximate-search
            # tuning needed.
            logger.info("vector_store.no_existing_index_found_starting_fresh")
            self._index = faiss.IndexFlatIP(EMBEDDING_DIM)
            self._id_map = []

    def _save(self) -> None:
        serialized = faiss.serialize_index(self._index)
        s3_client.upload_fileobj(io.BytesIO(serialized.tobytes()), INDEX_S3_KEY, "application/octet-stream")
        s3_client.upload_fileobj(
            io.BytesIO(json.dumps(self._id_map).encode("utf-8")), ID_MAP_S3_KEY, "application/json"
        )

    def add(self, extraction_id: str, vector: np.ndarray) -> None:
        with _lock:
            self._load()
            self._index.add(vector.reshape(1, -1))
            self._id_map.append(extraction_id)
            self._save()

    def search(self, query_vector: np.ndarray, top_k: int = 10) -> list[tuple[str, float]]:
        with _lock:
            self._load()
            if self._index.ntotal == 0:
                return []
            scores, indices = self._index.search(query_vector.reshape(1, -1), min(top_k, self._index.ntotal))
            results = []
            for score, idx in zip(scores[0], indices[0]):
                if idx == -1:
                    continue
                results.append((self._id_map[idx], float(score)))
            return results


vector_store = VectorStore()
