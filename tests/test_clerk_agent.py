"""
Live test: Agent 1 (Clerk) reads one real FIR PDF.
Run:  python tests/test_clerk_agent.py
(Needs demo_data/fir.pdf + internet + valid GEMINI_API_KEY)
"""

import asyncio
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.agents.clerk_agent import ClerkAgent
from app.services.file_service import upload_to_gemini

DEMO_FILE = Path(__file__).resolve().parent.parent / "demo_data" / "fir.pdf"


async def main() -> None:
    if not DEMO_FILE.exists():
        print(f"❌ Missing {DEMO_FILE} — create your demo PDFs first!")
        return

    print(f"1. Uploading {DEMO_FILE.name} to Gemini...")
    gemini_file, filename = await upload_to_gemini(
        DEMO_FILE.name, DEMO_FILE.read_bytes()
    )
    print(f"   ✅ Uploaded and ACTIVE ({gemini_file.name})")

    print("2. Clerk Agent analyzing...")
    agent = ClerkAgent()
    result = await agent.run(
        context={"filename": filename}, files=[gemini_file]
    )

    if not result["ok"]:
        print(f"   ❌ Agent failed: {result['error']}")
        return

    data = result["data"]
    print(f"   ✅ Done in {result['elapsed_seconds']}s\n")
    print(json.dumps(data, indent=2, ensure_ascii=False)[:1500])

    # Sanity assertions
    assert data.get("doc_type"), "doc_type missing"
    assert data.get("summary"), "summary missing"
    assert data.get("filename") == filename
    print("\n🎉 Agent 1 (Clerk) works — it read a real legal document!")


if __name__ == "__main__":
    asyncio.run(main())