from fastapi import APIRouter, Depends, HTTPException, Query
from typing import List, Dict, Any, Optional
from datetime import datetime, timezone
from app.schemas.all_schemas import StatusUpdate, Complaint, User
from app.data.demo_data import get_departments, ensure_mongo_initialized
from app.db.mysql import list_officers as mysql_list_officers
from app.db.mongodb import (
    get_all_complaints,
    get_complaints_by_officer,
    get_complaint_by_id,
    update_complaint,
)
from app.routers.auth import get_current_officer, get_current_admin

router = APIRouter()


@router.get("", response_model=List[Dict[str, Any]], dependencies=[Depends(get_current_admin)])
def list_officers(
    department_id: Optional[str] = Query(None),
    department: Optional[str] = Query(None),
):
    """
    Returns list of all officers from MySQL with department name and MongoDB workload metrics.
    Supports filtering by department_id or department name.
    """
    ensure_mongo_initialized()
    departments = {d["id"]: d["name"] for d in get_departments()}
    officers = mysql_list_officers(department_id=department_id)
    db = get_all_complaints()

    if not department_id and department:
        officers = [
            o for o in officers
            if departments.get(o.department_id or "", "").lower() == department.lower()
        ]

    result = []
    for o in officers:
        dept_name = departments.get(o.department_id or "", "General Services Department")
        active_count = sum(
            1 for c in db
            if c.officer_id == o.id and c.status in [
                "Assigned", "Accepted by Officer", "In Progress", "Work Completed", "Awaiting Citizen Verification"
            ]
        )
        completed_count = sum(1 for c in db if c.officer_id == o.id and c.status == "Resolved")

        result.append({
            "id": o.id,
            "name": o.name,
            "email": o.email,
            "department_id": o.department_id,
            "department": dept_name,
            "active_workload": active_count,
            "active_complaints": active_count,
            "completed_complaints": completed_count,
            "active": True,
        })

    return result


@router.get("/me/complaints", response_model=List[Complaint], dependencies=[Depends(get_current_officer)])
def get_my_complaints(user: User = Depends(get_current_officer)):
    ensure_mongo_initialized()
    return get_complaints_by_officer(user.id, user.department_id)


@router.put("/complaints/{id}/status", response_model=Complaint, dependencies=[Depends(get_current_officer)])
def update_status(id: str, update: StatusUpdate, user: User = Depends(get_current_officer)):
    ensure_mongo_initialized()
    c = get_complaint_by_id(id)
    if not c:
        raise HTTPException(status_code=404, detail="Complaint not found")

    is_owner = (c.officer_id == user.id)
    is_unassigned_dept = (c.department_id == user.department_id and not c.officer_id)
    if not is_owner and not is_unassigned_dept:
        raise HTTPException(status_code=403, detail="Not authorized for this complaint")

    updates: Dict[str, Any] = {
        "status": update.status,
        "progress": update.progress,
        "updated_at": datetime.now(timezone.utc).isoformat(),
    }
    if is_unassigned_dept:
        updates["officer_id"] = user.id
        updates["officer_name"] = user.name
    if update.remarks:
        updates["officer_remark"] = update.remarks
    if update.before_image:
        updates["before_image"] = update.before_image
    if update.after_image:
        updates["after_image"] = update.after_image

    return update_complaint(
        id,
        updates,
        log_entry={
            "action": "OFFICER_STATUS_UPDATE",
            "actor_id": user.id,
            "actor_role": "officer",
            "notes": update.remarks or f"Status updated to {update.status} ({update.progress}%)",
            "meta": {"progress": update.progress, "status": update.status},
        },
    )
