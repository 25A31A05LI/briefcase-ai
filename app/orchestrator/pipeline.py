"""
Pipeline Orchestrator — the conductor of the 5-agent symphony.

Responsibilities:
1. Run agents in the correct order with maximum parallelization
2. Stream live status events (for WebSocket animation)
3. Pass each agent's output to the next agent's input
4. Save partial results to DB after each stage
5. Cache the final result for offline Demo Mode
6. Handle failures gracefully (one agent fails → others continue)

Optimizations:
- Upload all files to Gemini ONCE (parallel)
- Clerk runs on all documents in parallel
- Timeline + Contradiction run in parallel (independent)
- Legal + Brief run sequentially (dependent on previous outputs)
"""

import asyncio
import json
import logging
import time
import uuid
from collections.abc import Callable
from typing import Any

from app.agents.brief_agent import BriefAgent
from app.agents.clerk_agent import ClerkAgent
from app.agents.contradiction_agent import ContradictionAgent
from app.agents.legal_analyst_agent import LegalAnalystAgent
from app.agents.timeline_agent import TimelineAgent
from app.db import case_repository
from app.services import cache_service
from app.services.file_service import upload_many

logger = logging.getLogger(__name__)

# Type alias for the status callback
StatusCallback = Callable[[dict], Any]


