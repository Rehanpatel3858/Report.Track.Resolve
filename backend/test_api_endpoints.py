import sys
import os
sys.path.insert(0, os.path.abspath('.'))

from fastapi.testclient import TestClient
from app.main import app
from app.data.demo_data import get_db

client = TestClient(app)

def test_api_duplicate_flow():
    print("\n==================================================")
    print("RUNNING FASTAPI ENDPOINT INTEGRATION TESTS")
    print("==================================================")

    # 1. Test POST /api/complaints/check-duplicate (High confidence duplicate)
    print("\n--- API Test 1: Check duplicate endpoint ---")
    resp = client.post("/api/complaints/check-duplicate", json={
        "description": "There is a massive hole in the road surface near Central Road bus stop.",
        "location": {"latitude": 19.0761, "longitude": 72.8778, "address": "Central Road"}
    })
    assert resp.status_code == 200, f"Expected 200, got {resp.status_code}"
    data = resp.json()
    print(f"Check duplicate response: result={data['result']}, score={data['score']}, distance={data['distance_meters']}m")
    assert data['result'] == 'duplicate'
    assert data['matched_complaint']['id'] == 'GRV-1001'
    print("[OK] Check duplicate endpoint returned High Confidence duplicate for GRV-1001.")

    # 2. Test POST /api/complaints (Backend race condition protection blocks duplicate submission)
    print("\n--- API Test 2: Backend race condition protection ---")
    resp_create = client.post("/api/complaints", json={
        "description": "There is a massive hole in the road surface near Central Road bus stop.",
        "location": {"latitude": 19.0761, "longitude": 72.8778, "address": "Central Road"}
    })
    assert resp_create.status_code == 409, f"Expected 409 Conflict, got {resp_create.status_code}"
    err_detail = resp_create.json()['detail']
    assert err_detail['message'] == "Similar Complaint Already Exists"
    print("[OK] Backend prevented duplicate complaint creation with 409 Conflict.")

    # 3. Test POST /api/complaints/{id}/support
    print("\n--- API Test 3: Support existing complaint ---")
    initial_support = next(c for c in get_db() if c.id == 'GRV-1001').support_count
    resp_sup = client.post("/api/complaints/GRV-1001/support")
    assert resp_sup.status_code == 200
    sup_data = resp_sup.json()
    print(f"Support response: {sup_data}")
    assert sup_data['support_count'] == initial_support + 1
    assert "linked" in sup_data['message'].lower() or "support" in sup_data['message'].lower()
    print("[OK] Support existing complaint incremented support count correctly.")

    # 4. Test Public track endpoint privacy & support count
    print("\n--- API Test 4: Public track complaint privacy ---")
    resp_pub = client.get("/api/complaints/public/GRV-1001")
    assert resp_pub.status_code == 200
    pub_data = resp_pub.json()
    assert pub_data['id'] == 'GRV-1001'
    assert pub_data['support_count'] == initial_support + 1
    assert 'citizen_id' not in pub_data # Ensures private citizen data is NOT exposed
    print("[OK] Public track endpoint verified with privacy protection.")

    print("\n==================================================")
    print("ALL FASTAPI INTEGRATION TESTS PASSED!")
    print("==================================================")

if __name__ == "__main__":
    test_api_duplicate_flow()
