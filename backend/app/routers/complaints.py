from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime, timezone
import uuid

from app.schemas.all_schemas import ComplaintCreate, Complaint, StatusUpdate, AIAnalysis, PublicComplaint, User, DuplicateCheckResponse
from app.data.demo_data import get_db, get_users
from app.services.gemini_service import analyze_complaint_with_gemini
from app.services.duplicate_service import detect_duplicate_pipeline
from app.routers.auth import optional_current_user

router = APIRouter()

@router.post("/analyze", response_model=AIAnalysis)
def analyze_complaint(complaint: ComplaintCreate):
    location_str = complaint.location.address or "Unknown"
    from app.services.gemini_service import generate_ai_recommendation
    rec = generate_ai_recommendation(complaint.description, location_str, complaint.image_url, complaint.category)
    return AIAnalysis(
        primary_issue=rec.get("primary_issue"),
        category=rec.get("category", "General"),
        priority=rec.get("priority", "Medium"),
        suggested_department=rec.get("suggested_department_name", "General Services Department"),
        summary=rec.get("summary", complaint.description[:60]),
        reason=rec.get("reason", "Analyzed by AI routing engine"),
        confidence=rec.get("confidence", 0.90)
    )

@router.post("/check-duplicate", response_model=DuplicateCheckResponse)
def check_duplicate(complaint: ComplaintCreate):
    res = detect_duplicate_pipeline(
        description=complaint.description, 
        category=complaint.category, 
        lat=complaint.location.latitude, 
        lon=complaint.location.longitude,
        image_url=complaint.image_url
    )
    return res

@router.post("", response_model=Complaint)
def create_complaint(complaint: ComplaintCreate, user: Optional[User] = Depends(optional_current_user)):
    db = get_db()
    
    # Backend Race Condition Protection: check duplicate unless explicitly bypassed
    if not complaint.bypass_duplicate_check:
        dup_res = detect_duplicate_pipeline(
            description=complaint.description,
            category=complaint.category,
            lat=complaint.location.latitude,
            lon=complaint.location.longitude,
            image_url=complaint.image_url
        )
        if dup_res["result"] == "duplicate" and dup_res.get("matched_complaint"):
            raise HTTPException(
                status_code=409,
                detail={
                    "message": "Similar Complaint Already Exists",
                    "duplicate_check": dup_res
                }
            )

    location_str = complaint.location.address or "Unknown"
    
    # Single Centralized AI Analysis Execution
    from app.services.gemini_service import generate_ai_recommendation
    ai_rec = generate_ai_recommendation(complaint.description, location_str, complaint.image_url, complaint.category)
    
    now = datetime.now(timezone.utc).isoformat()
    citizen_identifier = user.id if (user and hasattr(user, 'id')) else "GUEST"
    
    new_complaint = Complaint(
        id=f"GRV-{1000 + len(db) + 1}",
        description=complaint.description,
        category=complaint.category or ai_rec.category,
        location=complaint.location,
        image_url=complaint.image_url,
        
        ai_category=ai_rec.category,
        ai_priority=ai_rec.priority,
        ai_department=ai_rec.suggested_department_name,
        ai_summary=ai_rec.primary_issue or complaint.description[:60],
        ai_reason=ai_rec.reason,
        ai_confidence=ai_rec.confidence,
        ai_recommendation=ai_rec,
        
        ml_priority=ai_rec.ml_priority,
        gemini_priority=ai_rec.gemini_priority,
        final_ai_priority=ai_rec.final_ai_priority or ai_rec.priority,
        priority=ai_rec.final_ai_priority or ai_rec.priority,
        
        status="Awaiting Admin Review",
        progress=0,
        citizen_id=citizen_identifier,
        created_at=now,
        updated_at=now,
        support_count=1,
        supporters=[citizen_identifier],
        duplicate_status="unique"
    )
    
    db.append(new_complaint)
    return new_complaint


@router.get("/me", response_model=List[Complaint])
def get_my_complaints(user: User = Depends(optional_current_user)):
    db = get_db()
    if user:
        return [c for c in db if c.citizen_id == user.id or (hasattr(c, 'supporters') and c.supporters and user.id in c.supporters)]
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
                officer_name=c.officer_name,
                created_at=c.created_at,
                updated_at=getattr(c, 'updated_at', None),
                expected_resolution=c.expected_resolution,
                support_count=c.support_count,
                image_url=c.image_url,
                before_image=c.before_image,
                after_image=c.after_image,
                officer_remark=c.officer_remark,
                duplicate_status=c.duplicate_status,
                matched_complaint_id=c.matched_complaint_id,
                rejection_reason=c.rejection_reason,
                timeline=getattr(c, 'timeline', None),
                ai_category=getattr(c, 'ai_category', None),
                ai_priority=getattr(c, 'ai_priority', None),
                ai_department=getattr(c, 'ai_department', None),
                ai_summary=getattr(c, 'ai_summary', None),
                ai_reason=getattr(c, 'ai_reason', None),
                ai_modified_fields=getattr(c, 'ai_modified_fields', []),
                ml_priority=getattr(c, 'ml_priority', None),
                gemini_priority=getattr(c, 'gemini_priority', None),
                final_ai_priority=getattr(c, 'final_ai_priority', None),
                admin_verified_priority=getattr(c, 'admin_verified_priority', None)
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
def support_complaint(id: str, user: Optional[User] = Depends(optional_current_user)):
    db = get_db()
    for c in db:
        if c.id == id:
            if not hasattr(c, 'supporters') or c.supporters is None:
                c.supporters = []
            
            # Prevent duplicate support from same authenticated citizen
            if user and user.id in c.supporters:
                return {
                    "message": f"You are already supporting complaint {c.id}.",
                    "support_count": c.support_count,
                    "already_supported": True,
                    "id": c.id
                }
                
            if user:
                c.supporters.append(user.id)
            else:
                c.supporters.append(f"GUEST_{uuid.uuid4().hex[:6]}")
                
            c.support_count += 1
            c.updated_at = datetime.now(timezone.utc).isoformat()

            # Escalation: high support count raises priority
            if c.support_count >= 5 and c.priority != "Critical":
                c.priority = "High"

            return {
                "message": f"Your report has been linked to {c.id}.",
                "support_count": c.support_count,
                "already_supported": False,
                "id": c.id
            }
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

