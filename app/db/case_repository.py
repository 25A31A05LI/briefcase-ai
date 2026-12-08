"""
Case repository — ALL database operations in one place.

Agents never touch the DB. The pipeline calls these functions.
Every function degrades gracefully: if Neon is unreachable, it logs
a warning and returns a safe value instead of crashing the analysis.
(Demo-day insurance: the show goes on even if the internet doesn't.)
"""

import logging
import uuid
from typing import Any
from sqlalchemy import select

from app.db.base import SessionFactory
from app.db.models import Case, CaseDocument

logger = logging.getLogger(__name__)


async def save_case(title: str, result: dict) -> str | None:
    """
    Persist a completed analysis. Returns the case id (str) or None
    if the database is unavailable.
    """
    try:
        async with SessionFactory() as session:
            case = Case(
                title=title,
                status="completed",
                documents_summary=result.get("documents_summary", []),
                timeline=result.get("timeline", []),
                contradictions=result.get("contradictions", []),
                legal_analysis=result.get("legal_analysis", ""),
                brief=result.get("brief", ""),
                documents=[
                    CaseDocument(
                        filename=doc.get("filename", "unknown"),
                        doc_type=doc.get("doc_type", "Other"),
                        extracted_facts=doc.get("extracted_facts", {}),
                    )
                    for doc in result.get("documents_summary", [])
                ],
            )
            session.add(case)
            await session.commit()
            await session.refresh(case)
            logger.info("Case saved: %s (%s)", title, case.id)
            return str(case.id)
    except Exception as exc:
        logger.warning("DB save skipped (offline?): %s", exc)
        return None


async def list_cases() -> list[dict]:
    """Return all cases, newest first, as lightweight dicts."""
    try:
        async with SessionFactory() as session:
            rows = await session.execute(
                select(Case).order_by(Case.created_at.desc())
            )
            return [
                {
                    "id": str(c.id),
                    "title": c.title,
                    "status": c.status,
                    "created_at": c.created_at.isoformat(),
                    "contradiction_count": len(c.contradictions or []),
                }
                for c in rows.scalars().all()
            ]
    except Exception as exc:
        logger.warning("DB list failed (offline?): %s", exc)
        return []


async def get_case(case_id: str) -> dict | None:
    """Fetch one full case record by id."""
    try:
        async with SessionFactory() as session:
            case = await session.get(Case, uuid.UUID(case_id))
            if not case:
                return None
            return {
                "id": str(case.id),
                "title": case.title,
                "status": case.status,
                "created_at": case.created_at.isoformat(),
                "documents_summary": case.documents_summary,
                "timeline": case.timeline,
                "contradictions": case.contradictions,
                "legal_analysis": case.legal_analysis,
                "brief": case.brief,
            }
    except Exception as exc:
        logger.warning("DB get failed (offline?): %s", exc)
        return None


async def delete_case(case_id: str) -> bool:
    """Delete a case (documents cascade automatically)."""
    try:
        async with SessionFactory() as session:
            case = await session.get(Case, uuid.UUID(case_id))
            if not case:
                return False
            await session.delete(case)
            await session.commit()
            return True
    except Exception as exc:
        logger.warning("DB delete failed (offline?): %s", exc)
        return False

async def save_partial(case_id: str, field: str, data: Any) -> bool:
    """
    Update one field of a case record (for progressive saving).
    Creates the case if it doesn't exist yet.
    """
    from app.db.base import SessionFactory
    from app.db.models import Case
    import uuid as uuid_module

    try:
        async with SessionFactory() as session:
            case = await session.get(Case, uuid_module.UUID(case_id))
            if not case:
                # First save — create the case
                case = Case(id=uuid_module.UUID(case_id), title="Processing...", status="processing")
                session.add(case)

            # Update the specific field
            if hasattr(case, field):
                setattr(case, field, data)
                await session.commit()
                return True
            return False
    except Exception as exc:
        logger.warning("Partial save failed (%s): %s", field, exc)
        return False