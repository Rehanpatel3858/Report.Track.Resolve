from datetime import datetime
from app.schemas.all_schemas import User, Complaint, Location, AIAnalysis
from app.data.seed_credentials import ADMIN_SEED, CITIZEN_SEEDS, OFFICER_SEEDS
from app.services.auth_service import hash_password
from app.db.mysql import list_all_users
from app.db.mongodb import get_all_complaints, init_mongodb

departments_db = [
    {"id": "D1", "name": "Road & Transport Department", "description": "Road infrastructure and transportation complaints", "icon": "🛣️"},
    {"id": "D2", "name": "Water Supply Department", "description": "Water supply and pipeline complaints", "icon": "💧"},
    {"id": "D3", "name": "Drainage & Sewerage Department", "description": "Drainage and sewerage complaints", "icon": "🚰"},
    {"id": "D4", "name": "Waste Management / Sanitation Department", "description": "Garbage and sanitation complaints", "icon": "🧹"},
    {"id": "D5", "name": "Electrical / Street Lighting Department", "description": "Street lighting and electrical infrastructure", "icon": "💡"},
    {"id": "D6", "name": "Tree & Environment Department", "description": "Trees and environmental complaints", "icon": "🌳"},
    {"id": "D7", "name": "Public Health Department", "description": "Public health-related complaints", "icon": "🏥"},
    {"id": "D8", "name": "Public Infrastructure Department", "description": "Public infrastructure and facilities", "icon": "🏢"},
    {"id": "D9", "name": "Encroachment & Enforcement Department", "description": "Encroachment and unauthorized occupation complaints", "icon": "⚠️"},
    {"id": "D10", "name": "General Services Department", "description": "Other civic service complaints", "icon": "📋"}
]

def _build_seed_users():
    seeded = [
        User(
            id=ADMIN_SEED["id"],
            name=ADMIN_SEED["name"],
            email=ADMIN_SEED["email"],
            role=ADMIN_SEED["role"],
            password_hash=hash_password(ADMIN_SEED["password"]),
        )
    ]
    for c in CITIZEN_SEEDS:
        seeded.append(
            User(
                id=c["id"],
                name=c["name"],
                email=c["email"],
                phone=c.get("phone"),
                role=c["role"],
                password_hash=hash_password(c["password"]),
            )
        )
    for o in OFFICER_SEEDS:
        seeded.append(
            User(
                id=o["id"],
                name=o["name"],
                email=o["email"],
                role=o["role"],
                department_id=o["department_id"],
                password_hash=hash_password(o["password"]),
            )
        )
    return seeded


users_db = _build_seed_users()

