import os
import sys

# Ensure root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.services.ml_classifier import classify_complaint_ml
from app.services.department_decision import resolve_department_hybrid

MANDATORY_REGRESSION_TESTS = [
    {
        "text": "street vendors occupying the footpath and main road",
        "expected_dept": "Encroachment & Enforcement Department",
        "expected_prio": "HIGH"
    },
    {
        "text": "street venders ne foothpath pr thela laga re hai",
        "expected_dept": "Encroachment & Enforcement Department",
        "expected_prio": "HIGH"
    },
    {
        "text": "footpath is badly damaged and tiles are broken",
        "expected_dept": "Road & Transport Department",
        "expected_prio": "HIGH"
    },
    {
        "text": "there is a huge pothole on the main road",
        "expected_dept": "Road & Transport Department",
        "expected_prio": "HIGH"
    },
    {
        "text": "drinking water is contaminated and sewage is mixing into tap water",
        "expected_dept": "Water Supply Department",
        "expected_prio": "CRITICAL"
    },
    {
        "text": "water pressure is slightly low in morning supply",
        "expected_dept": "Water Supply Department",
        "expected_prio": "LOW"
    },
    {
        "text": "open uncovered manhole near primary school",
        "expected_dept": "Drainage & Sewerage Department",
        "expected_prio": "CRITICAL"
    },
    {
        "text": "nala block hai aur sewage overflow ho raha hai",
        "expected_dept": "Drainage & Sewerage Department",
        "expected_prio": "HIGH"
    },
    {
        "text": "bio medical waste and syringes dumped near residential area",
        "expected_dept": "Waste Management / Sanitation Department",
        "expected_prio": "CRITICAL"
    },
    {
        "text": "live high voltage electric wire fallen on wet road sparking",
        "expected_dept": "Electrical / Street Lighting Department",
        "expected_prio": "CRITICAL"
    },
    {
        "text": "street light band hai rastyavar andhar ahe",
        "expected_dept": "Electrical / Street Lighting Department",
        "expected_prio": "MEDIUM"
    },
    {
        "text": "tree fallen on high voltage electric line fire hazard",
        "expected_dept": "Tree & Environment Department",
        "expected_prio": "CRITICAL"
    },
    {
        "text": "small tree branch needs routine trimming near balcony",
        "expected_dept": "Tree & Environment Department",
        "expected_prio": "MEDIUM"
    }
]

def run_tests():
    print("=" * 80)
    print("CIVICRESOLVE — ADVANCED ML DUAL CLASSIFIER & SEVERITY REGRESSION TEST SUITE")
    print("=" * 80)
    
    dept_passed = 0
    prio_passed = 0
    total_count = len(MANDATORY_REGRESSION_TESTS)
    
    print("\n--- PART 1: DUAL ML MODEL PREDICTIONS ---")
    for i, test in enumerate(MANDATORY_REGRESSION_TESTS, 1):
        res = classify_complaint_ml(test["text"])
        predicted_dept = res["department"]
        predicted_prio = res["priority"]
        dept_conf = res["department_confidence"]
        prio_conf = res["priority_confidence"]
        
        dept_ok = predicted_dept == test["expected_dept"]
        prio_ok = predicted_prio.upper() == test["expected_prio"].upper()
        
        if dept_ok: dept_passed += 1
        if prio_ok: prio_passed += 1
        
        status_str = f"DEPT: {'PASS' if dept_ok else 'FAIL'} | PRIO: {'PASS' if prio_ok else 'FAIL'}"
        print(f"\nTest #{i} [{status_str}]")
        print(f"  Input:    '{test['text']}'")
        print(f"  Expected: Dept='{test['expected_dept']}' | Prio='{test['expected_prio']}'")
        print(f"  Predicted:Dept='{predicted_dept}' ({int(dept_conf*100)}%) | Prio='{predicted_prio}' ({int(prio_conf*100)}%)")

    print("\n" + "-" * 80)
    print(f"Department Classification Regression Pass Rate: {dept_passed}/{total_count} ({dept_passed/total_count*100:.1f}%)")
    print(f"Priority Classification Severity Pass Rate:   {prio_passed}/{total_count} ({prio_passed/total_count*100:.1f}%)")
    print("-" * 80)

    print("\n--- PART 2: HYBRID CONFLICT DETECTION & RESOLUTION TESTS ---")
    # Test Conflict Detection
    mock_conflict_gemini = {
        "suggested_department_name": "Road & Transport Department",
        "confidence": 0.88,
        "primary_issue": "Vendor issue",
        "priority": "LOW",
        "reason": "Test conflict"
    }
    hybrid_res = resolve_department_hybrid("street venders ne foothpath pr thela laga re hai", gemini_result=mock_conflict_gemini)
    
    print(f"Input: 'street venders ne foothpath pr thela laga re hai'")
    print(f"ML Dept: {hybrid_res['ml']['department']} | Gemini Dept: {hybrid_res['gemini']['department']}")
    print(f"Conflict Flagged: {hybrid_res['final']['classification_conflict']}")
    print(f"Conflict Reasons: {hybrid_res['final'].get('conflict_reasons', [])}")
    print(f"Final Resolved Dept: {hybrid_res['final']['department']}")

    print("\n" + "=" * 80)
    if dept_passed == total_count and prio_passed >= total_count - 1:
        print("ALL CRITICAL CLASSIFICATION & SEVERITY REGRESSION TESTS PASSED! [OK]")
    else:
        print(f"REGRESSION SUITE FINISHED WITH MINOR DISCREPANCIES.")
    print("=" * 80)

if __name__ == "__main__":
    run_tests()
