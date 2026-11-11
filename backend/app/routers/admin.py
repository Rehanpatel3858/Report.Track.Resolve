from typing import List
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from app.data.demo_data import get_db, get_departments, get_users
from app.routers.auth import get_current_admin
from app.schemas.all_schemas import (
    Complaint, AssignComplaint, ApproveAssignmentRequest, 
    RejectComplaintRequest, DuplicateOverrideRequest, AIRecommendation
)
from app.services.gemini_service import generate_ai_recommendation

router = APIRouter()

@router.get("/analytics", dependencies=[Depends(get_current_admin)])
def get_analytics():
    db = get_db()
    total = len(db)
    resolved = sum(1 for c in db if c.status == "Resolved")
    pending = total - resolved
    critical = sum(1 for c in db if c.priority == "Critical" or c.ai_priority == "Critical")
    new_complaints = sum(1 for c in db if c.status in ["Awaiting Admin Review", "Under Admin Review"])
    in_progress = sum(1 for c in db if c.status == "In Progress")
    rejected = sum(1 for c in db if c.status == "Rejected")
    
    # Calculate AI Accuracy metrics from actual reviewed complaints
    reviewed = [c for c in db if c.status in ["Assigned", "Accepted by Officer", "In Progress", "Work Completed", "Resolved", "Rejected"]]
    total_reviewed = len(reviewed)
    
    if total_reviewed > 0:
        accepted_as_is = sum(1 for c in reviewed if c.status != "Rejected" and not getattr(c, "ai_modified_fields", []))
        modified = sum(1 for c in reviewed if c.status != "Rejected" and getattr(c, "ai_modified_fields", []))
        rejected_count = sum(1 for c in reviewed if c.status == "Rejected")

        accuracy_pct = round((accepted_as_is / total_reviewed * 100), 1)
        modified_pct = round((modified / total_reviewed * 100), 1)
        rejected_pct = round((rejected_count / total_reviewed * 100), 1)

        # Field-level accuracy
        cat_match = sum(1 for c in reviewed if c.ai_category and c.category and (c.ai_category.lower() in c.category.lower() or c.category.lower() in c.ai_category.lower()))
        dept_match = sum(1 for c in reviewed if c.ai_department and c.department_name and (c.ai_department.lower() in c.department_name.lower() or c.department_name.lower() in c.ai_department.lower()))
        prio_match = sum(1 for c in reviewed if c.ai_priority and c.priority and c.ai_priority.lower() == c.priority.lower())

        cat_acc_pct = round((cat_match / total_reviewed * 100), 1)
        dept_acc_pct = round((dept_match / total_reviewed * 100), 1)
        prio_acc_pct = round((prio_match / total_reviewed * 100), 1)
        has_data = True
    else:
        accepted_as_is = 0
        modified = 0
        rejected_count = 0
        accuracy_pct = 0.0
        modified_pct = 0.0
        rejected_pct = 0.0
        cat_acc_pct = 0.0
        dept_acc_pct = 0.0
        prio_acc_pct = 0.0
        has_data = False

    return {
        "total_complaints": total,
        "resolved_complaints": resolved,
        "pending_complaints": pending,
        "critical_complaints": critical,
        "new_complaints": new_complaints,
        "in_progress": in_progress,
        "rejected_complaints": rejected,
        "ai_accuracy": {
            "has_data": has_data,
            "accepted_pct": accuracy_pct,
            "modified_pct": modified_pct,
            "rejected_pct": rejected_pct,
            "category_accuracy_pct": cat_acc_pct,
            "department_accuracy_pct": dept_acc_pct,
            "priority_accuracy_pct": prio_acc_pct,
            "total_reviewed": total_reviewed,
            "accepted_as_is_count": accepted_as_is,
            "modified_count": modified,
            "rejected_count": rejected_count
        },
        "insights": [
            f"AI recommendation acceptance rate is {accuracy_pct}% across reviewed grievances." if has_data else "Awaiting initial complaint reviews to generate baseline metrics.",
            "Encroachment & Enforcement and Road & Transport handle primary operational volume.",
            "Duplicate prevention pipeline active across all submissions."
        ]
    }

@router.get("/complaints", response_model=List[Complaint], dependencies=[Depends(get_current_admin)])
def get_admin_complaints():
    return get_db()

@router.post("/complaints/{id}/ai-recommendation", response_model=AIRecommendation, dependencies=[Depends(get_current_admin)])
def get_ai_recommendation_endpoint(id: str):
    db = get_db()
    for c in db:
        if c.id == id:
            if c.ai_recommendation:
                return c.ai_recommendation
            loc_str = c.location.address or "Unknown"
            rec = generate_ai_recommendation(c.description, loc_str, c.image_url, c.category)
            c.ai_recommendation = rec
            return rec
    raise HTTPException(status_code=404, detail="Complaint not found")

