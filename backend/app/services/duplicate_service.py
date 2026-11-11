import math
import re
from datetime import datetime, timezone
from typing import List, Dict, Optional, Any, Tuple
from app.data.demo_data import get_db
from app.schemas.all_schemas import PublicComplaint
from app.services.gemini_service import verify_duplicate_with_gemini

# Configurable Weights
DEFAULT_WEIGHTS = {
    "location": 0.40,
    "text": 0.35,
    "category": 0.15,
    "time": 0.10
}

DUPLICATE_RADIUS_METERS = 50.0

STOP_WORDS = {
    'a', 'an', 'the', 'is', 'are', 'was', 'were', 'in', 'on', 'at', 'near',
    'this', 'that', 'there', 'of', 'to', 'for', 'with', 'by', 'and', 'or',
    'it', 'has', 'have', 'had', 'been', 'causing', 'issue', 'problem', 'due',
    'some', 'very', 'here', 'my', 'our', 'area', 'location', 'please', 'fix'
}

CIVIC_SYNONYMS = {
    "pothole": ["hole", "holes", "damaged road", "broken road", "road surface", "crater", "potholes"],
    "road": ["street", "highway", "lane", "pathway", "tarmac", "asphalt", "pothole"],
    "garbage": ["waste", "trash", "dump", "refuse", "litter", "filth", "rubbish"],
    "water": ["pipe", "leakage", "leaking", "spill", "pipeline", "overflow"],
    "light": ["lamp", "electrical", "streetlight", "darkness", "pole", "wire"],
    "drain": ["drainage", "sewer", "sewerage", "gutter", "blockage", "overflowing"]
}

