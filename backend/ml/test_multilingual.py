import os
import sys

# Ensure root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.services.ml_classifier import classify_complaint_ml
from app.services.department_decision import resolve_department_hybrid

MULTILINGUAL_TEST_CASES = [
    # 1. English
    {
        "text": "street vendors occupying the footpath",
        "expected": "Encroachment & Enforcement Department",
        "lang_mode": "English"
    },
    {
        "text": "There is a large pothole on the main road",
        "expected": "Road & Transport Department",
        "lang_mode": "English"
    },
    {
        "text": "Water pipeline is leaking near municipal gate",
        "expected": "Water Supply Department",
        "lang_mode": "English"
    },
    {
        "text": "Uncollected garbage dumped on roadside",
        "expected": "Waste Management / Sanitation Department",
        "lang_mode": "English"
    },
    {
        "text": "Streetlight is not working on main avenue",
        "expected": "Electrical / Street Lighting Department",
        "lang_mode": "English"
    },

    # 2. Hindi (Devanagari)
    {
        "text": "फुटपाथ पर ठेले वालों ने कब्जा कर लिया है",
        "expected": "Encroachment & Enforcement Department",
        "lang_mode": "Hindi (Devanagari)"
    },
    {
        "text": "सड़क पर बहुत बड़ा गड्ढा है",
        "expected": "Road & Transport Department",
        "lang_mode": "Hindi (Devanagari)"
    },
    {
        "text": "पानी की पाइपलाइन लीक हो रही है",
        "expected": "Water Supply Department",
        "lang_mode": "Hindi (Devanagari)"
    },
    {
        "text": "स्ट्रीट लाइट बंद है",
        "expected": "Electrical / Street Lighting Department",
        "lang_mode": "Hindi (Devanagari)"
    },
    {
        "text": "नाला ब्लॉक है और गंदा पानी बह रहा है",
        "expected": "Drainage & Sewerage Department",
        "lang_mode": "Hindi (Devanagari)"
    },

    # 3. Marathi (Devanagari)
    {
        "text": "फुटपाथवर फेरीवाल्यांनी अतिक्रमण केले आहे",
        "expected": "Encroachment & Enforcement Department",
        "lang_mode": "Marathi (Devanagari)"
    },
    {
        "text": "रस्त्यावर मोठा खड्डा आहे",
        "expected": "Road & Transport Department",
        "lang_mode": "Marathi (Devanagari)"
    },
    {
        "text": "पाण्याची पाइपलाइन लीक होत आहे",
        "expected": "Water Supply Department",
        "lang_mode": "Marathi (Devanagari)"
    },
    {
        "text": "स्ट्रीट लाईट बंद आहे",
        "expected": "Electrical / Street Lighting Department",
        "lang_mode": "Marathi (Devanagari)"
    },
    {
        "text": "नाला तुंबला आहे",
        "expected": "Drainage & Sewerage Department",
        "lang_mode": "Marathi (Devanagari)"
    },
    {
        "text": "झाड रस्त्यावर पडले आहे",
        "expected": "Tree & Environment Department",
        "lang_mode": "Marathi (Devanagari)"
    },

    # 4. Hinglish (Roman Hindi)
    {
        "text": "street venders ne foothpath pr thela laga re hai",
        "expected": "Encroachment & Enforcement Department",
        "lang_mode": "Hinglish"
    },
    {
        "text": "road pe bada pothole hai",
        "expected": "Road & Transport Department",
        "lang_mode": "Hinglish"
    },
    {
        "text": "pani ki pipeline leak ho rahi hai",
        "expected": "Water Supply Department",
        "lang_mode": "Hinglish"
    },
    {
        "text": "street light band hai",
        "expected": "Electrical / Street Lighting Department",
        "lang_mode": "Hinglish"
    },
    {
        "text": "kachra bahut jama hai",
        "expected": "Waste Management / Sanitation Department",
        "lang_mode": "Hinglish"
    },

    # 5. Roman Marathi
    {
        "text": "footpath var feriwalyanni atikraman kele aahe",
        "expected": "Encroachment & Enforcement Department",
        "lang_mode": "Roman Marathi"
    },
    {
        "text": "rastyavar motha khadda aahe",
        "expected": "Road & Transport Department",
        "lang_mode": "Roman Marathi"
    },

    # 6. Mixed Languages & Hard Negatives
    {
        "text": "Footpath वर vendors ने कब्जा केला आहे",
        "expected": "Encroachment & Enforcement Department",
        "lang_mode": "Mixed"
    },
    {
        "text": "Road is completely fine but illegal hawkers block the walking path",
        "expected": "Encroachment & Enforcement Department",
        "lang_mode": "Hard Negative"
    },
    {
        "text": "Traffic is blocked because a pothole has damaged the road",
        "expected": "Road & Transport Department",
        "lang_mode": "Hard Negative"
    }
]

def run_tests():
    print("=" * 80)
    print("CIVICRESOLVE — MULTILINGUAL ML & HYBRID CLASSIFICATION SUITE")
    print("=" * 80)

    ml_passed = 0
    hybrid_passed = 0
    total = len(MULTILINGUAL_TEST_CASES)

    print("\n--- PART 1: MULTILINGUAL DIRECT ML MODEL EVALUATION ---")
    import io
    if hasattr(sys.stdout, 'reconfigure'):
        getattr(sys.stdout, 'reconfigure')(encoding='utf-8')

    for i, t in enumerate(MULTILINGUAL_TEST_CASES, 1):
        res = classify_complaint_ml(t["text"])
        pred_dept = res["department"]
        conf = res["confidence"]
        lang = res.get("detected_language", "Unknown")

        status = "PASS" if pred_dept == t["expected"] else "FAIL"
        if status == "PASS":
            ml_passed += 1

        print(f"Test #{i:02d} [{status}] ({t['lang_mode']})")
        try:
            print(f"  Input:    '{t['text']}'")
        except UnicodeEncodeError:
            print(f"  Input:    {t['text'].encode('utf-8')}")
        print(f"  Detected: Language: {lang} | Predicted: {pred_dept} ({int(conf*100)}%)")
        print(f"  Signals:  {res['supporting_signals']}\n")

    print(f"Direct ML Pass Rate: {ml_passed}/{total} ({ml_passed/total*100:.1f}%)")

    print("\n--- PART 2: HYBRID DECISION ENGINE EVALUATION ---")
    for i, t in enumerate(MULTILINGUAL_TEST_CASES, 1):
        mock_gemini = {
            "suggested_department_name": t["expected"],
            "confidence": 0.92,
            "primary_issue": t["expected"].split()[0] + " issue",
            "priority": "High"
        }
        res = resolve_department_hybrid(t["text"], gemini_result=mock_gemini)
        final_dept = res["final"]["department"]
        status = "PASS" if final_dept == t["expected"] else "FAIL"
        if status == "PASS":
            hybrid_passed += 1
        print(f"Hybrid #{i:02d} [{status}] ({t['lang_mode']}): '{t['text'][:35]}...' -> {final_dept}")

    print(f"\nHybrid Engine Pass Rate: {hybrid_passed}/{total} ({hybrid_passed/total*100:.1f}%)")

    print("\n" + "=" * 80)
    if ml_passed >= total - 2 and hybrid_passed == total:
        print("MULTILINGUAL CLASSIFICATION TEST SUITE PASSED SUCCESSFULLY! [OK]")
    else:
        print(f"TEST SUITE COMPLETED: ML {ml_passed}/{total} | Hybrid {hybrid_passed}/{total}")
    print("=" * 80)

if __name__ == "__main__":
    run_tests()
