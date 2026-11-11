from typing import Dict, Any, Optional, List
from app.data.demo_data import get_db, get_users, get_departments

ACTIVE_WORKLOAD_STATUSES = {
    "Assigned",
    "Accepted by Officer",
    "In Progress",
    "Work Completed",
    "Awaiting Citizen Verification"
}

def select_best_officer_for_department(department_id_or_name: str) -> Optional[Dict[str, Any]]:
    """
    Selects an available officer from the specified department based on real workload analysis.
    Finds officers belonging to the department, counts active assigned complaints,
    and returns the officer with the lowest current workload.
    """
    db = get_db()
    users = get_users()
    departments = get_departments()

    # Resolve department_id
    dept_id = department_id_or_name
    dept_obj = next((d for d in departments if d["id"] == department_id_or_name or d["name"].lower() == department_id_or_name.lower()), None)
    if dept_obj:
        dept_id = dept_obj["id"]

    # Filter officers belonging to this department
    department_officers = [u for u in users if u.role == "OFFICER" and u.department_id == dept_id]

    if not department_officers:
        # Fallback to any officer if department mismatch
        department_officers = [u for u in users if u.role == "OFFICER"]

    if not department_officers:
        return None

    # Calculate active workload for each officer
    officer_workloads = []
    for officer in department_officers:
        workload_count = sum(
            1 for c in db 
            if c.officer_id == officer.id and c.status in ACTIVE_WORKLOAD_STATUSES
        )
        officer_workloads.append({
            "officer_id": officer.id,
            "officer_name": officer.name,
            "department_id": officer.department_id,
            "active_workload": workload_count
        })

    # Sort by workload count ascending, tie-breaker officer_id ascending
    officer_workloads.sort(key=lambda x: (x["active_workload"], x["officer_id"]))
    best_officer = officer_workloads[0]

    return best_officer
