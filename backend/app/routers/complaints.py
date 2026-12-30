from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime, timezone
import uuid

from app.schemas.all_schemas import (
    ComplaintCreate, Complaint, AIAnalysis, PublicComplaint, User, DuplicateCheckResponse
)
from app.data.demo_data import ensure_mongo_initialized
from app.db.mongodb import (
    get_all_complaints,
    get_complaints_by_citizen,
    get_complaint_by_id,
    insert_complaint,
    update_complaint,
    get_next_complaint_id,
)
from app.services.duplicate_service import detect_duplicate_pipeline
from app.routers.auth import (
    optional_current_user,
    get_current_user,
    get_current_admin,
    get_current_citizen,
)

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
        confidence=rec.get("confidence", 0.90),
    )


@router.post("/check-duplicate", response_model=DuplicateCheckResponse)
def check_duplicate(complaint: ComplaintCreate):
    ensure_mongo_initialized()
    res = detect_duplicate_pipeline(
        description=complaint.description,
        category=complaint.category,
        lat=complaint.location.latitude,
        lon=complaint.location.longitude,
        image_url=complaint.image_url,
    )
    return res


@router.post("", response_model=Complaint)
def create_complaint(complaint: ComplaintCreate, user: Optional[User] = Depends(optional_current_user)):
    ensure_mongo_initialized()

    # Backend Race Condition Protection: check duplicate unless explicitly bypassed
    if not complaint.bypass_duplicate_check:
        dup_res = detect_duplicate_pipeline(
            description=complaint.description,
            category=complaint.category,
            lat=complaint.location.latitude,
            lon=complaint.location.longitude,
            image_url=complaint.image_url,
        )
        if dup_res["result"] == "duplicate" and dup_res.get("matched_complaint"):
            raise HTTPException(
                status_code=409,
                detail={
                    "message": "Similar Complaint Already Exists",
                    "duplicate_check": dup_res,
                },
            )

    location_str = complaint.location.address or "Unknown"

    from app.services.gemini_service import generate_ai_recommendation
    ai_rec = generate_ai_recommendation(complaint.description, location_str, complaint.image_url, complaint.category)

    now = datetime.now(timezone.utc).isoformat()
    citizen_identifier = (
        str(user.mysql_id if user.mysql_id is not None else user.id)
        if user
        else "GUEST"
    )
    citizen_name = user.name if user else "Guest Citizen"
    issue_id = get_next_complaint_id()
    title = (complaint.title or ai_rec.primary_issue or complaint.description[:80]).strip()

    new_complaint = Complaint(
        id=issue_id,
        title=title,
        description=complaint.description,
        category=complaint.category or ai_rec.category,
        location=complaint.location,
        image_url=complaint.image_url,
        citizen_name=citizen_name,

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
        duplicate_status="unique",
    )

    return insert_complaint(new_complaint, citizen_name=citizen_name)


@router.get("/me", response_model=List[Complaint])
def get_my_complaints(user: User = Depends(get_current_citizen)):
    ensure_mongo_initialized()
    results = get_complaints_by_citizen(user.id)
    if user.mysql_id is not None and str(user.mysql_id) != str(user.id):
        seen = {c.id for c in results}
        for c in get_complaints_by_citizen(str(user.mysql_id)):
            if c.id not in seen:
                results.append(c)
    return results


@router.get("", response_model=List[Complaint], dependencies=[Depends(get_current_admin)])
def get_complaints():
    ensure_mongo_initialized()
    return get_all_complaints()


