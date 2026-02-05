#!/usr/bin/env python3
"""Standalone script to test the API end-to-end.

Usage:
    docker-compose up --build
    # Then in another terminal:
    python scripts/test_local.py
"""

import json
import sys

import httpx

BASE_URL = "http://localhost:8000"


def main():
    client = httpx.Client(base_url=BASE_URL, timeout=30.0)

    print("=" * 60)
    print("Yield Innovations — End-to-End API Test")
    print("=" * 60)

    # Health check
    print("\n1. Health check...")
    r = client.get("/health")
    assert r.status_code == 200, f"Health check failed: {r.text}"
    health = r.json()
    print(f"   Status: {health['status']}")
    print(f"   Products loaded: {health['products_loaded']}")
    print(f"   PDF available: {health['pdf_available']}")

    # Create session
    print("\n2. Creating session...")
    r = client.post("/api/sessions/", json={
        "farmer_name": "John Smith",
        "farm_name": "Smith Family Farms",
    })
    assert r.status_code == 201, f"Session creation failed: {r.text}"
    session = r.json()
    session_id = session["id"]
    print(f"   Session ID: {session_id}")
    print(f"   Status: {session['status']}")

    # Submit questionnaire
    print("\n3. Submitting questionnaire...")
    questionnaire = {
        "crop_type": "corn",
        "total_acres": 500,
        "farmer_name": "John Smith",
        "farm_name": "Smith Family Farms",
        "equipment": ["in_furrow", "two_by_two", "foliar_sprayer", "sidedress"],
        "sprayer_ownership": "owns",
        "nitrogen_approach": "sidedress",
        "nitrogen_type": "uan_28",
        "disease_pressure": "moderate",
        "uses_fungicide": True,
        "fungicide_timing": "VT-R3",
        "target_yield": 220,
    }
    r = client.post(f"/api/sessions/{session_id}/questionnaire", json=questionnaire)
    assert r.status_code == 201, f"Questionnaire submission failed: {r.text}"
    print(f"   Status: {r.json()['status']}")

    # Submit soil data
    print("\n4. Submitting soil data...")
    soil = {
        "organic_matter_pct": 3.5,
        "cec": 12.0,
        "pct_fields_below_critical": 25.0,
        "phosphorus_ppm": 18.0,
        "potassium_ppm": 120.0,
        "ph": 6.5,
    }
    r = client.post(f"/api/sessions/{session_id}/soil", json=soil)
    assert r.status_code == 201, f"Soil submission failed: {r.text}"
    print(f"   Status: {r.json()['status']}")

    # Run recommendation pipeline
    print("\n5. Running recommendation pipeline...")
    r = client.post(f"/api/sessions/{session_id}/run")
    assert r.status_code == 200, f"Pipeline run failed: {r.text}"
    run_result = r.json()
    print(f"   Status: {run_result['status']}")
    print(f"   Recommendations: {run_result['recommendation_count']}")
    print(f"   Confidence: {run_result['scoring_confidence']:.2f}")
    print(f"   PDF available: {run_result['pdf_available']}")

    # Get recommendation results
    print("\n6. Fetching recommendation results...")
    r = client.get(f"/api/sessions/{session_id}/recommendation")
    assert r.status_code == 200, f"Get recommendation failed: {r.text}"
    rec = r.json()

    print(f"\n   {'='*50}")
    print(f"   RECOMMENDED PRODUCTS ({len(rec['recommendations'])} total)")
    print(f"   {'='*50}")
    for product in rec["recommendations"]:
        print(f"\n   [{product['application_type'].upper()}] {product['product_name']}")
        print(f"     Rate: {product['rate']}")
        print(f"     Timing: {product['timing']}")
        print(f"     Confidence: {product['confidence']:.0%}")
        if product.get("talking_points"):
            print(f"     Key point: {product['talking_points'][0][:80]}")

    # Try to download PDF
    print(f"\n7. Downloading PDF...")
    r = client.get(f"/api/sessions/{session_id}/pdf")
    if r.status_code == 200:
        pdf_path = "generated/test-recommendation.pdf"
        with open(pdf_path, "wb") as f:
            f.write(r.content)
        print(f"   PDF saved to: {pdf_path} ({len(r.content) / 1024:.1f} KB)")
    else:
        print(f"   PDF not available (expected in Docker): {r.json().get('detail', r.text)}")

    print(f"\n{'='*60}")
    print("All tests passed!")
    print(f"{'='*60}")


if __name__ == "__main__":
    try:
        main()
    except httpx.ConnectError:
        print("ERROR: Cannot connect to API at", BASE_URL)
        print("Make sure the server is running: docker-compose up --build")
        sys.exit(1)
    except AssertionError as e:
        print(f"TEST FAILED: {e}")
        sys.exit(1)
