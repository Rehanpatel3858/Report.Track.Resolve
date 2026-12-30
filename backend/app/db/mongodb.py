"""
MongoDB Grievance & Operational Logs Repository for CivicResolve.
Uses PyMongo to store and query complaints (`complaints` collection)
and admin/officer/citizen audit status history (`complaint_logs` collection).
"""

import os
import re
import logging
from pathlib import Path
from datetime import datetime, timezone
from typing import Optional, List, Dict, Any

from pymongo import MongoClient, ASCENDING, DESCENDING
from pymongo.errors import PyMongoError
from dotenv import load_dotenv
from fastapi import HTTPException

from app.schemas.all_schemas import Complaint, Location, AIRecommendation

logger = logging.getLogger("civicresolve.mongodb")

_BACKEND_DIR = Path(__file__).resolve().parents[2]
_ENV_PATH = _BACKEND_DIR / ".env"

_client: Optional[MongoClient] = None


def _get_mongo_config() -> Dict[str, str]:
    if _ENV_PATH.exists():
        load_dotenv(dotenv_path=_ENV_PATH, override=False)
    return {
        "uri": os.getenv("MONGO_URI", "mongodb://localhost:27017"),
        "db_name": os.getenv("MONGO_DB_NAME", "civicresolve"),
    }


def get_mongo_db():
    global _client
    cfg = _get_mongo_config()
    try:
        if _client is None:
            _client = MongoClient(cfg["uri"], serverSelectionTimeoutMS=5000)
        return _client[cfg["db_name"]]
    except PyMongoError as exc:
        logger.error("MongoDB connection failed: %s", exc)
        raise HTTPException(
            status_code=503,
            detail="MongoDB grievance database unavailable. Verify MONGO_URI and MONGO_DB_NAME in backend/.env.",
        ) from exc


def _complaint_to_doc(c: Complaint, citizen_name: Optional[str] = None) -> Dict[str, Any]:
    loc_dict = c.location.model_dump() if isinstance(c.location, Location) else (c.location or {})
    ai_rec_dict = (
        c.ai_recommendation.model_dump()
        if isinstance(c.ai_recommendation, AIRecommendation)
        else c.ai_recommendation
    )
    resolved_title = c.title or (
        c.description[:80] + ("..." if len(c.description) > 80 else "")
    )
    attachments = {
        "citizen_image": c.image_url,
        "before_image": c.before_image,
        "after_image": c.after_image,
    }
    return {
        "issue_id": c.id,
        "id": c.id,
        "citizen_id": c.citizen_id,
        "citizen_name": c.citizen_name or citizen_name or ("Guest Citizen" if c.citizen_id == "GUEST" else f"Citizen {c.citizen_id}"),
        "title": resolved_title,
        "description": c.description,
        "category": c.category,
        "department": c.department_name or c.ai_department,
        "department_id": c.department_id,
        "department_name": c.department_name,
        "priority": c.priority,
        "location": loc_dict,
        "status": c.status,
        "progress": c.progress,
        "attachments": attachments,
        "image_url": c.image_url,
        "before_image": c.before_image,
        "after_image": c.after_image,
        "assigned_officer_id": c.officer_id,
        "officer_id": c.officer_id,
        "officer_name": c.officer_name,
        "admin_notes": c.admin_remark,
        "admin_remark": c.admin_remark,
        "officer_remark": c.officer_remark,
        "rejection_reason": c.rejection_reason,
        "admin_approved_at": c.admin_approved_at,
        "ai_modified_fields": c.ai_modified_fields or [],
        "ai_category": c.ai_category,
        "ai_priority": c.ai_priority,
        "ai_department": c.ai_department,
        "ai_summary": c.ai_summary,
        "ai_reason": c.ai_reason,
        "ai_confidence": c.ai_confidence,
        "ai_recommendation": ai_rec_dict,
        "ml_priority": c.ml_priority,
        "gemini_priority": c.gemini_priority,
        "final_ai_priority": c.final_ai_priority,
        "admin_verified_priority": c.admin_verified_priority,
        "support_count": c.support_count,
        "supporters": c.supporters or [],
        "feedback": c.feedback,
        "duplicate_score": c.duplicate_score,
        "duplicate_of": c.duplicate_of,
        "duplicate_status": c.duplicate_status,
        "duplicate_reason": c.duplicate_reason,
        "matched_complaint_id": c.matched_complaint_id,
        "distance_meters": c.distance_meters,
        "status_history": c.timeline or [],
        "timeline": c.timeline,
        "created_at": c.created_at,
        "updated_at": c.updated_at,
        "expected_resolution": c.expected_resolution,
    }


