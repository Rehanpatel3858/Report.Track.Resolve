from typing import List, Dict, Any
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from app.data.demo_data import get_departments, ensure_mongo_initialized
from app.db.mysql import list_officers as mysql_list_officers, get_user_by_id_or_code
from app.db.mongodb import (
    get_all_complaints,
    get_complaint_by_id,
    update_complaint,
    get_complaint_logs,
)
from app.routers.auth import get_current_admin
from app.schemas.all_schemas import (
    Complaint, AssignComplaint, ApproveAssignmentRequest,
    RejectComplaintRequest, DuplicateOverrideRequest, AIRecommendation, User
)
from app.services.gemini_service import generate_ai_recommendation

router = APIRouter()


@router.get("/analytics", dependencies=[Depends(get_current_admin)])
def get_analytics():
    ensure_mongo_initialized()
    db = get_all_complaints()
    total = len(db)
    resolved = sum(1 for c in db if c.status == "Resolved")
    pending = total - resolved
    critical = sum(1 for c in db if c.priority == "Critical" or c.ai_priority == "Critical")
    new_complaints = sum(1 for c in db if c.status in ["Awaiting Admin Review", "Under Admin Review"])
    in_progress = sum(1 for c in db if c.status == "In Progress")
    rejected = sum(1 for c in db if c.status == "Rejected")

    reviewed = [c for c in db if c.status in ["Assigned", "Accepted by Officer", "In Progress", "Work Completed", "Resolved", "Rejected"]]
    total_reviewed = len(reviewed)

    if total_reviewed > 0:
        accepted_as_is = sum(1 for c in reviewed if c.status != "Rejected" and not getattr(c, "ai_modified_fields", []))
        modified = sum(1 for c in reviewed if c.status != "Rejected" and getattr(c, "ai_modified_fields", []))
        rejected_count = sum(1 for c in reviewed if c.status == "Rejected")

        accuracy_pct = round((accepted_as_is / total_reviewed * 100), 1)
        modified_pct = round((modified / total_reviewed * 100), 1)
        rejected_pct = round((rejected_count / total_reviewed * 100), 1)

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
            "rejected_count": rejected_count,
        },
        "insights": [
            f"AI recommendation acceptance rate is {accuracy_pct}% across reviewed grievances." if has_data else "Awaiting initial complaint reviews to generate baseline metrics.",
            "Encroachment & Enforcement and Road & Transport handle primary operational volume.",
            "Duplicate prevention pipeline active across all submissions.",
        ],
    }


@router.get("/complaints", response_model=List[Complaint], dependencies=[Depends(get_current_admin)])
def get_admin_complaints():
    ensure_mongo_initialized()
    return get_all_complaints()


@router.get("/complaints/{id}/logs", dependencies=[Depends(get_current_admin)])
def get_admin_complaint_logs(id: str) -> List[Dict[str, Any]]:
    ensure_mongo_initialized()
    return get_complaint_logs(id)


@router.post("/complaints/{id}/ai-recommendation", response_model=AIRecommendation, dependencies=[Depends(get_current_admin)])
def get_ai_recommendation_endpoint(id: str):
    ensure_mongo_initialized()
    c = get_complaint_by_id(id)
    if not c:
        raise HTTPException(status_code=404, detail="Complaint not found")
    if c.ai_recommendation:
        return c.ai_recommendation
    loc_str = c.location.address or "Unknown"
    rec = generate_ai_recommendation(c.description, loc_str, c.image_url, c.category)
    update_complaint(id, {"ai_recommendation": rec.model_dump()})
    return rec


@router.post("/complaints/{id}/approve", response_model=Complaint)
def approve_and_assign_complaint(
    id: str,
    payload: ApproveAssignmentRequest,
    admin: User = Depends(get_current_admin),
):
    ensure_mongo_initialized()
    departments = get_departments()

    dept = next((d for d in departments if d["id"] == payload.department_id), None)
    if not dept:
        raise HTTPException(status_code=400, detail="Invalid department ID")

    officer = get_user_by_id_or_code(payload.officer_id)
    if not officer or officer.role.upper() != "OFFICER":
        raise HTTPException(status_code=400, detail="Officer not found")

    if officer.department_id != payload.department_id:
        raise HTTPException(status_code=400, detail=f"Officer {officer.name} does not belong to department {dept['name']}")

    c = get_complaint_by_id(id)
    if not c:
        raise HTTPException(status_code=404, detail="Complaint not found")
    if c.status == "Assigned":
        raise HTTPException(status_code=400, detail="Complaint is already assigned")

    ai_rec = c.ai_recommendation
    ai_rec_dict = ai_rec.model_dump() if ai_rec is not None else {}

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
    updates: Dict[str, Any] = {
        "admin_verified_priority": payload.priority,
        "priority": payload.priority,
        "department_id": payload.department_id,
        "department_name": dept["name"],
        "officer_id": officer.id,
        "officer_name": officer.name,
        "admin_remark": payload.admin_remark,
        "status": "Assigned",
        "admin_approved_at": now,
        "updated_at": now,
        "ai_modified_fields": modified_fields,
    }

    if not c.ai_priority and ai_rec_dict.get("priority"):
        updates["ai_priority"] = ai_rec_dict.get("priority")
    if not c.final_ai_priority and (c.ai_priority or ai_rec_dict.get("final_ai_priority")):
        updates["final_ai_priority"] = c.ai_priority or ai_rec_dict.get("final_ai_priority")
    if not c.ai_department and ai_rec_dict.get("suggested_department_name"):
        updates["ai_department"] = ai_rec_dict.get("suggested_department_name")

    updated = update_complaint(
        id,
        updates,
        log_entry={
            "action": "APPROVED_ASSIGNED",
            "actor_id": admin.id,
            "actor_role": "admin",
            "notes": payload.admin_remark,
            "meta": {
                "priority": payload.priority,
                "department_id": payload.department_id,
                "officer_id": officer.id,
            },
        },
    )
    return updated