class PipelineOrchestrator:
    """Runs the 5-agent analysis pipeline with live status streaming."""

    def __init__(self) -> None:
        self.clerk = ClerkAgent()
        self.timeline = TimelineAgent()
        self.contradiction = ContradictionAgent()
        self.legal = LegalAnalystAgent()
        self.brief = BriefAgent()

    async def run(
        self,
        files: list[tuple[str, bytes]],
        status_callback: StatusCallback | None = None,
        title: str = "Untitled Case",
    ) -> dict:
        """
        Execute the full pipeline with optimizations.

        Args:
            files: [(filename, file_bytes), ...] — the uploaded PDFs/images
            status_callback: async fn called with status dicts after each agent
            title: case title for DB storage

        Returns:
            Complete CaseAnalysisResult as dict
        """
        case_id = str(uuid.uuid4())
        result = {
            "id": case_id,
            "title": title,
            "documents_summary": [],
            "timeline": [],
            "contradictions": [],
            "legal_analysis": "",
            "brief": "",
        }

        async def emit(status: dict) -> None:
            """Send status update if callback provided."""
            if status_callback:
                await status_callback({"case_id": case_id, **status})

        try:
            # ========== STAGE 0: Upload ALL files to Gemini FIRST ==========
            await emit({
                "agent": "upload",
                "label": "File Upload",
                "state": "working",
                "detail": f"Uploading {len(files)} documents to Gemini...",
            })

            upload_start = time.perf_counter()
            uploaded = await upload_many(files)  # All files upload in parallel
            upload_elapsed = time.perf_counter() - upload_start

            gemini_files = [f for f, _ in uploaded]
            filenames = [name for _, name in uploaded]

            await emit({
                "agent": "upload",
                "label": "File Upload",
                "state": "done",
                "elapsed_seconds": round(upload_elapsed, 1),
                "detail": f"{len(uploaded)} documents ready",
            })

            # ========== STAGE 1: Clerk Agent (TRUE PARALLEL) ==========
            await emit({
                "agent": "clerk",
                "label": "Document Clerk",
                "state": "working",
                "detail": f"Analyzing {len(uploaded)} documents in parallel...",
            })

            clerk_start = time.perf_counter()

            # All Clerk calls run simultaneously — files already uploaded
            clerk_results = await asyncio.gather(*[
                self.clerk.run({"filename": name}, files=[gf])
                for gf, name in zip(gemini_files, filenames)
            ])

            clerk_elapsed = time.perf_counter() - clerk_start

            clerk_data = [r["data"] for r in clerk_results if r["ok"]]
            result["documents_summary"] = clerk_data

            # Log any Clerk failures for debugging
            for i, r in enumerate(clerk_results):
                if not r["ok"]:
                    logger.warning(
                        "Clerk failed for %s: %s",
                        filenames[i] if i < len(filenames) else "?",
                        r.get("error", "unknown"),
                    )

            await emit({
                "agent": "clerk",
                "label": "Document Clerk",
                "state": "done",
                "elapsed_seconds": round(clerk_elapsed, 1),
                "detail": f"{len(clerk_data)} documents classified",
            })

            await case_repository.save_partial(case_id, "documents_summary", clerk_data)

            clerk_json = json.dumps(clerk_data, ensure_ascii=False, indent=2)

            # ========== STAGE 2+3: Timeline + Contradiction (PARALLEL) ==========
            # These don't depend on each other — run simultaneously

            await emit({
                "agent": "timeline",
                "label": "Timeline Builder",
                "state": "working",
                "detail": "Reconstructing chronological events...",
            })
            await emit({
                "agent": "contradiction",
                "label": "Contradiction Detective",
                "state": "working",
                "detail": f"Cross-examining {len(uploaded)} documents...",
            })

            # Run both in parallel
            timeline_result, contradiction_result = await asyncio.gather(
                self.timeline.run(
                    {"clerk_summaries": clerk_json},
                    files=gemini_files,
                ),
                self.contradiction.run(
                    {
                        "clerk_summaries": clerk_json,
                        "timeline": "[]",  # Contradiction doesn't need timeline yet
                    },
                    files=gemini_files,
                ),
            )

            # Process Timeline result
            if timeline_result["ok"]:
                result["timeline"] = timeline_result["data"]
                await case_repository.save_partial(case_id, "timeline", timeline_result["data"])

            await emit({
                "agent": "timeline",
                "label": "Timeline Builder",
                "state": "done" if timeline_result["ok"] else "failed",
                "elapsed_seconds": timeline_result["elapsed_seconds"],
                "detail": f"{len(result['timeline'])} events extracted" if timeline_result["ok"] else "Failed",
                "error": timeline_result.get("error"),
            })

            # Process Contradiction result
            if contradiction_result["ok"]:
                result["contradictions"] = contradiction_result["data"]
                await case_repository.save_partial(case_id, "contradictions", contradiction_result["data"])

            await emit({
                "agent": "contradiction",
                "label": "Contradiction Detective",
                "state": "done" if contradiction_result["ok"] else "failed",
                "elapsed_seconds": contradiction_result["elapsed_seconds"],
                "detail": f"{len(result['contradictions'])} contradictions found" if contradiction_result["ok"] else "Failed",
                "error": contradiction_result.get("error"),
            })

            # ========== STAGE 4: Legal Analyst (needs Clerk only) ==========
            await emit({
                "agent": "legal_analyst",
                "label": "Legal Analyst",
                "state": "working",
                "detail": "Analyzing charges and legal sections...",
            })

            legal_result = await self.legal.run(
                {"clerk_summaries": clerk_json},
                files=gemini_files,
            )

            if legal_result["ok"]:
                result["legal_analysis"] = legal_result["data"]
                await case_repository.save_partial(case_id, "legal_analysis", legal_result["data"])

            await emit({
                "agent": "legal_analyst",
                "label": "Legal Analyst",
                "state": "done" if legal_result["ok"] else "failed",
                "elapsed_seconds": legal_result["elapsed_seconds"],
                "detail": "Legal analysis complete" if legal_result["ok"] else "Failed",
                "error": legal_result.get("error"),
            })

            # ========== STAGE 5: Brief Writer (needs everything) ==========
            await emit({
                "agent": "brief",
                "label": "Brief Writer",
                "state": "working",
                "detail": "Compiling final case brief...",
            })

            brief_result = await self.brief.run(
                {
                    "clerk_summaries": clerk_json,
                    "timeline": json.dumps(result["timeline"], ensure_ascii=False),
                    "contradictions": json.dumps(result["contradictions"], ensure_ascii=False),
                    "legal_analysis": result["legal_analysis"],
                },
                files=gemini_files,
            )

            if brief_result["ok"]:
                result["brief"] = brief_result["data"]
                await case_repository.save_partial(case_id, "brief", brief_result["data"])

            await emit({
                "agent": "brief",
                "label": "Brief Writer",
                "state": "done" if brief_result["ok"] else "failed",
                "elapsed_seconds": brief_result["elapsed_seconds"],
                "detail": "Case brief compiled" if brief_result["ok"] else "Failed",
                "error": brief_result.get("error"),
            })

            # ========== FINAL: Save complete result to DB ==========
            final_id = await case_repository.save_case(title, result)
            if final_id:
                result["id"] = final_id  # Use DB id if save succeeded

            # ========== Cache the result for offline Demo Mode ==========
            # This runs BEFORE the "complete" emit, so cache is
            # guaranteed to exist by the time the frontend can click Demo Mode.
            try:
                cache_service.save_result(result)
                logger.info("Demo cache updated: %s", result.get("title"))
            except Exception as exc:
                logger.warning("Cache save failed: %s", exc)

            await emit({
                "agent": "pipeline",
                "label": "Pipeline",
                "state": "complete",
                "detail": "Analysis complete",
                "result": result,
            })

            return result

        except Exception as exc:
            logger.error("Pipeline failed: %s", exc, exc_info=True)
            await emit({
                "agent": "pipeline",
                "label": "Pipeline",
                "state": "failed",
                "error": str(exc),
            })
            raise