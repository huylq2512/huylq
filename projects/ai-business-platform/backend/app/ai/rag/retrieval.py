"""Permission-aware retrieval: vector search + lexical rerank + evidence threshold.

Order of operations is the security property: authorisation is part of the SQL query that
finds candidates, so a chunk the user may not read is never even loaded, let alone sent to
the model. Documents synchronised from Odoo are additionally checked with Odoo itself, using
the asking user's own credentials, before anything is returned.
"""

import re
import uuid
from collections.abc import Awaitable, Callable
from dataclasses import dataclass

from sqlalchemy import and_, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.rag.models import DocumentChunk
from app.modules.documents.models import Document
from app.modules.documents.repository import visible_to
from app.modules.users.models import User

_WORD = re.compile(r"\w{3,}", re.UNICODE)
VECTOR_WEIGHT = 0.75
LEXICAL_WEIGHT = 0.25

OdooAccessCheck = Callable[[list[int]], Awaitable[set[int]]]


@dataclass(frozen=True)
class RetrievedChunk:
    chunk_id: uuid.UUID
    document_id: uuid.UUID
    filename: str
    chunk_index: int
    content: str
    vector_score: float  # cosine similarity, 0..1 (higher = closer)
    score: float  # after reranking
    source: str  # "local" | "odoo"
    odoo_attachment_id: int | None


def lexical_overlap(query: str, text: str) -> float:
    """Share of the query's distinct words (3+ letters) that also appear in the passage."""
    query_words = set(_WORD.findall(query.lower()))
    if not query_words:
        return 0.0
    return len(query_words & set(_WORD.findall(text.lower()))) / len(query_words)


async def retrieve(
    session: AsyncSession,
    user: User,
    query_vector: list[float],
    query_text: str,
    *,
    top_k: int = 5,
    can_manage_all: bool = False,
    odoo_access_check: OdooAccessCheck | None = None,
    min_score: float = 0.2,
    candidate_multiplier: int = 4,
) -> list[RetrievedChunk]:
    distance = DocumentChunk.embedding.cosine_distance(query_vector)
    local_ok = visible_to(user, can_manage_all)
    odoo_ok = and_(Document.deleted_at.is_(None), Document.source == "odoo")
    stmt = (
        select(DocumentChunk, Document, distance.label("distance"))
        .join(Document, Document.id == DocumentChunk.document_id)
        .where(or_(local_ok, odoo_ok) if odoo_access_check else local_ok)
        .order_by(distance)
        .limit(top_k * candidate_multiplier)
    )
    rows = (await session.execute(stmt)).all()

    # Odoo-sourced candidates: ask Odoo (as this user) which attachments they may read.
    allowed_odoo: set[int] = set()
    if odoo_access_check:
        wanted = sorted({d.source_id for _, d, _ in rows if d.source == "odoo" and d.source_id})
        if wanted:
            allowed_odoo = await odoo_access_check(wanted)

    results: list[RetrievedChunk] = []
    for chunk, document, dist in rows:
        if document.source == "odoo" and document.source_id not in allowed_odoo:
            continue  # Odoo says no (or could not be asked): the chunk is dropped
        vector_score = max(0.0, 1.0 - float(dist))
        score = VECTOR_WEIGHT * vector_score + LEXICAL_WEIGHT * lexical_overlap(query_text, chunk.content)
        results.append(
            RetrievedChunk(
                chunk_id=chunk.id,
                document_id=document.id,
                filename=document.original_filename,
                chunk_index=chunk.chunk_index,
                content=chunk.content,
                vector_score=vector_score,
                score=score,
                source=document.source,
                odoo_attachment_id=document.source_id if document.source == "odoo" else None,
            )
        )
    results.sort(key=lambda r: r.score, reverse=True)
    # Evidence threshold on the VECTOR similarity: the lexical bonus must not rescue an
    # irrelevant passage. Below it, we say "no evidence" instead of letting a model improvise.
    return [r for r in results if r.vector_score >= min_score][:top_k]
