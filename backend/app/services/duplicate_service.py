from typing import List, Dict, Optional
from geopy.distance import geodesic
from app.data.demo_data import get_db

def calculate_text_similarity(text1: str, text2: str) -> float:
    try:
        words1 = set(text1.lower().split())
        words2 = set(text2.lower().split())
        if not words1 or not words2:
            return 0.0
        intersection = words1.intersection(words2)
        union = words1.union(words2)
        return len(intersection) / len(union)
    except Exception:
        return 0.0

def calculate_location_similarity(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    try:
        dist = geodesic((lat1, lon1), (lat2, lon2)).meters
        # Assuming complaints within 50 meters are very similar location-wise (score 1.0)
        # Assuming complaints > 1000 meters are totally different location-wise (score 0.0)
        if dist <= 50:
            return 1.0
        elif dist >= 1000:
            return 0.0
        else:
            return 1.0 - ((dist - 50) / 950)
    except Exception:
        return 0.0

def detect_duplicate(description: str, category: str, lat: Optional[float], lon: Optional[float]) -> Optional[Dict]:
    db = get_db()
    best_match = None
    highest_score = 0
    
    for complaint in db:
        if complaint.status == "Resolved":
            continue
            
        score = 0
        text_sim = calculate_text_similarity(description, complaint.description)
        score += text_sim * 0.5  # 50% weight to text
        
        if complaint.category == category:
            score += 0.2  # 20% weight to category match
            
        if lat and lon and complaint.location.latitude and complaint.location.longitude:
            loc_sim = calculate_location_similarity(lat, lon, complaint.location.latitude, complaint.location.longitude)
            score += loc_sim * 0.3  # 30% weight to location
        else:
            # Rebalance if no location available
            score = (score / 0.7)
            
        if score > highest_score and score > 0.65: # Threshold
            highest_score = score
            best_match = complaint
            
    if best_match:
        return {
            "duplicate": best_match,
            "similarity_score": int(highest_score * 100)
        }
        
    return None
