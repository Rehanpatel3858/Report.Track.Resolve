import os
import json
import urllib.request
from datetime import datetime, timezone
from typing import Dict, Any, Optional, List

from app.services.classification_policy import validate_and_resolve_department, OFFICIAL_DEPARTMENTS
from app.services.assignment_service import select_best_officer_for_department
from app.services.department_decision import resolve_department_hybrid
from app.schemas.all_schemas import AIRecommendation, GeminiDuplicateCheckResult

def _normalize_gemini_response(raw_text: str) -> Optional[Dict[str, Any]]:
    """
    Safely normalizes and validates external Gemini JSON output.
    Ensures that types, schema requirements, and official department names match expected contracts.
    """
    if not raw_text or not raw_text.strip():
        return None
    try:
        cleaned = raw_text.replace("```json", "").replace("```", "").strip()
        parsed = json.loads(cleaned)
        if not isinstance(parsed, dict):
            return None

        primary_issue = str(parsed.get("primary_issue", "Civic Concern")).strip()
        category = str(parsed.get("category", "General")).strip()
        subcategory = str(parsed.get("subcategory", "General Issue")).strip()
        suggested_dept = str(parsed.get("suggested_department_name") or parsed.get("suggested_department") or "General Services Department").strip()

        # Validate against official department names
        matched_dept = next(
            (d["name"] for d in OFFICIAL_DEPARTMENTS if d["name"].lower() == suggested_dept.lower()),
            "General Services Department"
        )

        raw_prio = str(parsed.get("priority", "Medium")).strip().upper()
        prio_map = {"CRITICAL": "Critical", "HIGH": "High", "MEDIUM": "Medium", "LOW": "Low"}
        priority = prio_map.get(raw_prio, "Medium")

        summary = str(parsed.get("summary", "")).strip()
        reason = str(parsed.get("reason", "")).strip()
        admin_remark = str(parsed.get("admin_remark", "")).strip()

        try:
            confidence = float(parsed.get("confidence", 0.90))
            confidence = max(0.0, min(1.0, confidence))
        except (ValueError, TypeError):
            confidence = 0.90

        conf_breakdown_raw = parsed.get("confidence_breakdown")
        if isinstance(conf_breakdown_raw, dict):
            conf_breakdown = {k: float(v) for k, v in conf_breakdown_raw.items() if isinstance(v, (int, float))}
        else:
            conf_breakdown = {
                "category": confidence,
                "priority": confidence,
                "department": confidence,
                "overall": confidence
            }

        verification_req = bool(parsed.get("verification_required", False))
        suspicious_ind = parsed.get("suspicious_indicators")
        if not isinstance(suspicious_ind, list):
            suspicious_ind = []
        suspicious_ind = [str(x) for x in suspicious_ind]

        return {
            "primary_issue": primary_issue,
            "category": category,
            "subcategory": subcategory,
            "suggested_department_name": matched_dept,
            "priority": priority,
            "summary": summary,
            "reason": reason,
            "admin_remark": admin_remark,
            "confidence": confidence,
            "confidence_breakdown": conf_breakdown,
            "verification_required": verification_req,
            "suspicious_indicators": suspicious_ind
        }
    except Exception as e:
        print(f"[Gemini Normalization Warning] Failed to parse/normalize response: {e}")
        return None

