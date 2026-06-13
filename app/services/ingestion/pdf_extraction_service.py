from app.storage.s3_service import S3Service
from app.core.config import get_settings
from app.core.logging import logger
from app.services.ingestion.chunking_service import Chunk

settings = get_settings()
class PDFExtractionService:
    def __init__(self, file_path=None):
        self.chunker = Chunk(text="", index=0)
        self.s3_service = S3Service()
    def extract_text_from_pdf(self, docs, chunk_size=None):
        try:
            print("Extracting text from PDF file")
            text_parts = []
            for page in docs:
                # page may be a page object with get_text(), a str, or raw bytes
                if hasattr(page, "get_text"):
                    text_parts.append(page.get_text())
                elif isinstance(page, (bytes, bytearray)):
                    # try to decode raw bytes; PDFs may include binary streams
                    try:
                        decoded = page.decode("utf-8")
                    except Exception:
                        decoded = page.decode("latin-1", errors="replace")
                    text_parts.append(decoded)
                else:
                    text_parts.append(str(page))

            full_text = "".join(text_parts)
            print(f"Extracted full text length: {len(full_text)} characters")
            # use chunker to split text; default chunk_size if not provided
            size = chunk_size or 1000
            try:
                chunked = self.chunker.chunk_text_by_size(full_text, chunk_size=size, overlap=100)
                print(f"Chunked text into {len(chunked)} chunks with size {size}")
                return chunked
            except Exception:
                # fallback: return raw full text as single chunk
                return [full_text]
        except Exception as e:
            logger.error(f"Error extracting text from PDF: {e}")
            raise
        