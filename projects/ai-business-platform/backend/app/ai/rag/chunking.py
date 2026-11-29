"""Text normalisation and chunking for retrieval. Pure functions."""

import re
import unicodedata
from dataclasses import dataclass

_CONTROL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
_SPACES = re.compile(r"[ \t ]+")
_BLANK_LINES = re.compile(r"\n{3,}")
_SENTENCE_END = re.compile(r"(?<=[.!?。])\s+")

DEFAULT_MAX_CHARS = 1200
DEFAULT_OVERLAP = 200


@dataclass(frozen=True)
class Chunk:
    index: int
    text: str

    @property
    def token_estimate(self) -> int:
        return max(1, len(self.text) // 4)  # rough: ~4 characters per token


def normalize_text(text: str) -> str:
    """Unicode NFKC, strip control characters, collapse whitespace; keeps paragraph breaks."""
    text = unicodedata.normalize("NFKC", text)
    text = _CONTROL.sub(" ", text)
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = "\n".join(_SPACES.sub(" ", line).strip() for line in text.split("\n"))
    return _BLANK_LINES.sub("\n\n", text).strip()


def _pieces(text: str, max_chars: int) -> list[str]:
    """Split into units no longer than max_chars: paragraphs, then sentences, then hard cuts."""
    pieces: list[str] = []
    for paragraph in re.split(r"\n\s*\n", text):
        paragraph = paragraph.strip()
        if not paragraph:
            continue
        if len(paragraph) <= max_chars:
            pieces.append(paragraph)
            continue
        for sentence in _SENTENCE_END.split(paragraph):
            while len(sentence) > max_chars:  # no punctuation at all: cut hard
                pieces.append(sentence[:max_chars])
                sentence = sentence[max_chars:]
            if sentence.strip():
                pieces.append(sentence.strip())
    return pieces


def chunk_text(text: str, max_chars: int = DEFAULT_MAX_CHARS, overlap: int = DEFAULT_OVERLAP) -> list[Chunk]:
    """Greedy packing of pieces into chunks of at most `max_chars`, with `overlap` characters of
    the previous chunk repeated at the start of the next one (so an answer split across a
    boundary is still retrievable)."""
    if max_chars <= 0 or not 0 <= overlap < max_chars:
        raise ValueError("need max_chars > 0 and 0 <= overlap < max_chars")
    text = normalize_text(text)
    if not text:
        return []
    chunks: list[str] = []
    current = ""
    for piece in _pieces(text, max_chars - overlap):
        candidate = f"{current}\n{piece}".strip() if current else piece
        if len(candidate) <= max_chars:
            current = candidate
            continue
        chunks.append(current)
        tail = current[-overlap:] if overlap else ""
        # start the next chunk on a word boundary of the overlap
        tail = tail[tail.find(" ") + 1 :] if " " in tail else ""
        current = f"{tail}\n{piece}".strip() if tail else piece
        if len(current) > max_chars:
            current = piece
    if current:
        chunks.append(current)
    return [Chunk(index=i, text=c) for i, c in enumerate(chunks)]
