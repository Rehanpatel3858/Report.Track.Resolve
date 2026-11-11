from typing import Dict, Any
from app.services.department_decision import resolve_department_hybrid

def classify_complaint(description: str) -> Dict[str, Any]:
    decision = resolve_department_hybrid(description)
    final = decision["final"]
    return {
        "category": final["category"],
        "department": final["department"],
        "confidence": int(final["confidence"] * 100)
    }

def calculate_priority(category: str, description: str) -> str:
    decision = resolve_department_hybrid(description)
    return str(decision["final"]["priority"])

def get_ai_analysis(description: str) -> Dict[str, Any]:
    decision = resolve_department_hybrid(description)
    final = decision["final"]
    return {
        "category": final["category"],
        "priority": final["priority"],
        "department": final["department"],
        "confidence": int(final["confidence"] * 100)
    }
