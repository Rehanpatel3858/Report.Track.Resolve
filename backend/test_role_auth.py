import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__))))

from fastapi.testclient import TestClient
from app.main import app
from app.data.seed_credentials import ADMIN_SEED, OFFICER_SEEDS, CITIZEN_SEEDS

client = TestClient(app)


def run_auth_tests():
    print("=" * 64)
    print("RUNNING ROLE-BASED AUTHENTICATION & RBAC SECURITY TESTS")
    print("=" * 64)

    # 1. Unauthenticated access must fail with 401
    for url in [
        "/api/admin/complaints",
        "/api/admin/analytics",
        "/api/officers",
        "/api/officers/me/complaints",
        "/api/complaints/me",
        "/api/complaints",
        "/api/complaints/GRV-1001",
    ]:
        r = client.get(url)
        assert r.status_code == 401, f"Expected 401 on {url}, got {r.status_code}"
    print("[PASS] Unauthenticated requests blocked with 401 across protected endpoints")

    # 2. Citizen Signup -> does NOT auto-login, creates bcrypt user, then Citizen Login
    signup_payload = {
        "name": "Priya Citizen",
        "identifier": "priya.citizen@example.com",
        "password": "MySecurePass99",
    }
    reg_res = client.post("/api/auth/citizen/register", json=signup_payload)
    assert reg_res.status_code == 201, f"Signup failed: {reg_res.status_code} {reg_res.text}"
    reg_json = reg_res.json()
    assert "access_token" not in reg_json, "Signup should not auto-issue login token"
    new_citizen_id = reg_json["user"]["id"]
    print(f"[PASS] Citizen signup created {new_citizen_id} without auto-login")

    # Wrong password rejected
    bad_cit = client.post(
        "/api/auth/citizen/login",
        json={"identifier": "priya.citizen@example.com", "password": "wrongpassword"},
    )
    assert bad_cit.status_code == 401

    # Login with newly created citizen credentials
    cit_login = client.post(
        "/api/auth/citizen/login",
        json={"identifier": "priya.citizen@example.com", "password": "MySecurePass99"},
    )
    assert cit_login.status_code == 200, f"Citizen login failed: {cit_login.text}"
    cit_data = cit_login.json()
    assert cit_data["role"] == "citizen"
    cit_headers = {"Authorization": f"Bearer {cit_data['access_token']}"}
    print("[PASS] Citizen logged in with JWT")

    # Citizen cannot access Admin or Officer endpoints (403)
    assert client.get("/api/admin/complaints", headers=cit_headers).status_code == 403
    assert client.get("/api/officers/me/complaints", headers=cit_headers).status_code == 403
    assert client.get("/api/officers", headers=cit_headers).status_code == 403
    # Citizen cannot view another citizen's grievance (GRV-1001 belongs to U1)
    assert client.get("/api/complaints/GRV-1001", headers=cit_headers).status_code == 403
    # New citizen has 0 grievances initially
    assert client.get("/api/complaints/me", headers=cit_headers).json() == []
    print("[PASS] Citizen RBAC isolation verified (blocked from Admin, Officer, and other citizens' grievances)")

    # Citizen submits grievance -> sees only their own grievance
    comp_res = client.post(
        "/api/complaints",
        headers=cit_headers,
        json={
            "description": "Broken pavement tiles near Metro Gate 2 creating tripping risk for seniors.",
            "category": "Roads & Public Works",
            "location": {"latitude": 19.29, "longitude": 72.85, "address": "Metro Gate 2"},
        },
    )
    assert comp_res.status_code == 200, comp_res.text
    created_id = comp_res.json()["id"]
    my_comps = client.get("/api/complaints/me", headers=cit_headers).json()
    assert len(my_comps) == 1 and my_comps[0]["id"] == created_id
    assert client.get(f"/api/complaints/{created_id}", headers=cit_headers).status_code == 200
    print(f"[PASS] Authenticated citizen submitted & viewed own grievance {created_id}")

    # 3. Verify EVERY seeded officer (D1-D10) can log in with ID & email and sees ONLY their grievances
    for off in OFFICER_SEEDS:
        # Test invalid password
        bad_off = client.post(
            "/api/auth/officer/login",
            json={"identifier": off["id"], "password": "wrong"},
        )
        assert bad_off.status_code == 401

        # Login with Officer ID
        res_id = client.post(
            "/api/auth/officer/login",
            json={"identifier": off["id"], "password": off["password"]},
        )
        assert res_id.status_code == 200, f"Officer {off['id']} login failed: {res_id.text}"

        # Login with Officer Email
        res_email = client.post(
            "/api/auth/officer/login",
            json={"identifier": off["email"], "password": off["password"]},
        )
        assert res_email.status_code == 200
        off_token = res_email.json()["access_token"]
        off_headers = {"Authorization": f"Bearer {off_token}"}

        # Officer blocked from Admin and Citizen-only endpoints
        assert client.get("/api/admin/complaints", headers=off_headers).status_code == 403
        assert client.get("/api/complaints/me", headers=off_headers).status_code == 403

        # Officer sees ONLY complaints assigned to their account/department
        off_comps = client.get("/api/officers/me/complaints", headers=off_headers).json()
        for c in off_comps:
            assert c["officer_id"] == off["id"] or (
                c["department_id"] == off["department_id"] and not c.get("officer_id")
            ), f"Officer {off['id']} saw unauthorized complaint {c['id']}"

    print(f"[PASS] All {len(OFFICER_SEEDS)} officer accounts (D1-D10) verified with JWT + RBAC isolation")

    # 4. Admin login & full access
    assert client.post("/api/auth/admin/login", json={"username": "admin", "password": "wrong"}).status_code == 401
    adm_res = client.post(
        "/api/auth/admin/login",
        json={"username": ADMIN_SEED["username"], "password": ADMIN_SEED["password"]},
    )
    assert adm_res.status_code == 200, adm_res.text
    adm_data = adm_res.json()
    assert adm_data["role"] == "admin"
    adm_headers = {"Authorization": f"Bearer {adm_data['access_token']}"}

    assert client.get("/api/admin/complaints", headers=adm_headers).status_code == 200
    assert client.get("/api/admin/analytics", headers=adm_headers).status_code == 200
    assert client.get("/api/officers", headers=adm_headers).status_code == 200
    assert client.get("/api/help/admin/all-departments", headers=adm_headers).status_code == 200
    # Verify password hashes never leak in /api/auth/me
    me_res = client.get("/api/auth/me", headers=adm_headers)
    assert me_res.status_code == 200
    assert "password_hash" not in me_res.json()
    print("[PASS] Admin login, full portal access, and zero hash-leakage verified")

    # 5. Legacy static 'admin-token' bypass must be rejected
    assert client.get("/api/admin/complaints", headers={"Authorization": "Bearer admin-token"}).status_code == 401
    print("[PASS] Legacy hardcoded 'admin-token' rejected with 401")

    print("\nALL ROLE-BASED AUTHENTICATION & SECURITY TESTS PASSED!")


if __name__ == "__main__":
    run_auth_tests()