def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate geographic distance in meters between two coordinates using Haversine formula."""
    try:
        R = 6371000.0  # Radius of Earth in meters
        phi1 = math.radians(lat1)
        phi2 = math.radians(lat2)
        delta_phi = math.radians(lat2 - lat1)
        delta_lambda = math.radians(lon2 - lon1)

        a = math.sin(delta_phi / 2.0)**2 + math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda / 2.0)**2
        c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))
        return R * c
    except Exception:
        return 999999.0

def calculate_location_score(dist_meters: float) -> float:
    """
    Distance bands:
    0–25m: 1.0 (Very strong location match)
    25–50m: 0.85 (Strong match)
    50–100m: 0.50 (Possible match)
    100m+: 0.0 (Weak/no location match)
    """
    if dist_meters <= 25.0:
        return 1.0
    elif dist_meters <= 50.0:
        return 0.85
    elif dist_meters <= 100.0:
        return 0.50
    else:
        return 0.0

def normalize_text(text: str) -> List[str]:
    """Lowercase, strip punctuation, remove stop words, and tokenize text."""
    if not text:
        return []
    clean_text = re.sub(r'[^\w\s]', ' ', text.lower())
    tokens = clean_text.split()
    filtered = [t for t in tokens if t not in STOP_WORDS and len(t) > 1]
    return filtered

def calculate_text_similarity(text1: str, text2: str) -> float:
    """Calculate text semantic similarity using normalized word tokens, synonyms, and N-gram overlap."""
    tokens1 = normalize_text(text1)
    tokens2 = normalize_text(text2)

    if not tokens1 or not tokens2:
        return 0.0

    # Expand tokens with civic synonym keys
    def expand_tokens(toks):
        expanded = set(toks)
        for t in toks:
            for key, syns in CIVIC_SYNONYMS.items():
                if t == key or t in syns:
                    expanded.add(key)
                    expanded.update(syns)
        return expanded

    set1 = expand_tokens(tokens1)
    set2 = expand_tokens(tokens2)

    intersection = set1.intersection(set2)
    union = set1.union(set2)

    if not union:
        return 0.0

    jaccard = len(intersection) / len(union)

    # Substring containment check for high-confidence civic key phrases
    desc1_clean = re.sub(r'[^\w\s]', ' ', text1.lower())
    desc2_clean = re.sub(r'[^\w\s]', ' ', text2.lower())

    phrase_boost = 0.0
    for key, syns in CIVIC_SYNONYMS.items():
        in1 = any(s in desc1_clean for s in [key] + syns)
        in2 = any(s in desc2_clean for s in [key] + syns)
        if in1 and in2:
            phrase_boost += 0.25

    final_sim = min(1.0, jaccard + phrase_boost)
    return round(final_sim, 3)

def calculate_category_similarity(cat1: Optional[str], cat2: Optional[str]) -> float:
    """Compare complaint categories for duplicate likelihood."""
    if not cat1 or not cat2:
        return 0.5  # Neutral if one is missing

    c1 = cat1.strip().lower()
    c2 = cat2.strip().lower()

    if c1 == c2:
        return 1.0

    # Substring match (e.g. "Road" vs "Road & Transport Department")
    if c1 in c2 or c2 in c1:
        return 0.85

    return 0.0

def calculate_time_relevance(status: str, created_at_str: str, updated_at_str: Optional[str] = None) -> float:
    """
    Active complaints get maximum time score (1.0).
    Resolved complaints decay based on age so new occurrences are not blocked.
    """
    active_statuses = {
        "Awaiting Admin Review", "Under Admin Review", "Assigned",
        "Accepted by Officer", "In Progress", "Work Completed",
        "Awaiting Citizen Verification", "Reopened"
    }

    if status in active_statuses:
        return 1.0

    if status == "Resolved":
        try:
            timestamp = updated_at_str or created_at_str
            dt = datetime.fromisoformat(timestamp.replace('Z', ''))
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            age_days = (datetime.now(timezone.utc) - dt).days

            if age_days < 7:
                return 0.40
            elif age_days < 30:
                return 0.20
            else:
                return 0.05
        except Exception:
            return 0.10

    return 0.50

def detect_duplicate_pipeline(
    description: str,
    category: Optional[str],
    lat: Optional[float],
    lon: Optional[float],
    image_url: Optional[str] = None,
    weights: Dict[str, float] = DEFAULT_WEIGHTS
) -> Dict[str, Any]:
    """
    Multi-signal pipeline for duplicate detection.
    Pre-filters candidates by geographic radius and category, calculates weighted score,
    runs Gemini AI semantic verification for promising candidates (score >= 0.50),
    and assigns decision level (duplicate, possible_duplicate, unique).
    """
    db = get_db()
    best_candidate = None
    highest_total_score = 0.0
    best_distance_meters = None
    best_reason = None

    for complaint in db:
        # Step 1: Location Matching
        dist_meters = 999999.0
        if lat is not None and lon is not None and complaint.location.latitude is not None and complaint.location.longitude is not None:
            dist_meters = haversine_distance(lat, lon, complaint.location.latitude, complaint.location.longitude)
            loc_score = calculate_location_score(dist_meters)
        else:
            # If GPS coordinates missing, rebalance location score to neutral
            dist_meters = None
            loc_score = 0.50

        # Step 2: Category Matching
        comp_cat = complaint.category or complaint.ai_category
        cat_score = calculate_category_similarity(category, comp_cat)

        # Skip candidate early if location > 150m AND categories completely conflict
        if dist_meters is not None and dist_meters > 150.0 and cat_score == 0.0:
            continue

        # Step 3: Text Similarity (Local)
        local_text_sim = calculate_text_similarity(description, complaint.description)

        # Step 4: Time Relevance & Status
        time_score = calculate_time_relevance(complaint.status, complaint.created_at, complaint.updated_at)

        # Initial weighted score before AI
        w_loc = weights.get("location", 0.40)
        w_text = weights.get("text", 0.35)
        w_cat = weights.get("category", 0.15)
        w_time = weights.get("time", 0.10)

        initial_score = (loc_score * w_loc) + (local_text_sim * w_text) + (cat_score * w_cat) + (time_score * w_time)

        final_text_sim = local_text_sim
        ai_reason = None

        # Step 5: Call Gemini AI for semantic verification on promising candidates (score >= 0.50)
        # Note: Skip AI if category is explicitly conflicting (cat_score == 0.0)
        if initial_score >= 0.50 and cat_score > 0.0:
            loc_str1 = f"{lat}, {lon}" if lat and lon else "Location captured"
            loc_str2 = complaint.location.address or f"{complaint.location.latitude}, {complaint.location.longitude}"

            gemini_res = verify_duplicate_with_gemini(
                new_description=description,
                existing_description=complaint.description,
                new_category=category or "General",
                existing_category=comp_cat or "General",
                new_location=loc_str1,
                existing_location=loc_str2
            )

            if gemini_res:
                ai_sim = gemini_res.get("similarity", 0.0)
                ai_same = gemini_res.get("same_issue", False)
                ai_reason = gemini_res.get("reason")

                if ai_same and ai_sim > final_text_sim:
                    final_text_sim = ai_sim
                elif not ai_same and ai_sim < final_text_sim:
                    final_text_sim = ai_sim

        # Recalculate score with final text similarity
        total_score = (loc_score * w_loc) + (final_text_sim * w_text) + (cat_score * w_cat) + (time_score * w_time)
        
        # Enforce Resolved Complaint Decay Rule:
        # If existing complaint is resolved, decay the total score by the time relevance factor
        if complaint.status == "Resolved":
            total_score = total_score * time_score

        # Enforce Category Conflict Rule:
        # If categories are explicitly different (cat_score == 0.0), cap max total score to 0.45 (Unique)
        if cat_score == 0.0:
            total_score = min(total_score, 0.45)

        # Enforce Location Distance Boundary Rule:
        # If physical location distance > 100m (loc_score == 0.0), cap max total score to 0.55 (Unique)
        if dist_meters is not None and dist_meters > 100.0:
            total_score = min(total_score, 0.55)

        total_score = round(total_score, 2)




        if total_score > highest_total_score:
            highest_total_score = total_score
            best_candidate = complaint
            best_distance_meters = round(dist_meters, 1) if dist_meters is not None else None
            
            # Construct human readable reason
            if ai_reason:
                best_reason = ai_reason
            else:
                dist_info = f"{int(dist_meters)}m away" if dist_meters is not None else "same area"
                best_reason = f"Similar issue reported ({dist_info}) in category '{comp_cat}'."

    # Decision Levels
    if highest_total_score >= 0.80 and best_candidate:
        result_type = "duplicate"
    elif highest_total_score >= 0.60 and best_candidate:
        result_type = "possible_duplicate"
    else:
        result_type = "unique"
        best_candidate = None

    matched_public = None
    if best_candidate:
        matched_public = PublicComplaint(
            id=best_candidate.id,
            description=best_candidate.description,
            category=best_candidate.category or best_candidate.ai_category,
            priority=best_candidate.priority or best_candidate.ai_priority,
            location=best_candidate.location,
            status=best_candidate.status,
            progress=best_candidate.progress,
            department_id=best_candidate.department_id,
            department_name=best_candidate.department_name or best_candidate.ai_department,
            created_at=best_candidate.created_at,
            expected_resolution=best_candidate.expected_resolution,
            support_count=best_candidate.support_count,
            image_url=best_candidate.image_url,
            before_image=best_candidate.before_image,
            after_image=best_candidate.after_image,
            officer_remark=best_candidate.officer_remark,
            duplicate_status=best_candidate.duplicate_status,
            matched_complaint_id=best_candidate.matched_complaint_id
        )

    return {
        "result": result_type,
        "score": highest_total_score,
        "distance_meters": best_distance_meters,
        "matched_complaint": matched_public.model_dump() if matched_public else None,
        "reason": best_reason
    }

