from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Iterable, List, Optional


@dataclass
class Chunk:
    text: str
    index: int


def _split_sentences(text: str) -> List[str]:
    # simple sentence splitter: splits on .!? and preserves abbreviations poorly but is lightweight
    sentence_end_re = re.compile(r'(?<=[\.\!\?])\s+')
    parts = [s.strip() for s in sentence_end_re.split(text) if s.strip()]
    return parts


def chunk_text_by_size(text: str, max_size: int = 1000, overlap: int = 100) -> List[Chunk]:
    """
    Chunk text into pieces of at most max_size characters with optional overlap.
    """
    if max_size <= 0:
        raise ValueError("max_size must be > 0")
    if overlap < 0:
        raise ValueError("overlap must be >= 0")

    chunks: List[Chunk] = []
    start = 0
    idx = 0
    text_len = len(text)
    while start < text_len:
        end = min(start + max_size, text_len)
        chunk_text = text[start:end]
        chunks.append(Chunk(text=chunk_text, index=idx))
        idx += 1
        if end == text_len:
            break
        start = max(end - overlap, end) if overlap < max_size else end - overlap
        # ensure progress
        if start <= end:
            start = end

    return chunks


def chunk_text_by_sentences(text: str, max_sentences: int = 5) -> List[Chunk]:
    """
    Chunk text by grouping sentences into chunks with up to max_sentences each.
    """
    if max_sentences <= 0:
        raise ValueError("max_sentences must be > 0")

    sentences = _split_sentences(text)
    chunks: List[Chunk] = []
    idx = 0
    for i in range(0, len(sentences), max_sentences):
        group = sentences[i : i + max_sentences]
        chunks.append(Chunk(text=" ".join(group), index=idx))
        idx += 1
    return chunks


def chunk_document(content: str, method: str = "size", **kwargs) -> List[Chunk]:
    """
    High-level API to chunk a document. method: 'size' or 'sentences'.
    Additional kwargs passed to underlying function.
    """
    if method == "size":
        return chunk_text_by_size(content, **kwargs)
    if method == "sentences":
        return chunk_text_by_sentences(content, **kwargs)
    raise ValueError("Unknown chunking method: %s" % method)


def iter_chunks(text: str, method: str = "size", **kwargs) -> Iterable[Chunk]:
    """Generator wrapper around chunk_document."""
    for c in chunk_document(text, method=method, **kwargs):
        yield c


if __name__ == "__main__":
    sample = (
        "This is the first sentence. Here is the second! Is this the third? Yes. "
        "Finally the fourth sentence to test chunking."
    )
    print(chunk_document(sample, method="sentences", max_sentences=2))
