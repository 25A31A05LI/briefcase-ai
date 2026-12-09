"""
Populate demo_cache.json from the newest case in Neon.

Run once after a successful analysis to enable offline Demo Mode.
Zero API calls — reads only from your existing database records.

Usage:
    python make_demo_cache.py
"""

import asyncio

from app.db import case_repository
from app.services import cache_service


async def main():
    print("📡 Fetching cases from database...\n")
    cases = await case_repository.list_cases()

    if not cases:
        print("❌ No cases found in the database.")
        print("   Run one live analysis first (upload PDFs → Start Analysis),")
        print("   then re-run this script.")
        return

    print(f"✅ Found {len(cases)} case(s):\n")
    for c in cases[:5]:  # show newest 5
        print(f"   • {c['title']}")
        print(f"     └─ {c['contradiction_count']} contradictions  |  {c['created_at']}")
    print()

    # Take the newest case
    latest_meta = cases[0]
    print(f"📥 Fetching full record: {latest_meta['title']}...")
    latest = await case_repository.get_case(latest_meta["id"])

    if not latest:
        print("❌ Failed to fetch full case record.")
        return

    # Save to cache
    if cache_service.save_result(latest):
        print(f"\n✅ demo_cache.json created from: {latest.get('title')}")
        print(f"   Location: {cache_service.CACHE_FILE}")
        print(f"   Size: {cache_service.CACHE_FILE.stat().st_size:,} bytes")
        print("\n🎬 Demo Mode is now ready. Open http://127.0.0.1:8000/ui and click 🎬 Demo Mode.")
    else:
        print("❌ Failed to write cache file.")


if __name__ == "__main__":
    asyncio.run(main())