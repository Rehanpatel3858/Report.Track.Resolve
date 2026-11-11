import os
import joblib
import numpy as np
import pandas as pd
from typing import Dict, Any, List

from ml.multilingual_preprocessing import normalize_multilingual_text, detect_language

_DEPT_MODEL_PIPELINE = None
_PRIO_MODEL_PIPELINE = None

def get_dept_model():
    global _DEPT_MODEL_PIPELINE
    if _DEPT_MODEL_PIPELINE is None:
        base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
        model_path = os.path.join(base_dir, "ml", "models", "department_classifier.joblib")
        if os.path.exists(model_path):
            try:
                _DEPT_MODEL_PIPELINE = joblib.load(model_path)
            except Exception as e:
                print(f"[ML Classifier Warning] Failed to load Department model from {model_path}: {e}")
                _DEPT_MODEL_PIPELINE = None
        else:
            print(f"[ML Classifier Warning] Department model artifact not found at {model_path}")
    return _DEPT_MODEL_PIPELINE

def get_prio_model():
    global _PRIO_MODEL_PIPELINE
    if _PRIO_MODEL_PIPELINE is None:
        base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
        model_path = os.path.join(base_dir, "ml", "models", "priority_classifier.joblib")
        if os.path.exists(model_path):
            try:
                _PRIO_MODEL_PIPELINE = joblib.load(model_path)
            except Exception as e:
                print(f"[ML Classifier Warning] Failed to load Priority model from {model_path}: {e}")
                _PRIO_MODEL_PIPELINE = None
        else:
            print(f"[ML Classifier Warning] Priority model artifact not found at {model_path}")
    return _PRIO_MODEL_PIPELINE

DEPARTMENT_SUBCATEGORY_MAP = {
    "Road & Transport Department": "Pothole & Road Repair",
    "Water Supply Department": "Pipeline Repair & Supply",
    "Drainage & Sewerage Department": "Sewerage & Drainage Maintenance",
    "Waste Management / Sanitation Department": "Garbage & Waste Clearance",
    "Electrical / Street Lighting Department": "Streetlight & Electrical Maintenance",
    "Tree & Environment Department": "Fallen Tree & Branch Hazard",
    "Public Health Department": "Sanitation & Disease Vector Control",
    "Public Infrastructure Department": "Public Infrastructure Maintenance",
    "Encroachment & Enforcement Department": "Street Vendor / Public Space Encroachment",
    "General Services Department": "General Civic Concern"
}

def extract_supporting_signals(text: str, department: str) -> List[str]:
    text_lower = text.lower()
    signals = []
    
    signal_keywords = {
        "Encroachment & Enforcement Department": [
            "vendor", "venders", "thela", "stall", "footpath", "foothpath", "occupy",
            "blocking", "unauthorized", "encroachment", "hawker", "अतिक्रमण", "फेरीवाला",
            "ठेला", "हातगाडी", "कब्जा", "feriwala", "atikraman", "hatgadi"
        ],
        "Road & Transport Department": [
            "pothole", "gaddha", "road damage", "damaged road", "crack", "surface", "divider",
            "खड्डा", "गड्ढा", "रस्ता", "सड़क", "khadda", "rasta", "chalan"
        ],
        "Water Supply Department": [
            "water leak", "pipeline", "pipe", "pani", "supply", "dirty water", "contaminated",
            "पानी", "पाणी", "गळती", "लीक", "panyachi", "nal"
        ],
        "Drainage & Sewerage Department": [
            "drain", "nala", "sewage", "manhole", "overflow", "blocked drain",
            "नाला", "गटार", "सांडपाणी", "तुंबला", "tumbla", "gatar"
        ],
        "Waste Management / Sanitation Department": [
            "garbage", "kachra", "trash", "waste", "dumped", "litter", "chemical", "medical",
            "कचरा", "घाण", "दुर्गंधी", "ghaan"
        ],
        "Electrical / Street Lighting Department": [
            "light", "streetlight", "pole", "electric", "wire", "band", "live wire", "spark",
            "लाइट", "दिवे", "विजेचा", "खांब", "अंधार", "andhar"
        ],
        "Tree & Environment Department": [
            "tree", "branch", "fallen", "ped", "trimming",
            "झाड", "पेड़", "फांदी", "jhad", "phandi"
        ],
        "Public Health Department": [
            "mosquito", "macchar", "disease", "unhygienic", "sanitation", "dengue",
            "मच्छर", "डास", "डेंग्यू", "dengue", "dasanchi"
        ],
        "Public Infrastructure Department": [
            "toilet", "bench", "park", "facility", "building",
            "शौचालय", "बाकडे", "बेंच", "shauchalay", "bench"
        ]
    }
    
    dept_keywords = signal_keywords.get(department, [])
    for kw in dept_keywords:
        if kw in text_lower or kw in text:
            signals.append(kw)
            
    if not signals:
        words = [w for w in text_lower.split() if len(w) > 3][:3]
        signals.extend(words)
        
    return list(dict.fromkeys(signals))[:4]