def _doc_to_complaint(doc: Dict[str, Any]) -> Complaint:
    attachments = doc.get("attachments") or {}
    issue_id = str(doc.get("issue_id") or doc.get("id") or "")
    officer_id = doc.get("assigned_officer_id") if doc.get("assigned_officer_id") is not None else doc.get("officer_id")
    admin_remark = doc.get("admin_notes") if doc.get("admin_notes") is not None else doc.get("admin_remark")
    timeline = doc.get("timeline") if doc.get("timeline") is not None else doc.get("status_history")

    return Complaint(
        id=issue_id,
        title=doc.get("title"),
        description=doc.get("description", ""),
        category=doc.get("category"),
        location=Location(**(doc.get("location") or {})),
        image_url=doc.get("image_url") or attachments.get("citizen_image"),
        citizen_name=doc.get("citizen_name"),
        ai_category=doc.get("ai_category"),
        ai_priority=doc.get("ai_priority"),
        ai_department=doc.get("ai_department"),
        ai_summary=doc.get("ai_summary"),
        ai_reason=doc.get("ai_reason"),
        ai_confidence=doc.get("ai_confidence"),
        ai_recommendation=doc.get("ai_recommendation"),
        ml_priority=doc.get("ml_priority"),
        gemini_priority=doc.get("gemini_priority"),
        final_ai_priority=doc.get("final_ai_priority"),
        admin_verified_priority=doc.get("admin_verified_priority"),
        priority=doc.get("priority"),
        department_id=doc.get("department_id"),
        department_name=doc.get("department_name") or doc.get("department"),
        officer_id=officer_id,
        officer_name=doc.get("officer_name"),
        status=doc.get("status", "Awaiting Admin Review"),
        progress=int(doc.get("progress", 0)),
        citizen_id=str(doc.get("citizen_id", "GUEST")),
        created_at=doc.get("created_at", ""),
        updated_at=doc.get("updated_at", ""),
        expected_resolution=doc.get("expected_resolution"),
        admin_remark=admin_remark,
        officer_remark=doc.get("officer_remark"),
        before_image=doc.get("before_image") or attachments.get("before_image"),
        after_image=doc.get("after_image") or attachments.get("after_image"),
        rejection_reason=doc.get("rejection_reason"),
        admin_approved_at=doc.get("admin_approved_at"),
        ai_modified_fields=doc.get("ai_modified_fields", []),
        support_count=int(doc.get("support_count", 1)),
        supporters=[str(s) for s in (doc.get("supporters") or [])],
        feedback=doc.get("feedback"),
        duplicate_score=doc.get("duplicate_score"),
        duplicate_of=doc.get("duplicate_of"),
        duplicate_status=doc.get("duplicate_status", "unique"),
        duplicate_reason=doc.get("duplicate_reason"),
        matched_complaint_id=doc.get("matched_complaint_id"),
        distance_meters=doc.get("distance_meters"),
        timeline=timeline,
    )


def init_mongodb(seed_complaints: Optional[List[Complaint]] = None) -> Dict[str, Any]:
    db = get_mongo_db()
    complaints_col = db["complaints"]
    logs_col = db["complaint_logs"]

    # Create indexes
    complaints_col.create_index([("issue_id", ASCENDING)], unique=True)
    complaints_col.create_index([("citizen_id", ASCENDING)])
    complaints_col.create_index([("department_id", ASCENDING)])
    complaints_col.create_index([("assigned_officer_id", ASCENDING)])
    complaints_col.create_index([("status", ASCENDING)])
    complaints_col.create_index([("created_at", DESCENDING)])

    logs_col.create_index([("issue_id", ASCENDING), ("created_at", DESCENDING)])

    if seed_complaints and complaints_col.count_documents({}) == 0:
        docs = [_complaint_to_doc(c) for c in seed_complaints]
        if docs:
            complaints_col.insert_many(docs)
            for c in seed_complaints:
                logs_col.insert_one(
                    {
                        "issue_id": c.id,
                        "action": "SEEDED",
                        "actor_id": "SYSTEM",
                        "actor_role": "system",
                        "status": c.status,
                        "notes": "Initial sample grievance record seeded.",
                        "created_at": c.created_at or datetime.now(timezone.utc).isoformat(),
                    }
                )

    count = complaints_col.count_documents({})
    logger.info("MongoDB initialized ('%s', %s complaints).", db.name, count)
    return {"connected": True, "database": db.name, "complaints_count": count}


def get_next_complaint_id() -> str:
    db = get_mongo_db()
    max_num = 1000
    for doc in db["complaints"].find({}, {"issue_id": 1, "_id": 0}):
        m = re.search(r"(\d+)$", str(doc.get("issue_id", "")))
        if m:
            max_num = max(max_num, int(m.group(1)))
    return f"GRV-{max_num + 1}"


def get_all_complaints() -> List[Complaint]:
    db = get_mongo_db()
    docs = list(db["complaints"].find({}).sort("created_at", DESCENDING))
    return [_doc_to_complaint(d) for d in docs]


