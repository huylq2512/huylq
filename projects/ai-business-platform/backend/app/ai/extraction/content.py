"""Turns a stored file into model input: text and/or page images.

PDFs with a text layer are sent as text (cheaper, more accurate). Scanned PDFs (no usable text)
are rendered to images so a multimodal model can read them. All parsing is done with
in-process libraries; nothing from the file is ever executed or interpreted as instructions.
"""

import io
from dataclasses import dataclass, field
from pathlib import Path

import pypdfium2 as pdfium
from docx import Document as DocxDocument

from app.ai.providers.base import ImageInput

MAX_TEXT_PAGES = 30
MAX_IMAGE_PAGES = 4
MIN_TEXT_CHARS = 40  # fewer characters than this = treat the PDF as a scan
MAX_TEXT_CHARS = 60_000  # hard cap on what is ever sent to a model


@dataclass
class DocumentContent:
    text: str = ""
    images: list[ImageInput] = field(default_factory=list)


def _truncate(text: str) -> str:
    return text[:MAX_TEXT_CHARS]


def _pdf_content(path: Path) -> DocumentContent:
    pdf = pdfium.PdfDocument(str(path))
    try:
        pages = min(len(pdf), MAX_TEXT_PAGES)
        parts = []
        for index in range(pages):
            textpage = pdf[index].get_textpage()
            parts.append(textpage.get_text_range())
        text = "\n".join(parts).strip()
        if len(text) >= MIN_TEXT_CHARS:
            return DocumentContent(text=_truncate(text))
        images = []
        for index in range(min(len(pdf), MAX_IMAGE_PAGES)):
            image = pdf[index].render(scale=2).to_pil()
            buffer = io.BytesIO()
            image.save(buffer, format="PNG")
            images.append(ImageInput(data=buffer.getvalue(), mime_type="image/png"))
        return DocumentContent(text=_truncate(text), images=images)
    finally:
        pdf.close()


def _docx_content(path: Path) -> DocumentContent:
    document = DocxDocument(str(path))
    parts = [p.text for p in document.paragraphs if p.text.strip()]
    for table in document.tables:
        for row in table.rows:
            parts.append(" | ".join(cell.text.strip() for cell in row.cells))
    return DocumentContent(text=_truncate("\n".join(parts)))


def extract_content(path: Path, mime_type: str) -> DocumentContent:
    """Blocking: call through `asyncio.to_thread`."""
    if mime_type == "application/pdf":
        return _pdf_content(path)
    if mime_type in {"image/png", "image/jpeg"}:
        return DocumentContent(images=[ImageInput(data=path.read_bytes(), mime_type=mime_type)])
    if mime_type == "text/plain":
        return DocumentContent(text=_truncate(path.read_text(encoding="utf-8", errors="replace")))
    if mime_type.endswith("wordprocessingml.document"):
        return _docx_content(path)
    raise ValueError(f"Unsupported MIME type: {mime_type}")