def _calculate_model_confidence(model: Any, clean_text: str) -> float:
    try:
        if hasattr(model, "predict_proba"):
            probs = model.predict_proba([clean_text])[0]
            return float(np.max(probs))
        elif hasattr(model, "decision_function"):
            df_scores = model.decision_function([clean_text])[0]
            if isinstance(df_scores, np.ndarray) and len(df_scores) > 1:
                exp_scores = np.exp(df_scores - np.max(df_scores))
                probs = exp_scores / exp_scores.sum()
                return float(np.max(probs))
            elif isinstance(df_scores, (int, float, np.number)):
                return float(1 / (1 + np.exp(-df_scores)))
    except Exception:
        pass
    return 0.85

def classify_complaint_ml(description: str) -> Dict[str, Any]:
    lang_info = detect_language(description)
    detected_lang = lang_info["language"]

    dept_model = get_dept_model()
    prio_model = get_prio_model()

    if dept_model is None:
        return {
            "department": "General Services Department",
            "department_confidence": 0.50,
            "priority": "MEDIUM",
            "priority_confidence": 0.50,
            "confidence": 0.50,
            "subcategory": "General Civic Concern",
            "supporting_signals": ["Model unavailable"],
            "detected_language": detected_lang,
            "status": "fallback"
        }
        
    try:
        clean_text = normalize_multilingual_text(description)
        if not clean_text:
            return {
                "department": "General Services Department",
                "department_confidence": 0.50,
                "priority": "MEDIUM",
                "priority_confidence": 0.50,
                "confidence": 0.50,
                "subcategory": "General Civic Concern",
                "supporting_signals": ["Empty input"],
                "detected_language": detected_lang,
                "status": "fallback"
            }
            
        dept_pred = dept_model.predict([clean_text])[0]
        dept_conf = _calculate_model_confidence(dept_model, clean_text)
        dept_conf = max(0.60, min(0.99, round(dept_conf, 2)))

        prio_pred = "MEDIUM"
        prio_conf = 0.80
        if prio_model is not None:
            prio_pred = prio_model.predict([clean_text])[0]
            prio_conf = _calculate_model_confidence(prio_model, clean_text)
            prio_conf = max(0.60, min(0.99, round(prio_conf, 2)))

        subcategory = DEPARTMENT_SUBCATEGORY_MAP.get(dept_pred, "Civic Concern")
        signals = extract_supporting_signals(description, dept_pred)
        
        overall_conf = round((dept_conf + prio_conf) / 2, 2)

        return {
            "department": str(dept_pred),
            "department_confidence": dept_conf,
            "priority": str(prio_pred),
            "priority_confidence": prio_conf,
            "confidence": overall_conf,
            "subcategory": subcategory,
            "supporting_signals": signals,
            "detected_language": detected_lang,
            "status": "success"
        }
    except Exception as e:
        print(f"[ML Classifier Error] {e}")
        return {
            "department": "General Services Department",
            "department_confidence": 0.50,
            "priority": "MEDIUM",
            "priority_confidence": 0.50,
            "confidence": 0.50,
            "subcategory": "General Civic Concern",
            "supporting_signals": ["ML error"],
            "detected_language": detected_lang,
            "status": "error"
        }


