from fastapi import APIRouter, Depends, HTTPException, Query
from typing import List, Dict, Any, Optional
from datetime import datetime, timezone
from app.schemas.all_schemas import StatusUpdate, Complaint, User
from app.data.demo_data import get_db, get_users, get_departments
from app.routers.auth import get_current_officer

router = APIRouter()

@router.get("", response_model=List[Dict[str, Any]])
def list_officers(
    department_id: Optional[str] = Query(None),
    department: Optional[str] = Query(None)
):
    """
    Returns list of all officers with department name and workload metrics.
    Supports filtering by department_id or department name.
    """
    users = get_users()
    db = get_db()
    departments = {d["id"]: d["name"] for d in get_departments()}
    
    officers = [u for u in users if u.role == "OFFICER"]
    
    if department_id:
        officers = [o for o in officers if o.department_id == department_id]
    elif department:
        officers = [o for o in officers if departments.get(o.department_id or "", "").lower() == department.lower()]

    result = []
    for o in officers:
        dept_name = departments.get(o.department_id or "", "General Services Department")
        # Count active complaints assigned to this officer
        active_count = sum(
            1 for c in db 
            if c.officer_id == o.id and c.status in ["Assigned", "Accepted by Officer", "In Progress", "Work Completed", "Awaiting Citizen Verification"]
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
            "active": True
        })
        
    return result

@router.get("/me/complaints", response_model=List[Complaint], dependencies=[Depends(get_current_officer)])
def get_my_complaints(user: User = Depends(get_current_officer)):
    db = get_db()
    return [c for c in db if c.officer_id == user.id]

@router.put("/complaints/{id}/status", response_model=Complaint, dependencies=[Depends(get_current_officer)])
def update_status(id: str, update: StatusUpdate, user: User = Depends(get_current_officer)):
    db = get_db()
    for c in db:
        if c.id == id:
            if c.officer_id != user.id:
                raise HTTPException(status_code=403, detail="Not assigned to this complaint")
                
            c.status = update.status
            c.progress = update.progress
            if update.remarks:
                c.officer_remark = update.remarks
            if update.before_image:
                c.before_image = update.before_image
            if update.after_image:
                c.after_image = update.after_image
            
            c.updated_at = datetime.now(timezone.utc).isoformat()
            return c
            
    raise HTTPException(status_code=404, detail="Complaint not found")
