from typing import Dict, Any, Optional
from app.services.classification_policy import OFFICIAL_DEPARTMENTS, run_rule_engine
from app.services.ml_classifier import classify_complaint_ml

def resolve_department_hybrid(
    description: str,
    gemini_result: Optional[Dict[str, Any]] = None,
    ml_override_result: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    Hybrid AI + ML Department & Priority Decision Engine.
    Fuses ML Classifier prediction (Dept + Priority), Gemini semantic understanding (Dept + Priority),
    rule-based policies, and confidence thresholding into a single canonical department & priority recommendation.
    """
    # 1. Run ML Prediction
    if ml_override_result is not None:
        ml_res = ml_override_result
    else:
        ml_res = classify_complaint_ml(description) or {}
        
    ml_dept = str(ml_res.get("department", "General Services Department"))
    ml_dept_conf = float(ml_res.get("department_confidence", ml_res.get("confidence", 0.50)))
    ml_prio = str(ml_res.get("priority", "MEDIUM"))
    ml_prio_conf = float(ml_res.get("priority_confidence", 0.80))
    ml_signals = ml_res.get("supporting_signals", [])
    ml_subcat = str(ml_res.get("subcategory", "Civic Issue"))

    # 2. Extract Gemini Output if available
    gemini_dept = None
    gemini_conf = 0.0
    gemini_primary = "Civic Concern"
    gemini_priority = "MEDIUM"
    gemini_reason = ""
    
    if gemini_result:
        gemini_dept = gemini_result.get("suggested_department_name") or gemini_result.get("suggested_department")
        gemini_conf = float(gemini_result.get("confidence", 0.85))
        gemini_primary = str(gemini_result.get("primary_issue", "Civic Concern"))
        gemini_priority = str(gemini_result.get("priority", "MEDIUM")).upper()
        gemini_reason = str(gemini_result.get("reason", ""))

    # Canonicalize Gemini department name if valid
    gemini_matched = None
    if gemini_dept:
        gemini_matched = next(
            (d["name"] for d in OFFICIAL_DEPARTMENTS if d["name"].lower() == str(gemini_dept).strip().lower()),
            None
        )

    # 3. Run Rule Engine for Deterministic Signals
    rule_res = run_rule_engine(description)
    rule_dept = rule_res.get("suggested_department") if rule_res else None
    rule_prio = rule_res.get("priority") if rule_res else None

    # 4. Hybrid Decision Matrix
    final_dept = "General Services Department"
    final_prio = "Medium"
    final_conf = 0.50
    classification_conflict = False
    conflict_reasons = []
    verification_required = False
    decision_reason = ""

    # Check Department Agreement / Conflict
    if gemini_matched and gemini_matched != ml_dept and gemini_matched != "General Services Department" and ml_dept != "General Services Department":
        classification_conflict = True
        conflict_reasons.append(f"Department mismatch: ML predicted '{ml_dept}' ({int(ml_dept_conf*100)}%) vs Gemini recommended '{gemini_matched}' ({int(gemini_conf*100)}%).")

    # Check Priority Agreement / Conflict
    if gemini_result and ml_prio.upper() != gemini_priority.upper():
        classification_conflict = True
        conflict_reasons.append(f"Priority mismatch: ML predicted '{ml_prio}' ({int(ml_prio_conf*100)}%) vs Gemini recommended '{gemini_priority}'.")

    # Final Department Selection Logic
    if rule_res and rule_dept:
        final_dept = rule_dept
        final_conf = max(ml_dept_conf, 0.95)
        decision_reason = str(rule_res.get("reason", "Deterministic civic domain policy match."))
    elif gemini_matched and gemini_matched == ml_dept:
        final_dept = ml_dept
        final_conf = max(ml_dept_conf, gemini_conf)
        decision_reason = f"ML model ({int(ml_dept_conf*100)}% confidence) and Gemini semantic analysis consensus."
    elif ml_dept_conf >= 0.60 and ml_dept != "General Services Department":
        final_dept = ml_dept
        final_conf = ml_dept_conf
        decision_reason = f"ML model prediction ({int(ml_dept_conf*100)}% confidence)."
        if ml_dept_conf < 0.80:
            verification_required = True
    elif gemini_matched and gemini_matched != "General Services Department":
        final_dept = gemini_matched
        final_conf = gemini_conf
        decision_reason = f"Gemini semantic analysis recommendation ({int(gemini_conf*100)}% confidence)."
    else:
        final_dept = "General Services Department"
        final_conf = 0.50
        verification_required = True
        decision_reason = "Low-confidence AI classification across models. Admin verification required."

    # Final Priority Selection Logic
    # Prioritize CRITICAL/HIGH safety indicators if either Rule, ML, or Gemini detects extreme severity
    priority_order = {"LOW": 1, "MEDIUM": 2, "HIGH": 3, "CRITICAL": 4}
    ml_prio_rank = priority_order.get(ml_prio.upper(), 2)
    gem_prio_rank = priority_order.get(gemini_priority.upper(), 0) if gemini_result else ml_prio_rank
    rule_prio_rank = priority_order.get(rule_prio.upper(), 0) if rule_prio else 0

    max_prio_rank = max(ml_prio_rank, gem_prio_rank, rule_prio_rank)
    if max_prio_rank == 4:
        final_prio = "Critical"
    elif max_prio_rank == 3:
        final_prio = "High"
    elif max_prio_rank == 2:
        final_prio = "Medium"
    else:
        final_prio = "Low"

    formatted_ml_prio = ml_prio.strip().capitalize() if ml_prio else "Medium"
    formatted_gemini_prio = gemini_priority.strip().capitalize() if gemini_priority else "Medium"

    # Verification Flagging Conditions
    if final_conf < 0.75 or classification_conflict or final_dept == "General Services Department":
        verification_required = True

    # Map category
    dept_obj = next((d for d in OFFICIAL_DEPARTMENTS if d["name"] == final_dept), OFFICIAL_DEPARTMENTS[-1])

    # Extract primary issue safely
    primary_issue = gemini_primary
    if primary_issue == "Civic Concern":
        if rule_res and rule_res.get("primary_issue"):
            primary_issue = str(rule_res["primary_issue"])
        else:
            primary_issue = f"{dept_obj['category']} Issue"

    return {
        "detected_language": ml_res.get("detected_language", "English"),
        "ml": {
            "department": ml_dept,
            "department_confidence": ml_dept_conf,
            "priority": formatted_ml_prio,
            "priority_confidence": ml_prio_conf,
            "confidence": ml_dept_conf,
            "subcategory": ml_subcat,
            "supporting_signals": ml_signals,
            "detected_language": ml_res.get("detected_language", "English")
        },
        "gemini": {
            "department": gemini_matched or gemini_dept or "General Services Department",
            "confidence": gemini_conf,
            "primary_issue": gemini_primary,
            "priority": formatted_gemini_prio,
            "reason": gemini_reason
        },
        "final": {
            "department": final_dept,
            "department_id": dept_obj["id"],
            "category": dept_obj["category"],
            "subcategory": ml_subcat if final_dept == ml_dept else (gemini_result.get("subcategory", "Civic Concern") if gemini_result else "Civic Concern"),
            "primary_issue": primary_issue,
            "priority": final_prio,
            "confidence": final_conf,
            "reason": decision_reason,
            "verification_required": verification_required,
            "classification_conflict": classification_conflict,
            "conflict_reasons": conflict_reasons,
            "supporting_signals": ml_signals,
            "detected_language": ml_res.get("detected_language", "English")
        }
    }