def analyze_complaint_with_gemini(description: str, location: str, image_url: Optional[str] = None) -> Dict[str, Any]:
    gemini_key = os.getenv("GEMINI_API_KEY")
    raw_ai_res = None

    if gemini_key:
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-pro:generateContent?key={gemini_key}"
            
            prompt = f"""You are classifying civic complaints for a municipal grievance management system.

Identify the PRIMARY issue described in the complaint, rather than merely matching superficial keywords. First determine what problem requires operational action.

Then select EXACTLY ONE department from the official department list:
1. Road & Transport Department
2. Water Supply Department
3. Drainage & Sewerage Department
4. Waste Management / Sanitation Department
5. Electrical / Street Lighting Department
6. Tree & Environment Department
7. Public Health Department
8. Public Infrastructure Department
9. Encroachment & Enforcement Department
10. General Services Department

IMPORTANT CLASSIFICATION RULES:
- A complaint mentioning roads, streets, or footpaths does NOT automatically belong to Road & Transport.
- Street vendors occupying a footpath or road = Encroachment & Enforcement Department
- Illegal stalls blocking a road/footpath = Encroachment & Enforcement Department
- Shopkeepers extending shops onto footpath = Encroachment & Enforcement Department
- Unauthorized construction/structures on public land = Encroachment & Enforcement Department
- Potholes / damaged road surface / cracks = Road & Transport Department
- Garbage / trash on road or market = Waste Management / Sanitation Department
- Fallen tree / tree branch blocking road = Tree & Environment Department
- Water pipeline leak / dirty tap water = Water Supply Department
- Blocked drain / overflowing sewage / manhole = Drainage & Sewerage Department
- Streetlight / public lamp broken = Electrical / Street Lighting Department

Complaint Details:
Description: "{description}"
Location: "{location}"

Return ONLY a raw JSON object (no markdown code blocks) with EXACTLY this structure:
{{
    "primary_issue": "Short summary of primary issue (e.g. Footpath encroachment by street vendors)",
    "category": "Encroachment",
    "subcategory": "Street Vendor Encroachment",
    "suggested_department_name": "Encroachment & Enforcement Department",
    "priority": "High",
    "summary": "1-sentence summary of issue.",
    "reason": "Clear 1-2 sentence rationale for priority and department selection.",
    "admin_remark": "Concise, professional instructions for the inspecting officer.",
    "confidence": 0.95
}}
"""
            data = {"contents": [{"parts": [{"text": prompt}]}]}
            req = urllib.request.Request(url, data=json.dumps(data).encode('utf-8'), headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=10.0) as response:
                if response.status == 200:
                    res_json = json.loads(response.read().decode('utf-8'))
                    text = res_json['candidates'][0]['content']['parts'][0]['text']
                    raw_ai_res = _normalize_gemini_response(text)
        except Exception as e:
            print(f"Gemini API analysis error: {e}")

    # Run policy classification validation and conflict resolution
    resolved = validate_and_resolve_department(description, raw_ai_res)

    return {
        "primary_issue": resolved["primary_issue"],
        "category": resolved["category"],
        "priority": resolved["priority"],
        "suggested_department": resolved["suggested_department_name"],
        "summary": description[:60] + "...",
        "reason": resolved["reason"],
        "confidence": resolved["confidence"]
    }

def generate_ai_recommendation(
    description: str,
    location: str,
    image_url: Optional[str] = None,
    category_hint: Optional[str] = None
) -> AIRecommendation:
    """
    Generates a complete AI Assignment Recommendation using Google Gemini AI,
    hybrid decision rules, ML classification, and officer workload analysis.
    Returns a strongly-typed AIRecommendation Pydantic v2 model.
    """
    gemini_key = os.getenv("GEMINI_API_KEY")
    raw_ai_res = None

    if gemini_key:
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-pro:generateContent?key={gemini_key}"
            
            prompt = f"""You are an expert AI Civic Grievance Triage System. Analyze the following complaint and prepare an AI Assignment Recommendation for the Admin.

Identify the PRIMARY issue described in the complaint, rather than merely matching superficial keywords.

Allowed Departments List (You MUST choose EXACTLY one from this list):
1. Road & Transport Department
2. Water Supply Department
3. Drainage & Sewerage Department
4. Waste Management / Sanitation Department
5. Electrical / Street Lighting Department
6. Tree & Environment Department
7. Public Health Department
8. Public Infrastructure Department
9. Encroachment & Enforcement Department
10. General Services Department

IMPORTANT RULES:
- Street vendors occupying a footpath or road = Encroachment & Enforcement Department
- Illegal stalls / shop extensions on footpath = Encroachment & Enforcement Department
- Potholes / damaged road surface = Road & Transport Department
- Garbage on road = Waste Management / Sanitation Department
- Fallen tree blocking road = Tree & Environment Department
- Water pipeline leak = Water Supply Department
- Blocked drain / sewage overflow = Drainage & Sewerage Department
- Broken streetlight = Electrical / Street Lighting Department

Complaint Details:
Description: "{description}"
Location: "{location}"
Image provided: {"Yes" if image_url else "No"}
Category Hint: "{category_hint or 'None'}"

Return ONLY raw JSON with EXACTLY this structure (no markdown formatting, no code blocks):
{{
    "primary_issue": "Footpath encroachment by street vendors",
    "category": "Encroachment",
    "subcategory": "Street Vendor Encroachment",
    "priority": "High",
    "suggested_department_name": "Encroachment & Enforcement Department",
    "summary": "1-sentence summary of issue.",
    "reason": "Clear 1-2 sentence rationale for priority and department selection.",
    "admin_remark": "Please inspect the reported location, assess the encroachment, and take enforcement action.",
    "confidence": 0.95,
    "confidence_breakdown": {{
        "category": 0.95,
        "priority": 0.92,
        "department": 0.95,
        "overall": 0.95
    }},
    "verification_required": false,
    "suspicious_indicators": []
}}
"""
            data = {"contents": [{"parts": [{"text": prompt}]}]}
            req = urllib.request.Request(url, data=json.dumps(data).encode('utf-8'), headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=10.0) as response:
                if response.status == 200:
                    res_json = json.loads(response.read().decode('utf-8'))
                    text = res_json['candidates'][0]['content']['parts'][0]['text']
                    raw_ai_res = _normalize_gemini_response(text)
        except Exception as e:
            print(f"Gemini API recommendation error: {e}")

    # Run Hybrid Decision Engine (ML + Gemini + Rules)
    hybrid_res = resolve_department_hybrid(description, gemini_result=raw_ai_res)
    final_info = hybrid_res["final"]
    ml_info = hybrid_res["ml"]
    gemini_info = hybrid_res["gemini"]

    # Select real officer with lowest workload from backend officer list
    best_officer = select_best_officer_for_department(final_info["department_id"])

    admin_remark = "Please inspect the reported location, assess the situation, and take appropriate action. Upload evidence after resolution."
    if raw_ai_res and raw_ai_res.get("admin_remark"):
        admin_remark = str(raw_ai_res["admin_remark"])
    elif final_info["department"] == "Encroachment & Enforcement Department":
        admin_remark = "Please inspect the site, remove unauthorized encroachment/vendors from public footpath/road, and upload work proof."

    default_breakdown = {
        "category": float(final_info["confidence"]),
        "priority": float(final_info["confidence"]),
        "department": float(final_info["confidence"]),
        "overall": float(final_info["confidence"])
    }
    confidence_breakdown = raw_ai_res.get("confidence_breakdown", default_breakdown) if raw_ai_res else default_breakdown

    recommendation_data: Dict[str, Any] = {
        "primary_issue": str(final_info.get("primary_issue", "Civic Issue")),
        "category": str(final_info.get("category", "General")),
        "subcategory": str(final_info.get("subcategory", "General Issue")),
        "priority": str(final_info["priority"]),
        "final_ai_priority": str(final_info["priority"]),
        "suggested_department_id": str(final_info["department_id"]),
        "suggested_department_name": str(final_info["department"]),
        "suggested_officer_id": best_officer["officer_id"] if best_officer else None,
        "suggested_officer_name": best_officer["officer_name"] if best_officer else None,
        "suggested_officer_active_workload": int(best_officer["active_workload"]) if best_officer else 0,
        "admin_remark": admin_remark,
        "reason": str(final_info["reason"]),
        "confidence": float(final_info["confidence"]),
        "confidence_breakdown": confidence_breakdown,
        "verification_required": bool(final_info["verification_required"]),
        "suspicious_indicators": raw_ai_res.get("suspicious_indicators", []) if raw_ai_res else [],
        "ml_department": str(ml_info.get("department")),
        "ml_confidence": float(ml_info.get("department_confidence", 0.5)),
        "ml_priority": str(ml_info.get("priority")),
        "ml_priority_confidence": float(ml_info.get("priority_confidence", 0.8)),
        "ml_supporting_signals": [str(s) for s in ml_info.get("supporting_signals", [])],
        "gemini_department": str(gemini_info.get("department")) if gemini_info.get("department") else None,
        "gemini_confidence": float(gemini_info.get("confidence", 0.0)),
        "gemini_priority": str(gemini_info.get("priority")) if gemini_info.get("priority") else None,
        "classification_conflict": bool(final_info.get("classification_conflict", False)),
        "conflict_reasons": [str(r) for r in final_info.get("conflict_reasons", [])],
        "analysis_version": 1,
        "model_version": "3.1",
        "analysis_timestamp": datetime.now(timezone.utc).isoformat()
    }

    validated = AIRecommendation.model_validate(recommendation_data)
    return validated

