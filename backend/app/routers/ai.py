from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Dict, Any, Optional
from app.services.department_decision import resolve_department_hybrid
from app.services.gemini_service import analyze_complaint_with_gemini

router = APIRouter()

class ClassifyRequest(BaseModel):
    description: str = Field(..., min_length=3, description="Complaint description text")
    location: Optional[str] = "Unknown"

@router.post("/classify-complaint")
def classify_complaint_endpoint(payload: ClassifyRequest):
    if not payload.description.strip():
        raise HTTPException(status_code=400, detail="Description cannot be empty")
        
    try:
        # Run Gemini analysis asynchronously or synchronously
        gemini_res = analyze_complaint_with_gemini(payload.description, payload.location or "Unknown")
    except Exception as e:
        print(f"[AI Endpoint Warning] Gemini call failed, using ML/rule fallback: {e}")
        gemini_res = None
        
    # Hybrid Decision Engine
    decision = resolve_department_hybrid(payload.description, gemini_result=gemini_res)
    return decision
