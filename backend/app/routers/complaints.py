from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
import uuid

from app.schemas.all_schemas import ComplaintCreate, Complaint, StatusUpdate, AIAnalysis, PublicComplaint, User
from app.data.demo_data import get_db, get_users
from app.services.gemini_service import analyze_complaint_with_gemini
from app.services.duplicate_service import detect_duplicate
from app.routers.auth import optional_current_user

router = APIRouter()

@router.post("/analyze", response_model=AIAnalysis)
def analyze_complaint(complaint: ComplaintCreate):
    return analyze_complaint_with_gemini(complaint.description, complaint.location.address or "Unknown", complaint.image_url)

@router.post("/check-duplicate")
def check_duplicate(complaint: ComplaintCreate):
    duplicate = detect_duplicate(
        complaint.description, 
        complaint.category, 
        complaint.location.latitude, 
        complaint.location.longitude
    )
    if duplicate:
        return duplicate
    return {"duplicate": None}

@router.post("", response_model=Complaint)
def create_complaint(complaint: ComplaintCreate, user: Optional[User] = Depends(optional_current_user)):
    db = get_db()
    
    if complaint.ai_analysis:
        analysis = complaint.ai_analysis.dict()
    else:
        location_str = complaint.location.address or "Unknown"
        analysis = analyze_complaint_with_gemini(complaint.description, location_str, complaint.image_url)
    
    now = datetime.utcnow().isoformat()
    new_complaint = Complaint(
        id=f"GRV-{1000 + len(db) + 1}",
        description=complaint.description,
        category=complaint.category or analysis["category"],
        location=complaint.location,
        image_url=complaint.image_url,
        
        ai_category=analysis["category"],
        ai_priority=analysis["priority"],
        ai_department=analysis["suggested_department"],
        ai_summary=analysis.get("summary"),
        ai_reason=analysis.get("reason"),
        ai_confidence=analysis["confidence"],
        
        status="Awaiting Admin Review",
        progress=0,
        citizen_id=user.id if user else "GUEST",
        created_at=now,
        updated_at=now,
        support_count=1
    )
    
    db.append(new_complaint)
    return new_complaint

@router.get("/me", response_model=List[Complaint])
def get_my_complaints(user: User = Depends(optional_current_user)):
    db = get_db()
    if user:
        return [c for c in db if c.citizen_id == user.id]
    # For demo guests, we could track by localstorage, but let's just return empty for guests here
    return []

@router.get("", response_model=List[Complaint])
def get_complaints():
    return get_db()

@router.get("/public/{id}", response_model=PublicComplaint)
def get_public_complaint(id: str):
    db = get_db()
    for c in db:
        if c.id == id:
            return PublicComplaint(
                id=c.id,
                description=c.description,
                category=c.category,
                priority=c.priority,
                location=c.location,
                status=c.status,
                progress=c.progress,
                department_id=c.department_id,
                department_name=c.department_name,
                created_at=c.created_at,
                expected_resolution=c.expected_resolution,
                support_count=c.support_count,
                image_url=c.image_url,
                before_image=c.before_image,
                after_image=c.after_image,
                officer_remark=c.officer_remark
            )
    raise HTTPException(status_code=404, detail="Complaint not found")

@router.get("/{id}", response_model=Complaint)
def get_complaint(id: str):
    db = get_db()
    for c in db:
        if c.id == id:
            return c
    raise HTTPException(status_code=404, detail="Complaint not found")

@router.post("/{id}/support")
def support_complaint(id: str):
    db = get_db()
    for c in db:
        if c.id == id:
            c.support_count += 1
            return {"message": "Supported", "support_count": c.support_count}
    raise HTTPException(status_code=404, detail="Complaint not found")

class VerifyRequest(BaseModel):
    resolved: bool

@router.post("/public/{id}/verify")
def verify_complaint(id: str, payload: VerifyRequest):
    db = get_db()
    for c in db:
        if c.id == id:
            if payload.resolved:
                c.status = "Resolved"
                c.progress = 100
            else:
                c.status = "Reopened"
            return {"message": "Verification recorded", "status": c.status}
    raise HTTPException(status_code=404, detail="Complaint not found")
