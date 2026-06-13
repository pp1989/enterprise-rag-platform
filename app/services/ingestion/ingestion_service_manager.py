from app.storage.s3_service import S3Service
from app.storage.cloud_auth_service import CloudAuthService
from app.repositories.document_repository import DocumentRepository
from app.services.ingestion.chunking_service import chunk_document
# from app.services.ingestion.chunking_service import Chunk
from app.services.ingestion.embedding_service import EmbeddingService
from app.services.ingestion.vector_service import VectorService
from app.core.config import settings
from app.services.ingestion.embedding_service import OpenAIEmbeddingService
from app.services.ingestion.embedding_service import GoogleGeminiEmbeddingService
from app.services.ingestion.pdf_extraction_service import PDFExtractionService
from app.services.ingestion.vector_service import PineConeVectorService

# Using the Chunk class as the ChunkingService factory
# ChunkingService = Chunk



class IngestionServiceManager:
    def __init__(self, db):
        self.s3_service = S3Service()
        self.db = db
        self.document_repo = DocumentRepository(db) 
        # self.chunker = Chunk(text="", index=0) # Using the Chunk class as a simple
        # self.chunker = ChunkingService()
        # self.openai_embedding_service = OpenAIEmbeddingService(settings.OPENAI_API_KEY)
        self.gemini_embedding_service = GoogleGeminiEmbeddingService(api_key=settings.GEMINI_API_KEY)
        self.pinecone_vector_store = PineConeVectorService()
        self.pdf_extractor = PDFExtractionService()
        

    async def process(self, document_id):

        document =  self.document_repo.get_document(document_id)

        print(f"Processing document: {document_id}") 
        file_ReadableText = self.s3_service.download_file(
            document.file_url
        )
        # print(f"Downloaded file bytes: {len(file_ReadableText)} bytes") 
        # text = self.pdf_extractor.extract_text_from_pdf(
        #     file_ReadableText
        # )
        print(f"Extracted text: {len(file_ReadableText)} characters")
        chunks = chunk_document(file_ReadableText, method="size")
        print(f"Document text chunked into {len(chunks)} chunks.")
        # embeddings = self.openai_embedding_service.embed_texts(file_ReadableText)
        embeddings = self.gemini_embedding_service.embed_texts(chunks)
        print(f"Generated embeddings:=> {len(embeddings)}")
        addedVectors = self.pinecone_vector_store.upsert_chunks(
            chunks,
            embeddings,
            document_id
        )
        print(f"Upserted {addedVectors} vectors into vector store.")
        
        
        
# """Ingestion service manager

# Provides a simple in-memory manager to register data sources and ingest
# content from local files or URLs. This is intended as a lightweight service
# usable in tests and small demos.

# Features:
# - register and unregister sources
# - ingest from local file path or http/https URL
# - track ingestion status and errors
# """
# from __future__ import annotations

# import hashlib
# import logging
# import os
# from dataclasses import dataclass, field
# from datetime import datetime
# from pathlib import Path
# from typing import Dict, Optional

# try:
#     import requests
# except Exception:  # pragma: no cover - requests not available
#     requests = None

# LOG = logging.getLogger(__name__)


# @dataclass
# class SourceRecord:
#     id: str
#     name: str
#     type: str  # e.g. "file" or "url"
#     spec: str  # original path or url
#     created_at: datetime = field(default_factory=datetime.utcnow)


# @dataclass
# class IngestStatus:
#     source_id: str
#     last_run: Optional[datetime] = None
#     success: Optional[bool] = None
#     message: Optional[str] = None
#     bytes_processed: int = 0


# class IngestionServiceManager:
#     """Simple ingestion manager.

#     This class keeps an in-memory registry of sources and simple status
#     information. Ingested content is stored under a provided `storage_dir`.
#     """

#     def __init__(self, storage_dir: Optional[str] = None):
#         self._sources: Dict[str, SourceRecord] = {}
#         self._status: Dict[str, IngestStatus] = {}
#         self.storage_dir = Path(storage_dir or os.path.join(os.getcwd(), "ingested"))
#         self.storage_dir.mkdir(parents=True, exist_ok=True)
#         LOG.debug("IngestionServiceManager initialized, storage=%s", str(self.storage_dir))

#     def _make_id(self, spec: str) -> str:
#         return hashlib.sha1(spec.encode("utf-8")).hexdigest()

#     def register_source(self, name: str, spec: str, type_: Optional[str] = None) -> str:
#         """Register a new source. Returns source id."""
#         if not type_:
#             type_ = "url" if spec.startswith("http://") or spec.startswith("https://") else "file"
#         sid = self._make_id(f"{type_}:{spec}")
#         rec = SourceRecord(id=sid, name=name, type=type_, spec=spec)
#         self._sources[sid] = rec
#         self._status.setdefault(sid, IngestStatus(source_id=sid))
#         LOG.info("Registered source %s (%s)", name, sid)
#         return sid

#     def unregister_source(self, source_id: str) -> bool:
#         """Unregister source by id. Returns True if removed."""
#         removed = self._sources.pop(source_id, None) is not None
#         self._status.pop(source_id, None)
#         LOG.info("Unregistered source %s, removed=%s", source_id, removed)
#         return removed

#     def list_sources(self) -> Dict[str, SourceRecord]:
#         return dict(self._sources)

#     def get_status(self, source_id: str) -> Optional[IngestStatus]:
#         return self._status.get(source_id)

#     def ingest(self, source_id: str) -> IngestStatus:
#         """Perform ingestion for registered source. Reads local file or fetches
#         URL and writes a copy into storage_dir. Returns an IngestStatus object.
#         """
#         if source_id not in self._sources:
#             raise KeyError(f"unknown source_id: {source_id}")

#         rec = self._sources[source_id]
#         st = self._status.setdefault(source_id, IngestStatus(source_id=source_id))
#         st.last_run = datetime.utcnow()
#         st.success = False
#         st.message = None
#         st.bytes_processed = 0

#         try:
#             if rec.type == "file":
#                 path = Path(rec.spec)
#                 if not path.exists():
#                     raise FileNotFoundError(f"file not found: {rec.spec}")
#                 content = path.read_bytes()
#             elif rec.type == "url":
#                 if requests is None:
#                     raise RuntimeError("requests library is required to ingest URLs")
#                 resp = requests.get(rec.spec, stream=True, timeout=30)
#                 resp.raise_for_status()
#                 content = resp.content
#             else:
#                 raise ValueError(f"unsupported source type: {rec.type}")

#             target = self.storage_dir / f"{source_id}.bin"
#             target.write_bytes(content)
#             st.bytes_processed = len(content)
#             st.success = True
#             st.message = f"wrote {target} ({st.bytes_processed} bytes)"
#             LOG.info("Ingested source %s -> %s (%d bytes)", source_id, target, st.bytes_processed)
#         except Exception as e:  # pragma: no cover - bubble up status
#             st.success = False
#             st.message = str(e)
#             LOG.exception("Failed to ingest %s: %s", source_id, e)

#         return st


# __all__ = ["IngestionServiceManager", "SourceRecord", "IngestStatus"]