@router.post("/complaints/{id}/reject", response_model=Complaint)
def reject_complaint(
    id: str,
    payload: RejectComplaintRequest,
    admin: User = Depends(get_current_admin),
):
    ensure_mongo_initialized()
    if not payload.rejection_reason.strip():
        raise HTTPException(status_code=400, detail="Rejection reason is required")

    c = get_complaint_by_id(id)
    if not c:
        raise HTTPException(status_code=404, detail="Complaint not found")

    now = datetime.now(timezone.utc).isoformat()
    updated = update_complaint(
        id,
        {
            "status": "Rejected",
            "rejection_reason": payload.rejection_reason,
            "updated_at": now,
        },
        log_entry={
            "action": "REJECTED",
            "actor_id": admin.id,
            "actor_role": "admin",
            "notes": payload.rejection_reason,
        },
    )
    return updated


@router.put("/complaints/{id}/assign", response_model=Complaint)
def assign_complaint(
    id: str,
    assign_data: AssignComplaint,
    admin: User = Depends(get_current_admin),
):
    return approve_and_assign_complaint(
        id,
        ApproveAssignmentRequest(
            priority=assign_data.priority,
            department_id=assign_data.department_id,
            officer_id=assign_data.officer_id,
            admin_remark=assign_data.admin_remark or "Please inspect and resolve.",
        ),
        admin=admin,
    )


@router.put("/complaints/{id}/review", response_model=Complaint)
def review_complaint(id: str, admin: User = Depends(get_current_admin)):
    ensure_mongo_initialized()
    c = get_complaint_by_id(id)
    if not c:
        raise HTTPException(status_code=404, detail="Complaint not found")
    if c.status == "Awaiting Admin Review":
        return update_complaint(
            id,
            {
                "status": "Under Admin Review",
                "updated_at": datetime.now(timezone.utc).isoformat(),
            },
            log_entry={
                "action": "UNDER_REVIEW",
                "actor_id": admin.id,
                "actor_role": "admin",
                "notes": "Complaint opened for administrator review.",
            },
        )
    return c


@router.get("/departments", dependencies=[Depends(get_current_admin)])
def get_all_departments():
    return get_departments()


@router.get("/departments/{id}/officers", dependencies=[Depends(get_current_admin)])
def get_department_officers(id: str):
    ensure_mongo_initialized()
    officers = mysql_list_officers(department_id=id)
    db = get_all_complaints()

    res = []
    for o in officers:
        active_workload = sum(
            1 for c in db
            if c.officer_id == o.id and c.status in [
                "Assigned", "Accepted by Officer", "In Progress", "Work Completed", "Awaiting Citizen Verification"
            ]
        )
        res.append({
            "id": o.id,
            "name": o.name,
            "department_id": o.department_id,
            "active_workload": active_workload,
        })
    return res


@router.put("/complaints/{id}/duplicate-override", response_model=Complaint)
def duplicate_override(
    id: str,
    payload: DuplicateOverrideRequest,
    admin: User = Depends(get_current_admin),
):
    ensure_mongo_initialized()
    c = get_complaint_by_id(id)
    if not c:
        raise HTTPException(status_code=404, detail="Complaint not found")

    if payload.confirm_duplicate:
        updates = {
            "duplicate_status": "duplicate",
            "updated_at": datetime.now(timezone.utc).isoformat(),
        }
    else:
        updates = {
            "duplicate_status": "unique",
            "duplicate_of": None,
            "matched_complaint_id": None,
            "duplicate_score": None,
            "updated_at": datetime.now(timezone.utc).isoformat(),
        }

    return update_complaint(
        id,
        updates,
        log_entry={
            "action": "DUPLICATE_OVERRIDE",
            "actor_id": admin.id,
            "actor_role": "admin",
            "notes": f"Duplicate override: confirm_duplicate={payload.confirm_duplicate}",
        },
    )