@router.get("/public/{id}", response_model=PublicComplaint)
def get_public_complaint(id: str):
    ensure_mongo_initialized()
    c = get_complaint_by_id(id)
    if not c:
        raise HTTPException(status_code=404, detail="Complaint not found")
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
        updated_at=getattr(c, "updated_at", None),
        expected_resolution=c.expected_resolution,
        support_count=c.support_count,
        image_url=c.image_url,
        before_image=c.before_image,
        after_image=c.after_image,
        officer_remark=c.officer_remark,
        duplicate_status=c.duplicate_status,
        matched_complaint_id=c.matched_complaint_id,
        rejection_reason=c.rejection_reason,
        timeline=getattr(c, "timeline", None),
        ai_category=getattr(c, "ai_category", None),
        ai_priority=getattr(c, "ai_priority", None),
        ai_department=getattr(c, "ai_department", None),
        ai_summary=getattr(c, "ai_summary", None),
        ai_reason=getattr(c, "ai_reason", None),
        ai_modified_fields=getattr(c, "ai_modified_fields", []),
        ml_priority=getattr(c, "ml_priority", None),
        gemini_priority=getattr(c, "gemini_priority", None),
        final_ai_priority=getattr(c, "final_ai_priority", None),
        admin_verified_priority=getattr(c, "admin_verified_priority", None),
    )


@router.get("/{id}", response_model=Complaint)
def get_complaint(id: str, user: User = Depends(get_current_user)):
    ensure_mongo_initialized()
    c = get_complaint_by_id(id)
    if not c:
        raise HTTPException(status_code=404, detail="Complaint not found")

    role = user.role.upper()
    if role == "ADMIN":
        return c
    if role == "OFFICER" and (c.officer_id == user.id or c.department_id == user.department_id):
        return c
    citizen_keys = {str(user.id)}
    if user.mysql_id is not None:
        citizen_keys.add(str(user.mysql_id))
    if role == "CITIZEN" and (
        str(c.citizen_id) in citizen_keys
        or (c.supporters and any(str(s) in citizen_keys for s in c.supporters))
    ):
        return c
    raise HTTPException(status_code=403, detail="Not authorized to access this complaint")


@router.post("/{id}/support")
def support_complaint(id: str, user: Optional[User] = Depends(optional_current_user)):
    ensure_mongo_initialized()
    c = get_complaint_by_id(id)
    if not c:
        raise HTTPException(status_code=404, detail="Complaint not found")

    supporters = list(c.supporters or [])
    citizen_key = str(user.mysql_id if (user and user.mysql_id is not None) else user.id) if user else None

    if user and (citizen_key in supporters or str(user.id) in supporters):
        return {
            "message": f"You are already supporting complaint {c.id}.",
            "support_count": c.support_count,
            "already_supported": True,
            "id": c.id,
        }

    if citizen_key:
        supporters.append(citizen_key)
    else:
        supporters.append(f"GUEST_{uuid.uuid4().hex[:6]}")

    new_support_count = c.support_count + 1
    now = datetime.now(timezone.utc).isoformat()
    updates = {
        "supporters": supporters,
        "support_count": new_support_count,
        "updated_at": now,
    }
    if new_support_count >= 5 and c.priority != "Critical":
        updates["priority"] = "High"

    update_complaint(
        c.id,
        updates,
        log_entry={
            "action": "COMMUNITY_SUPPORT",
            "actor_id": citizen_key or "GUEST",
            "actor_role": user.role.lower() if user else "guest",
            "notes": f"Community support incremented to {new_support_count}.",
        },
    )

    return {
        "message": f"Your report has been linked to {c.id}.",
        "support_count": new_support_count,
        "already_supported": False,
        "id": c.id,
    }


class VerifyRequest(BaseModel):
    resolved: bool


@router.post("/public/{id}/verify")
def verify_complaint(id: str, payload: VerifyRequest):
    ensure_mongo_initialized()
    c = get_complaint_by_id(id)
    if not c:
        raise HTTPException(status_code=404, detail="Complaint not found")

    now = datetime.now(timezone.utc).isoformat()
    if payload.resolved:
        updates = {"status": "Resolved", "progress": 100, "updated_at": now}
    else:
        updates = {"status": "Reopened", "updated_at": now}

    updated = update_complaint(
        c.id,
        updates,
        log_entry={
            "action": "CITIZEN_VERIFICATION",
            "actor_id": c.citizen_id,
            "actor_role": "citizen",
            "notes": "Citizen confirmed resolution." if payload.resolved else "Citizen reopened complaint.",
        },
    )
    if not updated:
        raise HTTPException(status_code=404, detail="Complaint not found")
    return {"message": "Verification recorded", "status": updated.status}