SEED_COMPLAINTS = [
    Complaint(
        id="GRV-1001",
        description="Large pothole near Central Road bus stop causing traffic issues.",
        category="Road",
        location=Location(latitude=19.0760, longitude=72.8777, address="Central Road"),
        
        ai_category="Road",
        ai_priority="High",
        ai_department="Road & Transport Department",
        ai_confidence=0.95,
        ml_priority="High",
        gemini_priority="High",
        final_ai_priority="High",
        admin_verified_priority="High",
        
        priority="High",
        department_id="D1",
        department_name="Road & Transport Department",
        officer_id="O1",
        officer_name="Rahul Sharma",
        
        status="In Progress",
        progress=64,
        citizen_id="U1",
        created_at="2026-08-28T10:00:00",
        updated_at="2026-08-29T10:00:00",
        expected_resolution="2026-09-03T00:00:00",
        support_count=7,
        supporters=["U1", "CIT-002", "CIT-003", "CIT-004", "CIT-005", "CIT-006", "CIT-007"],
        duplicate_status="unique"
    ),
    Complaint(
        id="GRV-1002",
        description="Garbage accumulation at Market Area.",
        category="Waste Management",
        location=Location(latitude=19.0800, longitude=72.8800, address="Market Area"),
        
        ai_category="Waste Management",
        ai_priority="Medium",
        ai_department="Waste Management / Sanitation Department",
        ai_confidence=0.88,
        ml_priority="Medium",
        gemini_priority="Medium",
        final_ai_priority="Medium",
        admin_verified_priority="Medium",
        
        priority="Medium",
        department_id="D4",
        department_name="Waste Management / Sanitation Department",
        officer_id="O6",
        officer_name="Priya Singh",
        
        status="Resolved",
        progress=100,
        citizen_id="U1",
        created_at="2026-07-01T10:00:00",
        updated_at="2026-07-03T10:00:00",
        expected_resolution="2026-07-03T00:00:00",
        support_count=5,
        supporters=["U1", "CIT-010", "CIT-011", "CIT-012", "CIT-013"],
        duplicate_status="unique"
    ),
    Complaint(
        id="GRV-1003",
        description="Major water leakage near main road crossing.",
        category="Water Supply",
        location=Location(latitude=19.0900, longitude=72.8900, address="Main Road"),
        
        ai_category="Water Supply",
        ai_priority="Critical",
        ai_department="Water Supply Department",
        ai_confidence=0.92,
        ml_priority="Critical",
        gemini_priority="Critical",
        final_ai_priority="Critical",
        admin_verified_priority="Critical",
        
        priority="Critical",
        department_id="D2",
        department_name="Water Supply Department",
        officer_id="O3",
        officer_name="Neha Shah",
        
        status="Assigned",
        progress=25,
        citizen_id="U1",
        created_at="2026-09-01T08:00:00",
        updated_at="2026-09-01T09:00:00",
        expected_resolution="2026-09-02T00:00:00",
        support_count=2,
        supporters=["U1", "CIT-020"],
        duplicate_status="unique"
    ),
    Complaint(
        id="GRV-1004",
        description="Broken Streetlight in City Park",
        category="Electrical",
        location=Location(latitude=19.0950, longitude=72.8950, address="City Park"),
        
        ai_category="Electrical",
        ai_priority="Medium",
        ai_department="Electrical / Street Lighting Department",
        ai_confidence=0.90,
        ml_priority="Medium",
        gemini_priority="Medium",
        final_ai_priority="Medium",
        admin_verified_priority="Medium",
        
        priority="Medium",
        department_id="D5",
        department_name="Electrical / Street Lighting Department",
        officer_id="O8",
        officer_name="Akash Kumar",
        
        status="In Progress",
        progress=64,
        officer_remark="Replacement component installation is underway.",
        citizen_id="U1",
        created_at="2026-09-14T09:32:00",
        updated_at="2026-09-14T14:00:00",
        support_count=1,
        supporters=["U1"],
        duplicate_status="unique",
        timeline=[
            {
                "timestamp": "14 Sep, 09:32 AM",
                "title": "Complaint Submitted",
                "description": "Your complaint was successfully registered.",
                "status": "completed"
            },
            {
                "timestamp": "14 Sep, 09:33 AM",
                "title": "AI Analysis Completed",
                "description": "Category: Electrical | Priority: Medium | Department: Electrical / Street Lighting",
                "status": "completed",
                "meta": {
                    "Category": "Electrical",
                    "Priority": "Medium",
                    "Department": "Electrical / Street Lighting"
                }
            },
            {
                "timestamp": "14 Sep, 09:40 AM",
                "title": "Admin Verified",
                "description": "Complaint verified and approved for assignment.",
                "status": "completed"
            },
            {
                "timestamp": "14 Sep, 09:42 AM",
                "title": "Assigned to Department",
                "description": "Electrical / Street Lighting Department",
                "status": "completed",
                "meta": {
                    "Department": "Electrical / Street Lighting Department",
                    "Officer": "Akash Kumar"
                }
            },
            {
                "timestamp": "14 Sep, 10:15 AM",
                "title": "Officer Accepted",
                "description": "Officer has accepted the complaint.",
                "status": "completed"
            },
            {
                "timestamp": "14 Sep, 12:30 PM",
                "title": "Inspection Completed",
                "description": "Issue confirmed at reported location.",
                "status": "completed"
            },
            {
                "timestamp": "14 Sep, 02:00 PM",
                "title": "Work In Progress",
                "description": '"Replacement component installation is underway."',
                "progress": 64,
                "status": "in_progress"
            },
            {
                "timestamp": "Upcoming",
                "title": "Work Completion",
                "description": "Officer completes repair work and submits proof.",
                "status": "upcoming"
            },
            {
                "timestamp": "Upcoming",
                "title": "Citizen Verification",
                "description": "Citizen verifies resolution on-site.",
                "status": "upcoming"
            }
        ]
    )
]

_mongo_initialized = False


def ensure_mongo_initialized():
    global _mongo_initialized
    if not _mongo_initialized:
        init_mongodb(seed_complaints=SEED_COMPLAINTS)
        _mongo_initialized = True


def get_db():
    ensure_mongo_initialized()
    return get_all_complaints()


def get_users():
    return list_all_users()

def get_departments():
    return departments_db

# Re-export Help Centre data and CRUD functions
from app.data.help_data import (
    get_help_departments,
    get_help_department_by_id,
    create_help_department,
    update_help_department,
    delete_help_department,
    get_help_documents,
    get_help_document_by_id,
    create_help_document,
    update_help_document,
    delete_help_document,
    get_help_faqs,
    find_rules_for_category,
    get_all_document_chunks,
    get_document_chunks,
    add_document_chunks,
    delete_document_chunks
)

