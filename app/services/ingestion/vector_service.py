"""Simple in-memory vector service for ingestion and search.

Provides a small, dependency-light implementation suitable for tests
or local development. Implements upsert, search (by cosine similarity),
and delete operations. Embeddings are produced by a pluggable
EmbeddingProvider; a deterministic fallback is provided when no
provider is given.
"""
from __future__ import annotations

from dataclasses import dataclass
import traceback
from typing import Callable, Dict, Iterable, List, Optional, Sequence, Tuple
import hashlib
from jmespath.ast import index
import numpy as np
from openai import embeddings
from app.core.config import settings
from pinecone import Pinecone
from typing import List

def _norm(v: np.ndarray) -> np.ndarray:
    n = np.linalg.norm(v, axis=1, keepdims=True)
    n[n == 0] = 1.0
    return v / n


class EmbeddingProvider:
    """Abstract embedding provider. Implement embed(texts) -> np.ndarray."""

    def embed(self, texts: Sequence[str]) -> np.ndarray:
        raise NotImplementedError


class DeterministicFallbackEmbedding(EmbeddingProvider):
    """Deterministic pseudo-embeddings based on sha256 hashing.

    Produces low-dimensional (default 128) float vectors in [-1,1].
    """

    def __init__(self, dim: int = 128):
        self.dim = dim

    def embed(self, texts: Sequence[str]) -> np.ndarray:
        out = np.empty((len(texts), self.dim), dtype=np.float32)
        for i, t in enumerate(texts):
            h = hashlib.sha256(t.encode("utf-8")).digest()
            # expand hash to needed dims
            vals = []
            j = 0
            while len(vals) < self.dim:
                b = h[j % len(h)]
                vals.append(((b / 255.0) * 2.0) - 1.0)
                j += 1
            out[i] = np.array(vals[: self.dim], dtype=np.float32)
        return _norm(out)


@dataclass
class StoredVector:
    id: str
    vector: np.ndarray
    metadata: Optional[dict] = None


class VectorService:
    """In-memory vector service.

    Methods:
      - upsert(items): add or replace vectors
      - search(query_text or query_vector, top_k)
      - delete(ids)
    """

    def __init__(self, embedding_provider: Optional[EmbeddingProvider] = None):
        self.embedding_provider = (
            embedding_provider if embedding_provider is not None else DeterministicFallbackEmbedding()
        )
        self._store: Dict[str, StoredVector] = {}

    def upsert(self, ids: Sequence[str], texts: Sequence[str], metadatas: Optional[Sequence[dict]] = None) -> None:
        print(f"Embedding provider produced test vectors: {len(texts)}" )
        print(f"Embedding provider produced test ids: {len(ids)}" )
        vectors = self.embedding_provider.embed(list(texts))
        print(f"Embedding provider produced vectors of shape: {vectors.shape}" )
        for i, id_ in enumerate(ids):
            meta = None
            if metadatas is not None:
                meta = metadatas[i]
            self._store[id_] = StoredVector(id=id_, vector=vectors[i], metadata=meta)

    def upsert_vectors(self, items: Sequence[Tuple[str, np.ndarray, Optional[dict]]]) -> None:
        for id_, vec, meta in items:
            v = np.asarray(vec, dtype=np.float32)
            if v.ndim == 1:
                v = v / (np.linalg.norm(v) or 1.0)
            self._store[id_] = StoredVector(id=id_, vector=v, metadata=meta)

    def search(self, query: Optional[str] = None, query_vector: Optional[np.ndarray] = None, top_k: int = 5) -> List[Tuple[str, float, Optional[dict]]]:
        if query_vector is None:
            if query is None:
                raise ValueError("either query or query_vector must be provided")
            qv = self.embedding_provider.embed([query])[0]
        else:
            qv = np.asarray(query_vector, dtype=np.float32)
            qv = qv / (np.linalg.norm(qv) or 1.0)

        if not self._store:
            return []

        ids = []
        matrix = []
        metas = []
        for id_, sv in self._store.items():
            ids.append(id_)
            matrix.append(sv.vector)
            metas.append(sv.metadata)

        mat = np.vstack(matrix)
        mat = _norm(mat)
        scores = (mat @ qv).astype(float)  # cosine similarity
        # higher is better
        idx = np.argsort(-scores)[:top_k]
        results = [(ids[i], float(scores[i]), metas[i]) for i in idx]
        return results

    def delete(self, ids: Iterable[str]) -> None:
        for id_ in ids:
            self._store.pop(id_, None)

    def clear(self) -> None:
        self._store.clear()

# class PineConeVectorService(VectorService):
#     """PineCone vector service implementation."""
#     from pinecone import Pinecone
# from typing import List

class PineConeVectorService:
    try:
        def __init__(self):
            pc = Pinecone(api_key=settings.PINECONE_API_KEY)
            self.index = pc.Index(settings.PINECONE_INDEX_NAME)

        def upsert_chunks(
            self,
            chunks: List[str],
            embeddings: List[List[float]],
            document_id: str
        ):
            vectors = []
        
            for i, (chunk, embedding) in enumerate(zip(chunks, embeddings) ):
            # print(f"Check type: {type(chunks[0])}")
            # print( f"Check chunk: {chunks[0]}" )
                print(
                    f"Iteration={i}, "
                    f"chunk_type={type(chunk)}, "
                    f"embedding_type={type(embedding)}"
                    )
            vectors.append(
                {   
                    "id": f"{document_id}_{i}",
                    "values": embedding,
                    "metadata": {
                        "document_id": document_id,
                        "chunk_index": i,
                        "text": chunk.text
                    }
                }
            )
        # print(f"Prepared {len(vectors)} vectors for upsert.")
        # print(f"Prepared vectors: {vectors}")
        # self.index.upsert(vectors=vectors)
    except Exception as e:
     print(f"Error initializing PineConeVectorService: {e}")
     traceback.print_exc()
     raise    

    def search(
        self,
        query_embedding: List[float],
        top_k: int = 3
    ):

        result = self.index.query(
            vector=query_embedding,
            top_k=top_k,
            include_metadata=True
        )
        return result

    def delete_document(
        self,
        document_id: str
    ):

        self.index.delete(
            filter={
                "document_id": document_id
            }
        )

    # def __init__(self, embedding_provider: Optional[EmbeddingProvider] = None, pinecone_client=None, index_name: str = "default-index"):
    #     super().__init__(embedding_provider)
    #     self.pinecone_client = pinecone_client
    #     self.index_name = index_name
    #     pc = Pinecone(api_key=settings.PINECONE_API_KEY )
    #     self.index = pc.Index(settings.PINECONE_INDEX)
        # Initialize PineCone index here if needed
        
    # def upsert(self, ids: Sequence[str], texts: Sequence[str], metadatas: Optional[Sequence[dict]] = None) -> None:
    #     self.index.upsert(index_name=self.index_name, items=texts)    
        # index.upsert(vectors=[
        #     {
        #         "id": id_,
        #         "values": texts,
        #         "metadata": meta if metadatas is not None else None
        #     }
        #     for id_, text, meta in zip(ids, texts, metadatas or [None] * len(ids))
        # ])

        # vectors = self.embedding_provider.embed(list(texts))
        # items = []
        # for i, id_ in enumerate(ids):
        #     meta = None
        #     if metadatas is not None:
        #         meta = metadatas[i]
        #     items.append((id_, vectors[i], meta))
        # Upsert to PineCone
        # self.pinecone_client.upsert(index_name=self.index_name, items=items)    



__all__ = ["VectorService", "EmbeddingProvider", "DeterministicFallbackEmbedding", "StoredVector", "PineConeVectorService"]