def verify_duplicate_with_gemini(
    new_description: str,
    existing_description: str,
    new_category: str = "",
    existing_category: str = "",
    new_location: str = "",
    existing_location: str = ""
) -> Optional[Dict[str, Any]]:
    gemini_key = os.getenv("GEMINI_API_KEY")
    if not gemini_key:
        return None

    try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-pro:generateContent?key={gemini_key}"
        
        prompt = f"""You are an expert civic grievance duplicate analyzer. Compare these two civic complaints:

Complaint 1 (New):
Description: "{new_description}"
Category: "{new_category}"
Location: "{new_location}"

Complaint 2 (Existing):
Description: "{existing_description}"
Category: "{existing_category}"
Location: "{existing_location}"

Determine whether both complaints describe the EXACT SAME physical civic issue at or near the same location, even if reported with different wording.

Return ONLY a raw JSON object (no markdown code blocks) with EXACTLY this structure:
{{
    "same_issue": true,
    "similarity": 0.91,
    "reason": "Both complaints describe road damage caused by potholes at the same location."
}}
"""
        data = {"contents": [{"parts": [{"text": prompt}]}]}
        req = urllib.request.Request(url, data=json.dumps(data).encode('utf-8'), headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=10.0) as response:
            if response.status == 200:
                res_json = json.loads(response.read().decode('utf-8'))
                text = res_json['candidates'][0]['content']['parts'][0]['text']
                cleaned = text.replace("```json", "").replace("```", "").strip()
                parsed = json.loads(cleaned)
                
                validated = GeminiDuplicateCheckResult.model_validate(parsed)
                return validated.model_dump()
    except Exception as e:
        print(f"Gemini API duplicate check exception: {e}")
        
    return None
