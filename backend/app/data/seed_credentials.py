"""
Seed Credentials Configuration for CivicResolve.
Reads seed passwords strictly from environment variables (`backend/.env`).
No plaintext passwords or secrets are stored in source code.
"""

import os
from pathlib import Path
from typing import List, Dict, Any
from dotenv import load_dotenv

_ENV_PATH = Path(__file__).resolve().parents[2] / ".env"
if _ENV_PATH.exists():
    load_dotenv(dotenv_path=_ENV_PATH, override=False)

ADMIN_SEED: Dict[str, Any] = {
    "id": "U_ADMIN",
    "name": "Admin Alice",
    "username": os.getenv("ADMIN_USERNAME", "admin"),
    "email": os.getenv("ADMIN_EMAIL", "admin@example.com"),
    "role": "ADMIN",
    "password": os.getenv("ADMIN_PASSWORD", ""),
}

CITIZEN_SEEDS: List[Dict[str, Any]] = [
    {
        "id": "U1",
        "name": "Citizen John",
        "email": "citizen@example.com",
        "phone": "9800000001",
        "role": "CITIZEN",
        "password": os.getenv("CITIZEN_SEED_PASSWORD", ""),
    },
]

OFFICER_SEEDS: List[Dict[str, Any]] = [
    {"id": "O1",  "name": "Rahul Sharma", "email": "rahul@example.com",  "role": "OFFICER", "department_id": "D1",  "password": os.getenv("OFFICER_O1_PASSWORD", "")},
    {"id": "O2",  "name": "Amit Patil",   "email": "amit@example.com",   "role": "OFFICER", "department_id": "D1",  "password": os.getenv("OFFICER_O2_PASSWORD", "")},
    {"id": "O3",  "name": "Neha Shah",    "email": "neha@example.com",   "role": "OFFICER", "department_id": "D2",  "password": os.getenv("OFFICER_O3_PASSWORD", "")},
    {"id": "O4",  "name": "Raj Mehta",    "email": "raj@example.com",    "role": "OFFICER", "department_id": "D2",  "password": os.getenv("OFFICER_O4_PASSWORD", "")},
    {"id": "O5",  "name": "Sameer Joshi", "email": "sameer@example.com", "role": "OFFICER", "department_id": "D3",  "password": os.getenv("OFFICER_O5_PASSWORD", "")},
    {"id": "O6",  "name": "Priya Singh",  "email": "priya@example.com",  "role": "OFFICER", "department_id": "D4",  "password": os.getenv("OFFICER_O6_PASSWORD", "")},
    {"id": "O7",  "name": "Karan Desai",  "email": "karan@example.com",  "role": "OFFICER", "department_id": "D4",  "password": os.getenv("OFFICER_O7_PASSWORD", "")},
    {"id": "O8",  "name": "Akash Kumar",  "email": "akash@example.com",  "role": "OFFICER", "department_id": "D5",  "password": os.getenv("OFFICER_O8_PASSWORD", "")},
    {"id": "O9",  "name": "Rohan More",   "email": "rohan@example.com",  "role": "OFFICER", "department_id": "D6",  "password": os.getenv("OFFICER_O9_PASSWORD", "")},
    {"id": "O10", "name": "Sneha Patel",  "email": "sneha@example.com",  "role": "OFFICER", "department_id": "D7",  "password": os.getenv("OFFICER_O10_PASSWORD", "")},
    {"id": "O11", "name": "Vivek Shah",   "email": "vivek@example.com",  "role": "OFFICER", "department_id": "D8",  "password": os.getenv("OFFICER_O11_PASSWORD", "")},
    {"id": "O12", "name": "Arjun Verma",  "email": "arjun@example.com",  "role": "OFFICER", "department_id": "D9",  "password": os.getenv("OFFICER_O12_PASSWORD", "")},
    {"id": "O13", "name": "Pooja Mehta",  "email": "pooja@example.com",  "role": "OFFICER", "department_id": "D10", "password": os.getenv("OFFICER_O13_PASSWORD", "")},
]
