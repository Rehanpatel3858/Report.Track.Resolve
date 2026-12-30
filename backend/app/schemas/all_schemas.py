from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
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
    email: Optional[str] = None
    identifier: Optional[str] = None
    password: str

class CitizenRegister(BaseModel):
    name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    identifier: Optional[str] = None
    password: str

class OfficerLogin(BaseModel):
    identifier: Optional[str] = None
    email: Optional[str] = None
    password: str

class AdminLogin(BaseModel):
    username: Optional[str] = None
    email: Optional[str] = None
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: Optional[str] = None
    user: Optional[Dict[str, Any]] = None

class User(BaseModel):
    id: str
    mysql_id: Optional[int] = None
    name: str
    email: str
    phone: Optional[str] = None
    role: str
    department_id: Optional[str] = None
    password_hash: Optional[str] = Field(default=None, exclude=True)

class Location(BaseModel):
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    address: Optional[str] = None

class ComplaintCreate(BaseModel):
    title: Optional[str] = None
    description: str
    category: Optional[str] = None
    location: Location
    image_url: Optional[str] = None
    ai_analysis: Optional['AIAnalysis'] = None
    bypass_duplicate_check: Optional[bool] = False


class AIAnalysis(BaseModel):
    primary_issue: Optional[str] = None
    category: str
    priority: str
    suggested_department: str
    summary: str
    reason: str
    confidence: float

class AIRecommendation(BaseModel):
    primary_issue: Optional[str] = None
    category: str
    subcategory: Optional[str] = "General Issue"
    priority: str # Low, Medium, High, Critical
    suggested_department_id: str
    suggested_department_name: str
    suggested_officer_id: Optional[str] = None
    suggested_officer_name: Optional[str] = None
    suggested_officer_active_workload: Optional[int] = 0
    admin_remark: str
    reason: str
    confidence: float = 0.90
    confidence_breakdown: Optional[Dict[str, float]] = Field(default_factory=lambda: {
        "category": 0.90,
        "priority": 0.92,
        "department": 0.95,
        "overall": 0.92
    })
    verification_required: bool = False
    suspicious_indicators: Optional[List[str]] = Field(default_factory=list)
    ml_department: Optional[str] = None
    ml_confidence: Optional[float] = None
    ml_priority: Optional[str] = None
    ml_priority_confidence: Optional[float] = None
    ml_supporting_signals: Optional[List[str]] = Field(default_factory=list)
    gemini_department: Optional[str] = None
    gemini_confidence: Optional[float] = None
    gemini_priority: Optional[str] = None
    final_ai_priority: Optional[str] = None
    classification_conflict: Optional[bool] = False
    conflict_reasons: Optional[List[str]] = Field(default_factory=list)
    analysis_version: Optional[int] = 1
    model_version: Optional[str] = "3.1"
    analysis_timestamp: Optional[str] = None

    def __getitem__(self, item: str) -> Any:
        return getattr(self, item)

    def __contains__(self, item: str) -> bool:
        return hasattr(self, item)

    def get(self, item: str, default: Any = None) -> Any:
        return getattr(self, item, default)

    def keys(self):
        return self.model_dump().keys()

class Complaint(BaseModel):
    id: str
    title: Optional[str] = None
    description: str
    category: Optional[str] = None
    location: Location
    image_url: Optional[str] = None
    citizen_name: Optional[str] = None
    
    # AI recommendations
    ai_category: Optional[str] = None
    ai_priority: Optional[str] = None
    ai_department: Optional[str] = None
    ai_summary: Optional[str] = None
    ai_reason: Optional[str] = None
    ai_confidence: Optional[float] = None
    ai_recommendation: Optional[AIRecommendation] = None
    
    # Explicit Priority Tracking
    ml_priority: Optional[str] = None
    gemini_priority: Optional[str] = None
    final_ai_priority: Optional[str] = None
    admin_verified_priority: Optional[str] = None
    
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
    rejection_reason: Optional[str] = None
    admin_approved_at: Optional[str] = None
    ai_modified_fields: Optional[List[str]] = []
    
    # Misc & Duplicate tracking
    support_count: int = 1
    supporters: List[str] = []
    feedback: Optional[str] = None
    duplicate_score: Optional[float] = None
    duplicate_of: Optional[str] = None
    duplicate_status: str = "unique"
    duplicate_reason: Optional[str] = None
    matched_complaint_id: Optional[str] = None
    distance_meters: Optional[float] = None
    timeline: Optional[List[dict]] = None

