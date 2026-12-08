"""
End-to-end API test — verifies the server starts and endpoints respond.

Run:  python tests/test_api.py
(Needs the server running in another terminal: uvicorn app.main:app --reload)
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import httpx


BASE_URL = "http://127.0.0.1:8000"


def test_root():
    """Test the root endpoint."""
    response = httpx.get(f"{BASE_URL}/")
    assert response.status_code == 200
    data = response.json()
    assert data["service"] == "BriefCase AI"
    print("✅ Root endpoint works")


def test_list_cases():
    """Test listing cases."""
    response = httpx.get(f"{BASE_URL}/cases")
    assert response.status_code == 200
    cases = response.json()
    assert isinstance(cases, list)
    print(f"✅ Cases endpoint works ({len(cases)} cases)")


if __name__ == "__main__":
    print("Testing BriefCase AI API...\n")
    print("⚠️  Make sure the server is running:")
    print("   uvicorn app.main:app --reload\n")

    try:
        test_root()
        test_list_cases()
        print("\n🎉 API is live and responding!")
    except httpx.ConnectError:
        print("\n❌ Connection refused — start the server first:")
        print("   uvicorn app.main:app --reload")