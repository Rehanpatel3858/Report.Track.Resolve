import math

def calculate_priority(category: str, description: str) -> str:
    desc_lower = description.lower()
    
    if "accident" in desc_lower or "danger" in desc_lower or "fire" in desc_lower or "leak" in desc_lower and "major" in desc_lower:
        return "Critical"
    
    if category in ["Water Supply", "Electrical/Street Lighting"] or "blockage" in desc_lower or "large pothole" in desc_lower:
        return "High"
    
    if category in ["Waste Management", "Sanitation", "Road"]:
        return "Medium"
        
    return "Low"

def classify_complaint(description: str) -> dict:
    desc_lower = description.lower()
    
    if "pothole" in desc_lower or "road" in desc_lower:
        return {"category": "Road", "department": "Road Maintenance", "confidence": 92}
    if "garbage" in desc_lower or "waste" in desc_lower or "dump" in desc_lower:
        return {"category": "Waste Management", "department": "Sanitation", "confidence": 88}
    if "water" in desc_lower or "leakage" in desc_lower or "pipe" in desc_lower:
        return {"category": "Water Supply", "department": "Water Supply", "confidence": 95}
    if "light" in desc_lower or "electrical" in desc_lower or "wire" in desc_lower:
        return {"category": "Electrical", "department": "Electrical/Street Lighting", "confidence": 90}
    if "drain" in desc_lower or "sewer" in desc_lower:
        return {"category": "Drainage", "department": "Drainage", "confidence": 85}
        
    return {"category": "Other", "department": "General Services", "confidence": 60}

def get_ai_analysis(description: str) -> dict:
    classification = classify_complaint(description)
    priority = calculate_priority(classification["category"], description)
    return {
        "category": classification["category"],
        "priority": priority,
        "department": classification["department"],
        "confidence": classification["confidence"]
    }
