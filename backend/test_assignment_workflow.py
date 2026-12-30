import sys
from fastapi.testclient import TestClient
from app.main import app
from app.data.seed_credentials import ADMIN_SEED
from app.db.mongodb import get_mongo_db

client = TestClient(app)


def run_tests():
    print("Starting AI Assignment Workflow Integration Tests...\n")
    created_ids = []
    try:
        # 1. Login as admin
        login_res = client.post(
            "/api/auth/admin/login",
            json={"username": ADMIN_SEED["username"], "password": ADMIN_SEED["password"]},
        )
        if login_res.status_code != 200:
            print(f"[FAIL] Admin login failed: {login_res.status_code} {login_res.text}")
            sys.exit(1)

        token = login_res.json().get("access_token")
        headers = {"Authorization": f"Bearer {token}"}
        print("[PASS] Admin login successful")

        # 2. Get departments and verify officers
        dept_res = client.get("/api/admin/departments", headers=headers)
        assert dept_res.status_code == 200
        departments = dept_res.json()
        print(f"[PASS] Loaded {len(departments)} departments from backend")

        road_dept = next((d for d in departments if "Road" in d["name"]), departments[0])
        officers_res = client.get(f"/api/admin/departments/{road_dept['id']}/officers", headers=headers)
        assert officers_res.status_code == 200
        officers = officers_res.json()
        print(f"[PASS] Loaded {len(officers)} officers for department '{road_dept['name']}': {[o['name'] for o in officers]}")
        assert len(officers) > 0, "Expected at least 1 officer"
        selected_officer = officers[0]

        # 3. Create a test complaint
        complaint_payload = {
            "title": "Severe Pothole on Main Street",
            "description": "Massive pothole causing traffic jam and damage to vehicles near central junction.",
            "category": "Road Damage",
            "location": {
                "address": "123 Main Street, Sector 4",
                "latitude": 28.6139,
                "longitude": 77.2090,
            },
            "bypass_duplicate_check": True,
        }
        create_res = client.post("/api/complaints", json=complaint_payload)
        if create_res.status_code not in [200, 201]:
            print(f"[FAIL] Complaint creation failed: {create_res.status_code} {create_res.text}")
            sys.exit(1)

        complaint = create_res.json()
        c_id = complaint["id"]
        created_ids.append(c_id)
        print(f"[PASS] Created new complaint: {c_id} (Status: {complaint['status']})")
        assert complaint["status"] == "Awaiting Admin Review", f"Unexpected initial status: {complaint['status']}"

        # 4. Fetch AI Recommendation
        ai_rec_res = client.post(f"/api/admin/complaints/{c_id}/ai-recommendation", headers=headers)
        assert ai_rec_res.status_code == 200
        ai_rec = ai_rec_res.json()
        print("[PASS] AI Recommendation generated:")
        print(f"   Category: {ai_rec['category']}")
        print(f"   Priority: {ai_rec['priority']}")
        print(f"   Department: {ai_rec['suggested_department_name']} ({ai_rec['suggested_department_id']})")
        print(f"   Officer: {ai_rec['suggested_officer_name']} ({ai_rec['suggested_officer_id']})")
        print(f"   Reason: {ai_rec['reason']}")
        print(f"   Confidence: {ai_rec['confidence']}")

        # 5. Test Officer-Department Mismatch validation (must fail with 400)
        other_dept = next(d for d in departments if d["id"] != selected_officer["department_id"])
        mismatch_payload = {
            "priority": "High",
            "department_id": other_dept["id"],
            "officer_id": selected_officer["id"],
            "admin_remark": "Testing mismatch check",
        }
        mismatch_res = client.post(f"/api/admin/complaints/{c_id}/approve", json=mismatch_payload, headers=headers)
        assert mismatch_res.status_code == 400, f"Expected 400 for mismatch, got {mismatch_res.status_code}"
        print("[PASS] Department-Officer mismatch validation passed (Blocked invalid pairing with HTTP 400 Bad Request)")

        # 6. Test Admin Approval & Assignment
        approve_payload = {
            "priority": ai_rec["priority"],
            "department_id": selected_officer["department_id"],
            "officer_id": selected_officer["id"],
            "admin_remark": ai_rec["admin_remark"],
        }
        approve_res = client.post(f"/api/admin/complaints/{c_id}/approve", json=approve_payload, headers=headers)
        assert approve_res.status_code == 200, f"Approval failed: {approve_res.status_code} {approve_res.text}"
        approved_c = approve_res.json()
        print(f"[PASS] Admin Approved & Assigned {c_id}: Status='{approved_c['status']}', Officer='{approved_c['officer_name']}'")
        assert approved_c["status"] == "Assigned"
        assert approved_c["admin_approved_at"] is not None

        # 7. Test Rejection flow on another complaint
        create_res2 = client.post(
            "/api/complaints",
            json={
                "title": "Spam test",
                "description": "Invalid test issue for rejection flow",
                "category": "General",
                "location": {"address": "Test location", "latitude": 0, "longitude": 0},
                "bypass_duplicate_check": True,
            },
        )
        c_id2 = create_res2.json()["id"]
        created_ids.append(c_id2)
        reject_res = client.post(
            f"/api/admin/complaints/{c_id2}/reject",
            json={"rejection_reason": "Duplicate submission with insufficient details."},
            headers=headers,
        )
        assert reject_res.status_code == 200
        rejected_c = reject_res.json()
        print(f"[PASS] Successfully rejected {c_id2}: Status='{rejected_c['status']}', Reason='{rejected_c['rejection_reason']}'")

        # 8. Check Analytics metrics
        analytics_res = client.get("/api/admin/analytics", headers=headers)
        assert analytics_res.status_code == 200
        analytics = analytics_res.json()
        print(f"[PASS] Admin Analytics AI metrics: {analytics['ai_accuracy']}")

        print("\nALL AI ASSIGNMENT WORKFLOW TESTS PASSED PERFECTLY!")
    finally:
        if created_ids:
            try:
                mdb = get_mongo_db()
                mdb["complaints"].delete_many({"issue_id": {"$in": created_ids}})
                mdb["complaint_logs"].delete_many({"issue_id": {"$in": created_ids}})
            except Exception:
                pass


if __name__ == "__main__":
    run_tests()