def get_complaints_by_citizen(citizen_id: str) -> List[Complaint]:
    db = get_mongo_db()
    docs = list(
        db["complaints"]
        .find({"$or": [{"citizen_id": str(citizen_id)}, {"supporters": str(citizen_id)}]})
        .sort("created_at", DESCENDING)
    )
    return [_doc_to_complaint(d) for d in docs]


def get_complaints_by_officer(officer_id: str, department_id: Optional[str] = None) -> List[Complaint]:
    db = get_mongo_db()
    or_clauses: List[Dict[str, Any]] = [
        {"assigned_officer_id": officer_id},
        {"officer_id": officer_id},
    ]
    if department_id:
        or_clauses.append(
            {
                "department_id": department_id,
                "$or": [{"assigned_officer_id": None}, {"assigned_officer_id": {"$exists": False}}, {"assigned_officer_id": ""}],
            }
        )
    docs = list(db["complaints"].find({"$or": or_clauses}).sort("created_at", DESCENDING))
    return [_doc_to_complaint(d) for d in docs]


def get_complaint_by_id(issue_id: str) -> Optional[Complaint]:
    if not isinstance(issue_id, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", issue_id):
        return None
    db = get_mongo_db()
    doc = db["complaints"].find_one({"$or": [{"issue_id": issue_id}, {"id": issue_id}]})
    return _doc_to_complaint(doc) if doc else None


def insert_complaint(complaint: Complaint, citizen_name: Optional[str] = None) -> Complaint:
    db = get_mongo_db()
    doc = _complaint_to_doc(complaint, citizen_name=citizen_name)
    db["complaints"].insert_one(doc)
    add_complaint_log(
        issue_id=complaint.id,
        action="SUBMITTED",
        actor_id=complaint.citizen_id,
        actor_role="citizen" if complaint.citizen_id != "GUEST" else "guest",
        status=complaint.status,
        notes=f"Complaint registered: {doc['title']}",
    )
    return _doc_to_complaint(doc)


def update_complaint(
    issue_id: str,
    updates: Dict[str, Any],
    log_entry: Optional[Dict[str, Any]] = None,
) -> Optional[Complaint]:
    db = get_mongo_db()
    mongo_updates = dict(updates)

    # Keep unified MongoDB schema fields synchronized with Complaint model aliases
    if "officer_id" in mongo_updates:
        mongo_updates["assigned_officer_id"] = mongo_updates["officer_id"]
    if "admin_remark" in mongo_updates:
        mongo_updates["admin_notes"] = mongo_updates["admin_remark"]
    if "department_name" in mongo_updates:
        mongo_updates["department"] = mongo_updates["department_name"]
    if "before_image" in mongo_updates:
        mongo_updates["attachments.before_image"] = mongo_updates["before_image"]
    if "after_image" in mongo_updates:
        mongo_updates["attachments.after_image"] = mongo_updates["after_image"]
    if "timeline" in mongo_updates:
        mongo_updates["status_history"] = mongo_updates["timeline"]

    res = db["complaints"].find_one_and_update(
        {"$or": [{"issue_id": issue_id}, {"id": issue_id}]},
        {"$set": mongo_updates},
        return_document=True,
    )
    if not res:
        return None

    if log_entry:
        add_complaint_log(
            issue_id=issue_id,
            action=log_entry.get("action", "UPDATED"),
            actor_id=log_entry.get("actor_id", "SYSTEM"),
            actor_role=log_entry.get("actor_role", "system"),
            status=res.get("status", ""),
            notes=log_entry.get("notes", ""),
            meta=log_entry.get("meta"),
        )
    return _doc_to_complaint(res)


def add_complaint_log(
    issue_id: str,
    action: str,
    actor_id: str,
    actor_role: str,
    status: str = "",
    notes: str = "",
    meta: Optional[Dict[str, Any]] = None,
) -> None:
    db = get_mongo_db()
    db["complaint_logs"].insert_one(
        {
            "issue_id": issue_id,
            "action": action,
            "actor_id": str(actor_id),
            "actor_role": actor_role,
            "status": status,
            "notes": notes,
            "meta": meta or {},
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
    )


def get_complaint_logs(issue_id: str) -> List[Dict[str, Any]]:
    db = get_mongo_db()
    docs = list(
        db["complaint_logs"]
        .find({"issue_id": issue_id}, {"_id": 0})
        .sort("created_at", ASCENDING)
    )
    return docs


def check_mongodb_health() -> Dict[str, Any]:
    cfg = _get_mongo_config()
    try:
        db = get_mongo_db()
        db.command("ping")
        cnt = db["complaints"].count_documents({})
        return {"status": "connected", "database": cfg["db_name"], "complaints_count": cnt}
    except Exception as exc:
        logger.error("MongoDB health check failed: %s", exc)
        return {"status": "unavailable", "database": cfg["db_name"]}