class StatusUpdate(BaseModel):
    status: str
    progress: int = Field(ge=0, le=100)
    remarks: Optional[str] = None
    before_image: Optional[str] = None
    after_image: Optional[str] = None

class AssignComplaint(BaseModel):
    priority: str
    department_id: str
    officer_id: str
    admin_remark: Optional[str] = None

class ApproveAssignmentRequest(BaseModel):
    priority: str
    department_id: str
    officer_id: str
    admin_remark: str

class RejectComplaintRequest(BaseModel):
    rejection_reason: str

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
    officer_name: Optional[str] = None
    created_at: str
    updated_at: Optional[str] = None
    expected_resolution: Optional[str] = None
    support_count: int = 1
    image_url: Optional[str] = None
    before_image: Optional[str] = None
    after_image: Optional[str] = None
    officer_remark: Optional[str] = None
    duplicate_status: str = "unique"
    matched_complaint_id: Optional[str] = None
    rejection_reason: Optional[str] = None
    timeline: Optional[List[dict]] = None
    ai_category: Optional[str] = None
    ai_priority: Optional[str] = None
    ai_department: Optional[str] = None
    ai_summary: Optional[str] = None
    ai_reason: Optional[str] = None
    ai_modified_fields: Optional[List[str]] = []
    ml_priority: Optional[str] = None
    gemini_priority: Optional[str] = None
    final_ai_priority: Optional[str] = None
    admin_verified_priority: Optional[str] = None

class GeminiDuplicateCheckResult(BaseModel):
    same_issue: bool
    similarity: float
    reason: str

class DuplicateCheckResponse(BaseModel):
    result: str # "duplicate", "possible_duplicate", "unique"
    score: float
    distance_meters: Optional[float] = None
    matched_complaint: Optional[PublicComplaint] = None
    reason: Optional[str] = None

class DuplicateOverrideRequest(BaseModel):
    confirm_duplicate: bool # True to confirm duplicate of matched, False to mark as unique/different issue

class HelpDepartment(BaseModel):
    id: str
    name: str
    name_mr: Optional[str] = ""
    name_hi: Optional[str] = ""
    code: str
    icon: str = "🏛️"
    description: str
    description_mr: Optional[str] = ""
    description_hi: Optional[str] = ""
    officialWebsiteUrl: str
    topics: List[str] = Field(default_factory=list)
    topics_mr: List[str] = Field(default_factory=list)
    topics_hi: List[str] = Field(default_factory=list)
    aiSummary: Optional[str] = None
    aiSummary_mr: Optional[str] = None
    aiSummary_hi: Optional[str] = None
    importantRegulations: List[str] = Field(default_factory=list)
    permissions: List[str] = Field(default_factory=list)
    restrictions: List[str] = Field(default_factory=list)
    citizenResponsibilities: List[str] = Field(default_factory=list)
    commonViolations: List[str] = Field(default_factory=list)
    isActive: bool = True
    order: int = 1

class HelpDepartmentCreate(BaseModel):
    name: str
    name_mr: Optional[str] = ""
    name_hi: Optional[str] = ""
    code: str
    icon: Optional[str] = "🏛️"
    description: str
    description_mr: Optional[str] = ""
    description_hi: Optional[str] = ""
    officialWebsiteUrl: str
    topics: Optional[List[str]] = Field(default_factory=list)
    topics_mr: Optional[List[str]] = Field(default_factory=list)
    topics_hi: Optional[List[str]] = Field(default_factory=list)
    isActive: Optional[bool] = True
    order: Optional[int] = 1

class HelpDepartmentUpdate(BaseModel):
    name: Optional[str] = None
    name_mr: Optional[str] = None
    name_hi: Optional[str] = None
    code: Optional[str] = None
    icon: Optional[str] = None
    description: Optional[str] = None
    description_mr: Optional[str] = None
    description_hi: Optional[str] = None
    officialWebsiteUrl: Optional[str] = None
    topics: Optional[List[str]] = None
    topics_mr: Optional[List[str]] = None
    topics_hi: Optional[List[str]] = None
    aiSummary: Optional[str] = None
    aiSummary_mr: Optional[str] = None
    aiSummary_hi: Optional[str] = None
    importantRegulations: Optional[List[str]] = None
    permissions: Optional[List[str]] = None
    restrictions: Optional[List[str]] = None
    citizenResponsibilities: Optional[List[str]] = None
    commonViolations: Optional[List[str]] = None
    isActive: Optional[bool] = None
    order: Optional[int] = None

