from fastapi import APIRouter, Depends, HTTPException
from typing import List
from app.data.demo_data import get_db, get_departments, get_users
from app.routers.auth import get_current_admin
from app.schemas.all_schemas import Complaint, AssignComplaint
from datetime import datetime

router = APIRouter()

@router.get("/analytics", dependencies=[Depends(get_current_admin)])
def get_analytics():
    db = get_db()
    total = len(db)
    resolved = sum(1 for c in db if c.status == "Resolved")
    pending = total - resolved
    critical = sum(1 for c in db if c.priority == "Critical" or c.ai_priority == "Critical")
    new_complaints = sum(1 for c in db if c.status == "Awaiting Admin Review")
    in_progress = sum(1 for c in db if c.status == "In Progress")
    
    return {
        "total_complaints": total,
        "resolved_complaints": resolved,
        "pending_complaints": pending,
        "critical_complaints": critical,
        "new_complaints": new_complaints,
        "in_progress": in_progress,
        "insights": [
            "Road-related complaints increased significantly this month.",
            "18 duplicate complaints were prevented."
        ]
    }

@router.get("/complaints", response_model=List[Complaint], dependencies=[Depends(get_current_admin)])
def get_admin_complaints():
    return get_db()

@router.put("/complaints/{id}/assign", response_model=Complaint, dependencies=[Depends(get_current_admin)])
def assign_complaint(id: str, assign_data: AssignComplaint):
    db = get_db()
    departments = get_departments()
    users = get_users()
    
    dept_name = next((d["name"] for d in departments if d["id"] == assign_data.department_id), "Unknown")
    officer_name = next((u.name for u in users if u.id == assign_data.officer_id and u.role == "OFFICER"), "Unknown")
    
    for c in db:
        if c.id == id:
            c.priority = assign_data.priority
            c.department_id = assign_data.department_id
            c.department_name = dept_name
            c.officer_id = assign_data.officer_id
            c.officer_name = officer_name
            c.admin_remark = assign_data.admin_remark
            c.status = "Assigned"
            c.updated_at = datetime.utcnow().isoformat()
            return c
            
    raise HTTPException(status_code=404, detail="Complaint not found")

@router.put("/complaints/{id}/review", response_model=Complaint, dependencies=[Depends(get_current_admin)])
def review_complaint(id: str):
    db = get_db()
    for c in db:
        if c.id == id:
            c.status = "Under Admin Review"
            c.updated_at = datetime.utcnow().isoformat()
            return c
    raise HTTPException(status_code=404, detail="Complaint not found")

@router.get("/departments", dependencies=[Depends(get_current_admin)])
def get_all_departments():
    return get_departments()

@router.get("/departments/{id}/officers", dependencies=[Depends(get_current_admin)])
def get_department_officers(id: str):
    users = get_users()
    return [{"id": u.id, "name": u.name} for u in users if u.role == "OFFICER" and u.department_id == id]
