import os
import json
import urllib.request
from typing import Dict, Any, Optional

def analyze_complaint_with_gemini(description: str, location: str, image_url: Optional[str] = None) -> Dict[str, Any]:
    gemini_key = os.getenv("GEMINI_API_KEY")
    if not gemini_key:
        print("Gemini API key not found. Using fallback.")
        return _fallback_analysis(description)
        
    try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-pro:generateContent?key={gemini_key}"
        
        prompt = f"""
Analyze the following civic complaint:
Description: {description}
Location: {location}
Image provided: {"Yes" if image_url else "No"}

Return a JSON object with EXACTLY the following structure. Do NOT use markdown code blocks, just raw JSON.
{{
    "category": "One of: Road, Water Supply, Drainage, Waste Management, Electrical, Tree & Environment, Public Health, Infrastructure, Encroachment, General",
    "priority": "One of: Low, Medium, High, Critical",
    "suggested_department": "One of: Road & Transport Department, Water Supply Department, Drainage & Sewerage Department, Waste Management / Sanitation Department, Electrical / Street Lighting Department, Tree & Environment Department, Public Health Department, Public Infrastructure Department, Encroachment & Enforcement Department, General Services Department",
    "summary": "A 1-sentence summary of the issue.",
    "reason": "Why this priority was assigned.",
    "confidence": 0.95
}}
"""
        data = {
            "contents": [{"parts": [{"text": prompt}]}]
        }
        
        req = urllib.request.Request(url, data=json.dumps(data).encode('utf-8'), headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=10.0) as response:
            if response.status == 200:
                res_json = json.loads(response.read().decode('utf-8'))
                text = res_json['candidates'][0]['content']['parts'][0]['text']
                
                # Clean up potential markdown formatting from Gemini
                text = text.replace("```json", "").replace("```", "").strip()
                return json.loads(text)
            else:
                print(f"Gemini API returned error: {response.status}")
                
    except Exception as e:
        print(f"Gemini API Error: {e}")
        
    print("Gemini unavailable — using fallback AI/rule-based analysis.")
    return _fallback_analysis(description)

def _fallback_analysis(description: str) -> Dict[str, Any]:
    desc_lower = description.lower()
    
    category = "General"
    dept = "General Services Department"
    priority = "Medium"
    
    if "pothole" in desc_lower or "road" in desc_lower:
        category = "Road"
        dept = "Road & Transport Department"
    elif "water" in desc_lower or "pipe" in desc_lower or "leak" in desc_lower:
        category = "Water Supply"
        dept = "Water Supply Department"
    elif "garbage" in desc_lower or "waste" in desc_lower:
        category = "Waste Management"
        dept = "Waste Management / Sanitation Department"
        
    if "danger" in desc_lower or "urgent" in desc_lower or "critical" in desc_lower:
        priority = "Critical"
        
    return {
        "category": category,
        "priority": priority,
        "suggested_department": dept,
        "summary": description[:50] + "...",
        "reason": "Fallback rule-based analysis.",
        "confidence": 0.70
    }
