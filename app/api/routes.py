"""
API routes — REST endpoints + WebSocket for live agent status.

Endpoints:
- POST /upload → upload files, get case_id
- GET /analyze/{case_id} → full result (waits for pipeline)
- GET /analyze/{case_id}/documents → just clerk output
- GET /analyze/{case_id}/timeline → just timeline
- GET /analyze/{case_id}/contradictions → just contradictions
- GET /analyze/{case_id}/brief → just brief
- GET /cases → list all cases
- GET /cases/{case_id} → get one case
- WS /ws/analyze → live status streaming during analysis
"""

import asyncio
import json
import logging
from typing import Annotated

from fastapi import APIRouter, File, UploadFile, WebSocket, WebSocketDisconnect

from app.db import case_repository
from app.orchestrator.pipeline import PipelineOrchestrator
from app.schemas.models import CaseSummary
from app.services import cache_service

logger = logging.getLogger(__name__)

router = APIRouter()

# Store for in-progress analyses (case_id -> partial result)
_analysis_store: dict[str, dict] = {}


# ============ REST Endpoints ============

@router.get("/")
async def root():
    return {
        "service": "BriefCase AI",
        "status": "online",
        "endpoints": {
            "docs": "/docs",
            "upload": "POST /upload",
            "analyze": "GET /analyze/{case_id}",
            "cases": "GET /cases",
            "websocket": "WS /ws/analyze",
        },
    }


@router.get("/cases", response_model=list[CaseSummary])
async def list_cases():
    """List all cases, newest first."""
    return await case_repository.list_cases()


@router.get("/cases/{case_id}")
async def get_case(case_id: str):
    """Get one full case record."""
    case = await case_repository.get_case(case_id)
    if not case:
        return {"error": "Case not found"}, 404
    return case


@router.get("/analyze/{case_id}")
async def get_analysis(case_id: str):
    """Get full analysis result (from memory store or DB)."""
    if case_id in _analysis_store:
        return _analysis_store[case_id]
    case = await case_repository.get_case(case_id)
    if case:
        return case
    return {"error": "Analysis not found"}, 404


@router.get("/analyze/{case_id}/documents")
async def get_documents(case_id: str):
    """Get just the document summaries (Clerk output)."""
    result = _analysis_store.get(case_id) or await case_repository.get_case(case_id)
    return result.get("documents_summary", []) if result else []


@router.get("/analyze/{case_id}/timeline")
async def get_timeline(case_id: str):
    """Get just the timeline."""
    result = _analysis_store.get(case_id) or await case_repository.get_case(case_id)
    return result.get("timeline", []) if result else []


@router.get("/analyze/{case_id}/contradictions")
async def get_contradictions(case_id: str):
    """Get just the contradictions (THE STAR)."""
    result = _analysis_store.get(case_id) or await case_repository.get_case(case_id)
    return result.get("contradictions", []) if result else []


@router.get("/analyze/{case_id}/brief")
async def get_brief(case_id: str):
    """Get just the final brief."""
    result = _analysis_store.get(case_id) or await case_repository.get_case(case_id)
    return {"brief": result.get("brief", "")} if result else {"brief": ""}


# ============ WebSocket for Live Status ============

@router.websocket("/ws/analyze")
async def websocket_analyze(websocket: WebSocket):
    """
    WebSocket endpoint for live agent status streaming.

    Client sends: {"title": "...", "files": [{"filename": "...", "content_base64": "..."}]}
    Server pushes: status events after each agent + final result
    """
    await websocket.accept()
    logger.info("WebSocket client connected")

    try:
        # Receive upload request
        data = await websocket.receive_json()
        title = data.get("title", "Untitled Case")
        files_data = data.get("files", [])

        # Decode base64 files
        import base64
        files = [
            (f["filename"], base64.b64decode(f["content_base64"]))
            for f in files_data
        ]

        # Status callback — pushes to WebSocket
        async def send_status(status: dict):
            await websocket.send_json(status)
            # Also store partial results
            case_id = status.get("case_id")
            if case_id and "result" in status:
                _analysis_store[case_id] = status["result"]

        # Run pipeline
        orchestrator = PipelineOrchestrator()
        result = await orchestrator.run(files, status_callback=send_status, title=title)

        # Cache for offline demo
        cache_service.save_result(result)

        # Store in memory
        _analysis_store[result["id"]] = result

    except WebSocketDisconnect:
        logger.info("WebSocket client disconnected")
    except Exception as exc:
        logger.error("WebSocket error: %s", exc, exc_info=True)
        await websocket.send_json({
            "agent": "pipeline",
            "state": "failed",
            "error": str(exc),
        })
    finally:
        await websocket.close()
@router.get("/demo-cache")
async def demo_cache():
    """Serve last cached analysis. Falls back to the newest case in Neon."""
    data = cache_service.load_cached_result()
    if data and not data.get("error"):
        return data

    try:  # fallback: most recent case from DB
        cases = await case_repository.list_cases()
        if cases:
            latest = await case_repository.get_case(cases[0]["id"])
            if latest:
                cache_service.save_result(latest)  # persist for next time
                logger.info("Demo cache rebuilt from DB case: %s", latest.get("title"))
                return latest
    except Exception as exc:
        logger.warning("Demo-cache DB fallback failed: %s", exc)

    return {"error": "no cache yet — run one live analysis once, then Demo Mode works offline"}