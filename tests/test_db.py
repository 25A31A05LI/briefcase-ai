"""
Live test of the Neon DB layer: init tables → save → list → get → delete.
Run it directly:  python tests/test_db.py
(Needs internet + valid DATABASE_URL in .env)
"""

import asyncio
import sys
from pathlib import Path

# Allow running this file directly
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.db.base import init_db
from app.db import case_repository

FAKE_RESULT = {
    "documents_summary": [
        {
            "filename": "fir.pdf",
            "doc_type": "FIR",
            "extracted_facts": {"summary": "Robbery reported at 10:15 PM"},
        }
    ],
    "timeline": [{"date": "2024-01-15", "event": "FIR filed"}],
    "contradictions": [
        {"title": "Shirt color conflict", "severity": "High"}
    ],
    "legal_analysis": "Test analysis",
    "brief": "# Test Brief",
}


async def main() -> None:
    print("1. Initializing tables on Neon...")
    await init_db()
    print("   ✅ Tables created/verified")

    print("2. Saving a fake case...")
    case_id = await case_repository.save_case("TEST CASE — delete me", FAKE_RESULT)
    assert case_id, "Save failed — check DATABASE_URL"
    print(f"   ✅ Saved with id: {case_id}")

    print("3. Listing cases...")
    cases = await case_repository.list_cases()
    assert any(c["id"] == case_id for c in cases), "Saved case not in list"
    print(f"   ✅ Found {len(cases)} case(s)")

    print("4. Fetching the case...")
    fetched = await case_repository.get_case(case_id)
    assert fetched and fetched["title"] == "TEST CASE — delete me"
    assert fetched["contradictions"][0]["title"] == "Shirt color conflict"
    print("   ✅ Full record round-tripped, JSONB intact")

    print("5. Cleaning up...")
    assert await case_repository.delete_case(case_id)
    print("   ✅ Deleted")

    print("\n🎉 Database layer fully working — Neon is live!")


if __name__ == "__main__":
    asyncio.run(main())