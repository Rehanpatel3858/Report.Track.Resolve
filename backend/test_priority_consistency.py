"""
Automated Verification Suite: Priority Classification & Admin Synchronization Consistency
Tests that ML priority classifier and Gemini semantic severity feed into final_ai_priority,
and that Admin review pre-fills and handles overrides cleanly without hardcoded fallbacks.
"""

import os
import sys
import unittest

# Ensure UTF-8 stdout encoding for Windows console
if sys.platform == 'win32' and hasattr(sys.stdout, "reconfigure"):
    getattr(sys.stdout, "reconfigure")(encoding='utf-8')

# Ensure backend root in path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from app.services.ml_classifier import classify_complaint_ml
from app.services.department_decision import resolve_department_hybrid
from app.services.gemini_service import generate_ai_recommendation
from app.schemas.all_schemas import ComplaintCreate, Location, AIRecommendation
from app.routers.complaints import create_complaint
from app.routers.admin import approve_and_assign_complaint, ApproveAssignmentRequest
from app.data.demo_data import get_db

class TestPriorityConsistency(unittest.TestCase):

    def test_01_ml_priority_predictions(self):
        """Test ML model outputs consistent priority predictions based on actual issue severity"""
        test_cases = [
            ("काच आणि केमिकल कचरा रस्त्यावर टाकलेला आहे", "Waste Management / Sanitation Department", ["HIGH", "CRITICAL"]),
            ("Main road pothole deep pit hazard dangerous for bike riders", "Road & Transport Department", ["HIGH", "CRITICAL"]),
            ("Street light not working on main street", "Electrical / Street Lighting Department", ["MEDIUM", "LOW"]),
            ("Clean water pipeline leakage small drop leak", "Water Supply Department", ["HIGH", "MEDIUM", "LOW"]),
        ]
        
        print("\n--- TEST 1: ML Priority Predictions ---")
        for text, expected_dept, expected_prios in test_cases:
            ml_res = classify_complaint_ml(text)
            prio = ml_res.get("priority")
            dept = ml_res.get("department")
            print(f"Text: '{text}' -> Dept: {dept}, Prio: {prio} (Conf: {ml_res.get('priority_confidence')})")
            self.assertIsNotNone(prio, "ML priority prediction must not be None")
            assert prio is not None
            self.assertIn(prio.upper(), [p.upper() for p in expected_prios], f"Expected priority in {expected_prios}, got {prio}")

    def test_02_hybrid_priority_resolution(self):
        """Test resolve_department_hybrid combines ML and Gemini into final_ai_priority"""
        print("\n--- TEST 2: Hybrid Priority Resolution ---")
        text = "मोठा खड्डा रस्त्यावर पडला आहे अपघात होऊ शकतो" # Marathi pothole accident hazard -> High priority
        hybrid_res = resolve_department_hybrid(text)
        
        final_info = hybrid_res["final"]
        ml_info = hybrid_res["ml"]
        gemini_info = hybrid_res["gemini"]
        
        print(f"ML Prio: {ml_info['priority']}, Gemini Prio: {gemini_info['priority']} -> Final AI Prio: {final_info['priority']}")
        self.assertIsNotNone(final_info["priority"])
        self.assertIn(final_info["priority"], ["Critical", "High", "Medium", "Low"])
        self.assertIn(ml_info["priority"], ["Critical", "High", "Medium", "Low"])

    def test_03_ai_recommendation_payload(self):
        """Test generate_ai_recommendation contains explicit final_ai_priority, ml_priority, gemini_priority"""
        print("\n--- TEST 3: AI Recommendation Payload ---")
        rec = generate_ai_recommendation("कचऱ्याची गाडी अजून आलेली नाही वास येत आहे", "Pune Station Area")
        print("Generated AI Recommendation payload keys:", list(rec.keys()))
        
        self.assertIn("final_ai_priority", rec)
        self.assertIn("ml_priority", rec)
        self.assertIn("gemini_priority", rec)
        self.assertIn("priority", rec)
        self.assertEqual(rec["final_ai_priority"], rec["priority"])

    def test_04_create_complaint_priority_flow(self):
        """Test creating complaint explicitly sets final_ai_priority and priority from AI Recommendation"""
        print("\n--- TEST 4: Create Complaint Priority Flow ---")
        complaint_in = ComplaintCreate(
            description="विजेची तार तुटून रस्त्यावर पडली आहे, खूप धोकादायक आहे", # Live wire on road -> High/Critical
            location=Location(address="FC Road Pune", latitude=18.5204, longitude=73.8567)
        )
        c = create_complaint(complaint_in, user=None)
        print(f"Created Complaint {c.id}: ml_priority={c.ml_priority}, gemini_priority={c.gemini_priority}, final_ai_priority={c.final_ai_priority}, priority={c.priority}")
        
        self.assertIsNotNone(c.final_ai_priority)
        self.assertIsNotNone(c.priority)
        self.assertEqual(c.final_ai_priority, c.priority)
        self.assertIn(c.priority, ["Critical", "High", "Medium", "Low"])

    def test_05_admin_approve_and_override_tracking(self):
        """Test Admin assignment pre-fills AI priority and flags overrides transparently"""
        print("\n--- TEST 5: Admin Approval and Override Tracking ---")
        complaint_in = ComplaintCreate(
            description="Street light flickering near house",
            location=Location(address="Kothrud Pune", latitude=18.5074, longitude=73.8077)
        )
        c = create_complaint(complaint_in, user=None)
        ai_prio = c.final_ai_priority or c.priority or "Medium"
        dept_id = c.department_id or "D5"
        officer_id = c.officer_id or "O8"
        
        # Scenario A: Admin accepts AI recommended priority
        req_as_is = ApproveAssignmentRequest(
            priority=ai_prio,
            department_id=dept_id,
            officer_id=officer_id,
            admin_remark="Approved as recommended"
        )
        c_approved = approve_and_assign_complaint(c.id, req_as_is)
        print(f"Approved As-Is: priority={c_approved.priority}, admin_verified_priority={c_approved.admin_verified_priority}, modified_fields={c_approved.ai_modified_fields}")
        self.assertEqual(c_approved.admin_verified_priority, ai_prio)
        self.assertNotIn("priority", c_approved.ai_modified_fields or [])
        
        # Scenario B: Admin overrides priority (e.g. AI recommended Critical, Admin changes to Low)
        c2 = create_complaint(ComplaintCreate(
            description="Water leaking slowly from municipal tap",
            location=Location(address="Viman Nagar", latitude=18.5679, longitude=73.9143)
        ), user=None)
        c2_dept_id = c2.department_id or "D2"
        c2_officer_id = c2.officer_id or "O3"
        req_override = ApproveAssignmentRequest(
            priority="Low",
            department_id=c2_dept_id,
            officer_id=c2_officer_id,
            admin_remark="Lowered priority after physical verification of minor drip"
        )
        c2_approved = approve_and_assign_complaint(c2.id, req_override)
        print(f"Approved Override: final_ai_priority={c2_approved.final_ai_priority}, admin_verified_priority={c2_approved.admin_verified_priority}, modified_fields={c2_approved.ai_modified_fields}")
        self.assertEqual(c2_approved.priority, "Low")
        self.assertEqual(c2_approved.admin_verified_priority, "Low")
        self.assertIn("priority", c2_approved.ai_modified_fields or [])

if __name__ == "__main__":
    unittest.main()

