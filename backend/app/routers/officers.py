from fastapi import APIRouter, Depends, HTTPException
from typing import List
from app.schemas.all_schemas import StatusUpdate, Complaint, User
from app.data.demo_data import get_db
from app.routers.auth import get_current_officer
from datetime import datetime

router = APIRouter()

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
            
            c.updated_at = datetime.utcnow().isoformat()
            return c
            
    raise HTTPException(status_code=404, detail="Complaint not found")
