"""
Pydantic schemas — the API contract between backend and frontend.

These mirror what agents produce and what routes return.
Validation here catches malformed data at the boundary.
"""

from pydantic import BaseModel, Field


# ---------- Agent outputs ----------

class DocumentAnalysis(BaseModel):
    """Clerk Agent output for one document."""
    filename: str = ""
    doc_type: str = "Other"
    summary: str = ""
    parties: list[str] = Field(default_factory=list)
    key_facts: list[str] = Field(default_factory=list)
    dates_times: list[str] = Field(default_factory=list)
    locations: list[str] = Field(default_factory=list)
    evidence_items: list[str] = Field(default_factory=list)
    charges_or_sections: list[str] = Field(default_factory=list)


class TimelineEvent(BaseModel):
    """One event in the reconstructed case timeline."""
    date: str = "Unknown"
    time: str = "Unknown"
    event: str = ""
    source_doc: str = ""
    source_quote: str = ""


class Contradiction(BaseModel):
    """One cross-document contradiction — the star feature."""
    title: str = ""
    detail: str = ""
    source_1_doc: str = ""
    source_1_quote: str = ""
    source_2_doc: str = ""
    source_2_quote: str = ""
    severity: str = "Medium"  # High | Medium | Low
    why_it_matters: str = ""


class CaseAnalysisResult(BaseModel):
    """The complete pipeline output — what gets stored and returned."""
    title: str = "Untitled Case"
    documents_summary: list[dict] = Field(default_factory=list)
    timeline: list[dict] = Field(default_factory=list)
    contradictions: list[dict] = Field(default_factory=list)
    legal_analysis: str = ""
    brief: str = ""


# ---------- API responses ----------

class CaseSummary(BaseModel):
    """Lightweight record for the case-history list view."""
    id: str
    title: str
    status: str
    created_at: str
    contradiction_count: int = 0


class AgentStatus(BaseModel):
    """One agent's live status — streamed to the frontend via WebSocket."""
    agent: str          # e.g. "clerk", "timeline", "contradiction"
    label: str          # e.g. "Contradiction Detective"
    state: str          # "working" | "done" | "failed"
    elapsed_seconds: float = 0.0
    detail: str = ""