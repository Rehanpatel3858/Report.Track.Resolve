import os
import sys

# Ensure UTF-8 stdout encoding for Windows console
if sys.platform == 'win32' and hasattr(sys.stdout, "reconfigure"):
    getattr(sys.stdout, "reconfigure")(encoding='utf-8')

sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from app.services.department_decision import resolve_department_hybrid
from app.services.gemini_service import generate_ai_recommendation
from app.schemas.all_schemas import AIRecommendation

def run_tests():
    print("=" * 80)
    print("CIVICRESOLVE — 6 EXACT BENCHMARK CASES TEST SUITE (Section 20)")
    print("=" * 80)

    test_cases = [
        (
            "TEST 1 — Marathi Waste",
            "कचरा उचलला नाही. कचरा गाडी अजून आलेली नाही.",
            "Waste Management / Sanitation Department",
            ["High"]
        ),
        (
            "TEST 2 — Marathi Water",
            "आमच्या भागात दोन दिवसांपासून पाणी येत नाही.",
            "Water Supply Department",
            ["High"]
        ),
        (
            "TEST 3 — Marathi Drainage",
            "नाल्यात पाणी तुंबले आहे आणि सांडपाणी रस्त्यावर आले आहे.",
            "Drainage & Sewerage Department",
            ["High", "Critical"]
        ),
        (
            "TEST 4 — Marathi Tree",
            "मोठे झाड रस्त्यावर पडण्याच्या स्थितीत आहे.",
            "Tree & Environment Department",
            ["High", "Critical"]
        ),
        (
            "TEST 5 — English Waste",
            "Garbage has not been collected for three days and waste is piling up near residential buildings.",
            "Waste Management / Sanitation Department",
            ["High"]
        ),
        (
            "TEST 6 — Hinglish Waste",
            "Teen din se kachra pickup nahi hua aur road ke side bahut garbage jama hai.",
            "Waste Management / Sanitation Department",
            ["High"]
        )
    ]

    all_passed = True
    for name, text, exp_dept, exp_prios in test_cases:
        hybrid = resolve_department_hybrid(text)
        final = hybrid["final"]
        rec: AIRecommendation = generate_ai_recommendation(text, "Benchmark Location")

        dept_match = (final["department"] == exp_dept)
        prio_match = (final["priority"] in exp_prios)
        rec_dept_match = (rec.suggested_department_name == exp_dept)
        rec_prio_match = (rec.priority in exp_prios)

        passed = dept_match and prio_match and rec_dept_match and rec_prio_match
        if not passed:
            all_passed = False

        status_str = "[PASS]" if passed else "[FAIL]"
        print(f"\n{status_str} {name}")
        print(f"  Input Text:       \"{text}\"")
        print(f"  Hybrid Dept:      {final['department']} (Expected: {exp_dept})")
        print(f"  Hybrid Priority:  {final['priority']} (Expected: {' / '.join(exp_prios)})")
        print(f"  AI Rec Dept:      {rec.suggested_department_name}")
        print(f"  AI Rec Priority:  {rec.priority}")
        print(f"  AI Rec Schema:    isinstance={isinstance(rec, AIRecommendation)}")
        print(f"  Reason:           {final['reason']}")

    print("\n" + "=" * 80)
    if all_passed:
        print("ALL 6 BENCHMARK CASES PASSED WITH 100% ACCURACY!")
    else:
        print("SOME TESTS FAILED!")
        sys.exit(1)
    print("=" * 80)

if __name__ == "__main__":
    run_tests()
