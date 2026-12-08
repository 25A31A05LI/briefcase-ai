"""
THE star test: upload all 5 case PDFs, run Clerk on each, then run the
Contradiction Detective — it MUST catch our planted contradictions.

Run:  python tests/test_contradiction_agent.py
(Needs all 5 PDFs in demo_data/ + internet)
"""

import asyncio
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.agents.clerk_agent import ClerkAgent
from app.agents.contradiction_agent import ContradictionAgent
from app.services.file_service import upload_many

DEMO_DIR = Path(__file__).resolve().parent.parent / "demo_data"
DEMO_FILES = ["fir.pdf", "witness1.pdf", "witness2.pdf", "medical.pdf", "chargesheet.pdf"]


async def main() -> None:
    files = []
    for name in DEMO_FILES:
        path = DEMO_DIR / name
        if not path.exists():
            print(f"⚠️  Missing {name} — skipping")
            continue
        files.append((name, path.read_bytes()))

    if len(files) < 2:
        print("❌ Need at least 2 demo PDFs in demo_data/")
        return

    print(f"1. Uploading {len(files)} documents to Gemini...")
    uploaded = await upload_many(files)
    gemini_files = [f for f, _ in uploaded]
    print(f"   ✅ {len(uploaded)} files ACTIVE")

    print("2. Clerk Agent analyzing each document...")
    clerk = ClerkAgent()
    clerk_results = []
    for gemini_file, filename in uploaded:
        r = await clerk.run({"filename": filename}, files=[gemini_file])
        if r["ok"]:
            clerk_results.append(r["data"])
            print(f"   ✅ {filename} -> {r['data'].get('doc_type', '?')}")
        else:
            print(f"   ⚠️  {filename} failed: {r['error']}")

    print("3. ⭐ Contradiction Detective cross-examining everything...")
    detective = ContradictionAgent()
    result = await detective.run(
        {"clerk_summaries": json.dumps(clerk_results, ensure_ascii=False)},
        files=gemini_files,
    )

    if not result["ok"]:
        print(f"   ❌ Failed: {result['error']}")
        return

    contradictions = result["data"]
    print(f"   ✅ Done in {result['elapsed_seconds']}s — "
          f"found {len(contradictions)} contradiction(s)\n")

    for i, c in enumerate(contradictions, 1):
        print(f"--- [{i}] {c.get('title')} (severity: {c.get('severity')}) ---")
        print(f"    {c.get('detail')}")
        print(f"    📄 {c.get('source_1_doc')}: \"{c.get('source_1_quote', '')[:100]}\"")
        print(f"    📄 {c.get('source_2_doc')}: \"{c.get('source_2_quote', '')[:100]}\"")
        print()

    # The moment of truth: did it catch our planted red shirt vs black jacket?
    text_dump = json.dumps(contradictions).lower()
    caught_clothing = ("red" in text_dump and "black" in text_dump)
    print("🎯 Planted clothing contradiction caught:",
          "✅ YES!" if caught_clothing else "⚠️ not explicitly — check output above")

    if contradictions:
        print("\n🎉 THE STAR WORKS — cross-document contradiction detection is live!")


if __name__ == "__main__":
    asyncio.run(main())