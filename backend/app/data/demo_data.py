from datetime import datetime
from app.schemas.all_schemas import User, Complaint, Location, AIAnalysis

departments_db = [
    {"id": "D1", "name": "Road & Transport Department"},
    {"id": "D2", "name": "Water Supply Department"},
    {"id": "D3", "name": "Drainage & Sewerage Department"},
    {"id": "D4", "name": "Waste Management / Sanitation Department"},
    {"id": "D5", "name": "Electrical / Street Lighting Department"},
    {"id": "D6", "name": "Tree & Environment Department"},
    {"id": "D7", "name": "Public Health Department"},
    {"id": "D8", "name": "Public Infrastructure Department"},
    {"id": "D9", "name": "Encroachment & Enforcement Department"},
    {"id": "D10", "name": "General Services Department"}
]

users_db = [
    User(id="U1", name="Citizen John", email="citizen@example.com", role="CITIZEN"),
    User(id="U_ADMIN", name="Admin Alice", email="admin@example.com", role="ADMIN"),
    
    # Officers
    User(id="O1", name="Rahul Sharma", email="rahul@example.com", role="OFFICER", department_id="D1"),
    User(id="O2", name="Amit Patil", email="amit@example.com", role="OFFICER", department_id="D1"),
    User(id="O3", name="Neha Shah", email="neha@example.com", role="OFFICER", department_id="D2"),
    User(id="O4", name="Raj Mehta", email="raj@example.com", role="OFFICER", department_id="D2"),
    User(id="O5", name="Sameer Joshi", email="sameer@example.com", role="OFFICER", department_id="D3"),
    User(id="O6", name="Priya Singh", email="priya@example.com", role="OFFICER", department_id="D4"),
    User(id="O7", name="Karan Desai", email="karan@example.com", role="OFFICER", department_id="D4"),
    User(id="O8", name="Akash Kumar", email="akash@example.com", role="OFFICER", department_id="D5"),
    User(id="O9", name="Rohan More", email="rohan@example.com", role="OFFICER", department_id="D6"),
    User(id="O10", name="Sneha Patel", email="sneha@example.com", role="OFFICER", department_id="D7"),
    User(id="O11", name="Vivek Shah", email="vivek@example.com", role="OFFICER", department_id="D8"),
    User(id="O12", name="Arjun Verma", email="arjun@example.com", role="OFFICER", department_id="D9"),
    User(id="O13", name="Pooja Mehta", email="pooja@example.com", role="OFFICER", department_id="D10"),
]

complaints_db = [
    Complaint(
        id="GRV-1001",
        description="Large pothole near Central Road bus stop causing traffic issues.",
        category="Road",
        location=Location(latitude=19.0760, longitude=72.8777, address="Central Road"),
        
        ai_category="Road",
        ai_priority="High",
        ai_department="Road & Transport Department",
        ai_confidence=0.95,
        
        priority="High",
        department_id="D1",
        department_name="Road & Transport Department",
        officer_id="O1",
        officer_name="Rahul Sharma",
        
        status="In Progress",
        progress=65,
        citizen_id="U1",
        created_at="2026-08-28T10:00:00",
        updated_at="2026-08-29T10:00:00",
        expected_resolution="2026-09-03T00:00:00",
        support_count=12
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
        
        priority="Medium",
        department_id="D4",
        department_name="Waste Management / Sanitation Department",
        officer_id="O6",
        officer_name="Priya Singh",
        
        status="Resolved",
        progress=100,
        citizen_id="U1",
        created_at="2026-08-25T10:00:00",
        updated_at="2026-08-27T10:00:00",
        expected_resolution="2026-08-27T00:00:00",
        support_count=5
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
        support_count=2
    ),
    Complaint(
        id="GRV-1004",
        description="Broken streetlight in the park.",
        category="Electrical",
        location=Location(latitude=19.0950, longitude=72.8950, address="City Park"),
        
        ai_category="Electrical",
        ai_priority="Medium",
        ai_department="Electrical / Street Lighting Department",
        ai_confidence=0.90,
        
        status="Awaiting Admin Review",
        progress=0,
        citizen_id="U1",
        created_at="2026-09-03T10:00:00",
        updated_at="2026-09-03T10:00:00",
        support_count=0
    )
]

def get_db():
    return complaints_db

def get_users():
    return users_db

def get_departments():
    return departments_db
