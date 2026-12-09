# BriefCase AI — Database Schema

---

## 🗄️ ER Diagram

```mermaid
erDiagram
    CASES ||--o{ CASE_DOCUMENTS : contains

    CASES {
        uuid id PK
        string title
        string status
        timestamp created_at
        jsonb documents_summary
        jsonb timeline
        jsonb contradictions
        text legal_analysis
        text brief
    }

    CASE_DOCUMENTS {
        uuid id PK
        uuid case_id FK
        string filename
        string doc_type
        jsonb extracted_facts
    }
```

---

## 📊 `cases` Table

| Column | Type | Purpose |
|--------|------|---------|
| `id` | UUID (PK) | Primary key, returned to client |
| `title` | VARCHAR(300) | Case name ("State vs. Rohan Verma") |
| `status` | VARCHAR(50) | `processing` / `completed` / `failed` |
| `created_at` | TIMESTAMPTZ | Auto-set at insert; indexed for latest-first queries |
| `documents_summary` | JSONB | Array of Clerk outputs (one per doc) |
| `timeline` | JSONB | Array of `{date, time, event, source_doc, source_quote}` |
| `contradictions` | JSONB | Array of `{title, detail, source_1_*, source_2_*, severity, why_it_matters}` |
| `legal_analysis` | TEXT | Markdown from Legal Analyst |
| `brief` | TEXT | Markdown from Brief Writer |

**Why JSONB:** Queryable + flexible. Save the whole structured output without defining 20 nested tables. Judges can run:

```sql
-- Find every High-severity contradiction across all cases
SELECT c.title, item->>'title' AS contradiction
FROM cases c, jsonb_array_elements(c.contradictions) item
WHERE item->>'severity' = 'High';

-- Count contradictions per case
SELECT title, jsonb_array_length(contradictions) AS n
FROM cases ORDER BY n DESC;
```

---

## 📊 `case_documents` Table

| Column | Type | Purpose |
|--------|------|---------|
| `id` | UUID (PK) | Primary key |
| `case_id` | UUID (FK) | Parent case, `ON DELETE CASCADE` |
| `filename` | VARCHAR(300) | Original upload name |
| `doc_type` | VARCHAR(100) | `FIR` / `Witness Statement` / etc. |
| `extracted_facts` | JSONB | Clerk's full structured output for this doc |

**Cascade rationale:** Deleting a case removes all its documents. No orphaned rows.

---

## 📦 Pydantic Schemas (`app/schemas/models.py`)

These are the API contracts — the frontend relies on their exact shape.

```python
class DocumentAnalysis(BaseModel):
    filename: str
    doc_type: str  # FIR | Witness Statement | ...
    summary: str
    parties: list[str]
    key_facts: list[str]      # Each contains the exact quote
    dates_times: list[str]
    locations: list[str]
    evidence_items: list[str]
    charges_or_sections: list[str]

class TimelineEvent(BaseModel):
    date: str
    time: str
    event: str
    source_doc: str
    source_quote: str         # Mandatory — how trust is earned

class Contradiction(BaseModel):
    title: str
    detail: str
    source_1_doc: str
    source_1_quote: str       # Both quotes mandatory
    source_2_doc: str
    source_2_quote: str
    severity: str             # High | Medium | Low
    why_it_matters: str

class CaseAnalysisResult(BaseModel):
    title: str
    documents_summary: list[dict]
    timeline: list[dict]
    contradictions: list[dict]
    legal_analysis: str
    brief: str
```

---

## 🎯 Design Decisions

| Decision | Rationale |
|---|---|
| **UUIDs, not auto-increment IDs** | Safe to expose in URLs, no enumeration attacks |
| **JSONB for agent output** | Flexible schema; queryable; avoids 20 join tables |
| **Store citations inside data** | Trust and audit are core features, not metadata |
| **Cascade delete on documents** | No orphans; simpler cleanup |
| **No soft delete** | For a prototype, hard delete is simpler; production would add `deleted_at` |
| **Partial saves during pipeline** | If brief fails, timeline/contradictions still queryable via API |
| **`demo_cache.json` outside DB** | Offline mode must work even if Neon is unreachable |
