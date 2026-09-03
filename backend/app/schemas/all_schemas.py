from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel
from enum import Enum

class ComplaintStatus(str, Enum):
    AWAITING_REVIEW = "Awaiting Admin Review"
    UNDER_REVIEW = "Under Admin Review"
    ASSIGNED = "Assigned"
    ACCEPTED = "Accepted by Officer"
    IN_PROGRESS = "In Progress"
    WORK_COMPLETED = "Work Completed"
    AWAITING_VERIFICATION = "Awaiting Citizen Verification"
    RESOLVED = "Resolved"
    REOPENED = "Reopened"

class UserLogin(BaseModel):
    email: str
    password: str

class AdminLogin(BaseModel):
    username: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

class User(BaseModel):
    id: str
    name: str
    email: str
    role: str
    department_id: Optional[str] = None

class Location(BaseModel):
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    address: Optional[str] = None

class ComplaintCreate(BaseModel):
    description: str
    category: Optional[str] = None
    location: Location
    image_url: Optional[str] = None
    ai_analysis: Optional['AIAnalysis'] = None

class AIAnalysis(BaseModel):
    category: str
    priority: str
    suggested_department: str
    summary: str
    reason: str
    confidence: float

class Complaint(BaseModel):
    id: str
    description: str
    category: Optional[str] = None
    location: Location
    image_url: Optional[str] = None
    
    # AI recommendations
    ai_category: Optional[str] = None
    ai_priority: Optional[str] = None
    ai_department: Optional[str] = None
    ai_summary: Optional[str] = None
    ai_reason: Optional[str] = None
    ai_confidence: Optional[float] = None
    
    # Assigned properties
    priority: Optional[str] = None
    department_id: Optional[str] = None
    department_name: Optional[str] = None
    officer_id: Optional[str] = None
    officer_name: Optional[str] = None
    
    # Meta tracking
    status: str
    progress: int
    citizen_id: str
    created_at: str
    updated_at: str
    expected_resolution: Optional[str] = None
    
    # Remarks and evidence
    admin_remark: Optional[str] = None
    officer_remark: Optional[str] = None
    before_image: Optional[str] = None
    after_image: Optional[str] = None
    
    # Misc
    support_count: int = 0
    feedback: Optional[str] = None
    duplicate_score: Optional[int] = None
    duplicate_of: Optional[str] = None

class StatusUpdate(BaseModel):
    status: str
    progress: int
    remarks: Optional[str] = None
    before_image: Optional[str] = None
    after_image: Optional[str] = None

class AssignComplaint(BaseModel):
    priority: str
    department_id: str
    officer_id: str
    admin_remark: Optional[str] = None

class PublicComplaint(BaseModel):
    id: str
    description: str
    category: Optional[str] = None
    priority: Optional[str] = None
    location: Location
    status: str
    progress: int
    department_id: Optional[str] = None
    department_name: Optional[str] = None
    created_at: str
    expected_resolution: Optional[str] = None
    support_count: int = 0
    image_url: Optional[str] = None
    before_image: Optional[str] = None
    after_image: Optional[str] = None
    officer_remark: Optional[str] = None