class HelpDocument(BaseModel):
    documentId: str
    departmentId: str
    departmentName: str
    title: str
    title_mr: Optional[str] = ""
    title_hi: Optional[str] = ""
    description: str
    description_mr: Optional[str] = ""
    description_hi: Optional[str] = ""
    category: str
    officialUrl: str
    documentType: str = "PDF" # "PDF" or "Webpage"
    language: str = "English" # "English", "Marathi", "Hindi", "Bilingual"
    issuingAuthority: str
    publicationDate: Optional[str] = None
    lastVerifiedDate: Optional[str] = None
    status: str = "Active" # "Active", "Archived", "Under Review"
    verificationStatus: str = "Verified" # "Verified", "Pending Verification", "Rejected"
    relatedComplaintCategories: List[str] = Field(default_factory=list)
    aiSummary: Optional[str] = None
    keyRegulations: List[str] = Field(default_factory=list)
    restrictions: List[str] = Field(default_factory=list)
    penalties: List[str] = Field(default_factory=list)
    extractedText: Optional[str] = None
    chunksCount: int = 0
    createdAt: str
    updatedAt: str

class HelpDocumentCreate(BaseModel):
    departmentId: str
    title: str
    title_mr: Optional[str] = ""
    title_hi: Optional[str] = ""
    description: str
    description_mr: Optional[str] = ""
    description_hi: Optional[str] = ""
    category: str
    officialUrl: str
    documentType: str = "PDF"
    language: str = "English"
    issuingAuthority: str
    publicationDate: Optional[str] = None
    lastVerifiedDate: Optional[str] = None
    status: str = "Active"
    verificationStatus: Optional[str] = "Verified"
    relatedComplaintCategories: Optional[List[str]] = Field(default_factory=list)

class HelpDocumentUpdate(BaseModel):
    departmentId: Optional[str] = None
    title: Optional[str] = None
    title_mr: Optional[str] = None
    title_hi: Optional[str] = None
    description: Optional[str] = None
    description_mr: Optional[str] = None
    description_hi: Optional[str] = None
    category: Optional[str] = None
    officialUrl: Optional[str] = None
    documentType: Optional[str] = None
    language: Optional[str] = None
    issuingAuthority: Optional[str] = None
    publicationDate: Optional[str] = None
    lastVerifiedDate: Optional[str] = None
    status: Optional[str] = None
    verificationStatus: Optional[str] = None
    relatedComplaintCategories: Optional[List[str]] = None
    aiSummary: Optional[str] = None
    keyRegulations: Optional[List[str]] = None
    restrictions: Optional[List[str]] = None
    penalties: Optional[List[str]] = None

class DocumentChunk(BaseModel):
    chunkId: str
    documentId: str
    departmentId: str
    documentTitle: str
    pageNumber: Optional[str] = None
    sectionNumber: Optional[str] = None
    heading: Optional[str] = None
    text: str
    keywords: List[str] = Field(default_factory=list)
    officialUrl: str
    issuingAuthority: Optional[str] = None

class AskAIQuestionRequest(BaseModel):
    question: str
    departmentId: Optional[str] = None
    language: Optional[str] = "auto" # "en", "mr", "hi", "hinglish", "auto"

class OfficialReference(BaseModel):
    documentName: str
    documentId: str
    sectionNumber: Optional[str] = None
    pageNumber: Optional[str] = None
    issuingAuthority: str
    officialUrl: str

class AskAIQuestionResponse(BaseModel):
    shortAnswer: str
    applicableRule: str
    importantConditions: List[str]
    whatCitizensShouldDo: str
    officialReference: Optional[OfficialReference] = None
    confidenceStatus: str # "Exact Retrieved Source", "Partially Supported", "Unavailable"
    detectedLanguage: str
    retrievedChunksCount: int = 0
    suggestedComplaintCategory: Optional[str] = None
    disclaimer: str

class EligibilityCheckRequest(BaseModel):
    departmentId: str
    answers: Dict[str, Any]

class EligibilityCheckResponse(BaseModel):
    departmentId: str
    identifiedIssue: str
    applicableRules: List[str]
    requiredEvidence: List[str]
    suggestedNextSteps: List[str]
    suggestedCategory: str
    draftDescription: str
    disclaimer: str

class HelpFAQ(BaseModel):
    id: str
    departmentId: str
    question: str
    question_mr: str
    question_hi: Optional[str] = ""
    answer: str
    answer_mr: str
    answer_hi: Optional[str] = ""
    relatedRule: Optional[str] = None