@router.post("/complaints/{id}/approve", response_model=Complaint, dependencies=[Depends(get_current_admin)])
def approve_and_assign_complaint(id: str, payload: ApproveAssignmentRequest):
    db = get_db()
    departments = get_departments()
    users = get_users()
    
    # 1. Validate department
    dept = next((d for d in departments if d["id"] == payload.department_id), None)
    if not dept:
        raise HTTPException(status_code=400, detail="Invalid department ID")
        
    # 2. Validate officer and ensure officer belongs to the selected department!
    officer = next((u for u in users if u.id == payload.officer_id and u.role == "OFFICER"), None)
    if not officer:
        raise HTTPException(status_code=400, detail="Officer not found")
        
    if officer.department_id != payload.department_id:
        raise HTTPException(status_code=400, detail=f"Officer {officer.name} does not belong to department {dept['name']}")
        
    # 3. Find and update complaint
    for c in db:
        if c.id == id:
            if c.status == "Assigned":
                raise HTTPException(status_code=400, detail="Complaint is already assigned")
                
            ai_rec = c.ai_recommendation
            if ai_rec is not None:
                ai_rec_dict = ai_rec.model_dump()
            else:
                ai_rec_dict = {}
            
            # Track Admin modified fields vs AI recommendation
            ai_prio = c.final_ai_priority or ai_rec_dict.get("final_ai_priority") or ai_rec_dict.get("priority") or c.ai_priority or c.ml_priority
            modified_fields = []
            if ai_prio and ai_prio.lower() != payload.priority.lower():
                modified_fields.append("priority")
            if ai_rec_dict.get("suggested_department_id") != payload.department_id:
                modified_fields.append("department")
            if ai_rec_dict.get("suggested_officer_id") != payload.officer_id:
                modified_fields.append("officer")
            if ai_rec_dict.get("admin_remark") != payload.admin_remark:
                modified_fields.append("admin_remark")
                
            now = datetime.now(timezone.utc).isoformat()
            
            c.admin_verified_priority = payload.priority
            c.priority = payload.priority
            c.department_id = payload.department_id
            c.department_name = dept["name"]
            c.officer_id = officer.id
            c.officer_name = officer.name
            c.admin_remark = payload.admin_remark
            c.status = "Assigned"
            c.admin_approved_at = now
            c.updated_at = now
            c.ai_modified_fields = modified_fields
            
            # Ensure AI recommendation properties are saved for tracking
            if not c.ai_priority and ai_rec_dict.get("priority"):
                c.ai_priority = ai_rec_dict.get("priority")
            if not c.final_ai_priority and (c.ai_priority or ai_rec_dict.get("final_ai_priority")):
                c.final_ai_priority = c.ai_priority or ai_rec_dict.get("final_ai_priority")
            if not c.ai_department and ai_rec_dict.get("suggested_department_name"):
                c.ai_department = ai_rec_dict.get("suggested_department_name")
                
            return c
            
    raise HTTPException(status_code=404, detail="Complaint not found")

@router.post("/complaints/{id}/reject", response_model=Complaint, dependencies=[Depends(get_current_admin)])
def reject_complaint(id: str, payload: RejectComplaintRequest):
    if not payload.rejection_reason.strip():
        raise HTTPException(status_code=400, detail="Rejection reason is required")
        
    db = get_db()
    for c in db:
        if c.id == id:
            now = datetime.now(timezone.utc).isoformat()
            c.status = "Rejected"
            c.rejection_reason = payload.rejection_reason
            c.updated_at = now
            return c
            
    raise HTTPException(status_code=404, detail="Complaint not found")

@router.put("/complaints/{id}/assign", response_model=Complaint, dependencies=[Depends(get_current_admin)])
def assign_complaint(id: str, assign_data: AssignComplaint):
    # Backward compatibility endpoint calling approve logic
    return approve_and_assign_complaint(id, ApproveAssignmentRequest(
        priority=assign_data.priority,
        department_id=assign_data.department_id,
        officer_id=assign_data.officer_id,
        admin_remark=assign_data.admin_remark or "Please inspect and resolve."
    ))

@router.put("/complaints/{id}/review", response_model=Complaint, dependencies=[Depends(get_current_admin)])
def review_complaint(id: str):
    db = get_db()
    for c in db:
        if c.id == id:
            if c.status == "Awaiting Admin Review":
                c.status = "Under Admin Review"
                c.updated_at = datetime.now(timezone.utc).isoformat()
            return c
    raise HTTPException(status_code=404, detail="Complaint not found")

@router.get("/departments", dependencies=[Depends(get_current_admin)])
def get_all_departments():
    return get_departments()

@router.get("/departments/{id}/officers", dependencies=[Depends(get_current_admin)])
def get_department_officers(id: str):
    users = get_users()
    db = get_db()
    
    officers = [u for u in users if u.role == "OFFICER" and u.department_id == id]
    res = []
    for o in officers:
        active_workload = sum(1 for c in db if c.officer_id == o.id and c.status in [
            "Assigned", "Accepted by Officer", "In Progress", "Work Completed", "Awaiting Citizen Verification"
        ])
        res.append({
            "id": o.id,
            "name": o.name,
            "department_id": o.department_id,
            "active_workload": active_workload
        })
    return res

@router.put("/complaints/{id}/duplicate-override", response_model=Complaint, dependencies=[Depends(get_current_admin)])
def duplicate_override(id: str, payload: DuplicateOverrideRequest):
    db = get_db()
    for c in db:
        if c.id == id:
            if payload.confirm_duplicate:
                c.duplicate_status = "duplicate"
            else:
                c.duplicate_status = "unique"
                c.duplicate_of = None
                c.matched_complaint_id = None
                c.duplicate_score = None
            c.updated_at = datetime.now(timezone.utc).isoformat()
            return c
    raise HTTPException(status_code=404, detail="Complaint not found")


