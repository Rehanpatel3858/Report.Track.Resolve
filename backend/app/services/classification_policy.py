import re
from typing import Dict, Any, Optional, Tuple

OFFICIAL_DEPARTMENTS = [
    {"id": "D1", "name": "Road & Transport Department", "category": "Road"},
    {"id": "D2", "name": "Water Supply Department", "category": "Water Supply"},
    {"id": "D3", "name": "Drainage & Sewerage Department", "category": "Drainage"},
    {"id": "D4", "name": "Waste Management / Sanitation Department", "category": "Waste Management"},
    {"id": "D5", "name": "Electrical / Street Lighting Department", "category": "Electrical"},
    {"id": "D6", "name": "Tree & Environment Department", "category": "Tree & Environment"},
    {"id": "D7", "name": "Public Health Department", "category": "Public Health"},
    {"id": "D8", "name": "Public Infrastructure Department", "category": "Infrastructure"},
    {"id": "D9", "name": "Encroachment & Enforcement Department", "category": "Encroachment"},
    {"id": "D10", "name": "General Services Department", "category": "General"}
]

VALID_DEPARTMENT_NAMES = [d["name"] for d in OFFICIAL_DEPARTMENTS]

def normalize_text(text: str) -> str:
    if not text:
        return ""
    text_lower = text.lower()
    return re.sub(r'\s+', ' ', text_lower).strip()

def determine_civic_priority(text: str, department_name: str) -> Tuple[str, str]:
    """
    Evaluates civic priority according to severity, urgency, public safety risk, duration, and scale.
    Follows official civic priority framework:
    - CRITICAL: immediate threat to life, public safety hazard, live electrical wires, open manholes,
                tree about to collapse on public road, toxic/biohazard waste, sewage flooding homes.
    - HIGH: multi-day water disruption, uncollected garbage accumulation / missed collection for days,
            sewage overflow on road, major potholes / traffic road hazards, dangerous overhanging branches,
            encroachment blocking public thoroughfares, vector disease outbreaks.
    - MEDIUM: localized waste issues, individual streetlight repairs, smaller potholes, routine civic maintenance.
    - LOW: suggestions, information requests, minor aesthetic issues.
    """
    text_norm = normalize_text(text)

    # 1. CRITICAL PRIORITY SIGNALS (Life/extreme safety hazard)
    critical_indicators = [
        r'\baccident\b', r'\bfatal\b', r'\bemergency\b', r'\bdangerous\b', r'\blife\b',
        r'\bcollapse\b', r'\belectrocution\b', r'\blive wire\b', r'\bsparking\b',
        r'\bopen manhole\b', r'\bflooding homes\b', r'\bhospital waste\b', r'\bmedical waste\b',
        r'\btoxic\b', r'\bpoisonous\b',
        # Marathi & Hindi Critical Indicators
        r'खूप धोकादायक', r'धोकादायक', r'अपघात', r'जीव धोक्यात', r'तातडीने', r'तातडीची',
        r'पडण्याच्या स्थितीत', r'तुटून पडली', r'ठिणग्या', r'उघडे मॅनहोल', r'वैद्यकीय कचरा',
        r'सिरिंज', r'केमिकल कचरा', r'डेंग्यू पसरत', r'जीवघेणा', r'घर घुसले', r'घरात पाणी'
    ]
    if any(re.search(pat, text_norm) for pat in critical_indicators):
        return "Critical", "Critical public safety hazard or life-threatening civic risk requiring emergency response."

    # 2. HIGH PRIORITY SIGNALS (Duration, accumulation, major public health/service breakdown)
    high_indicators = [
        # Duration & accumulation
        r'दोन दिवसांपासून', r'तीन दिवसांपासून', r'चार दिवसांपासून', r'गेल्या काही दिवसांपासून',
        r'अनेक दिवस', r'साचला', r'साचले', r'साचली', r'पाइलिंग', r'piling up', r'not collected',
        r'उचलला नाही', r'गाडी अजून आलेली नाही', r'अजून आलेली नाही', r'pickup nahi hua', r'nahi uthavla',
        r'teen din', r'two days', r'three days', r'several days', r'bahut garbage jama',
        # Contamination & stink
        r'दुर्गंधी', r'वास येत', r'stink', r'foul smell', r'stagnant water', r'dengue', r'मच्छर', r'डास',
        # Water disruption & pipeline
        r'पाणी येत नाही', r'पानी नहीं आ रहा', r'no water', r'pipe leak', r'pipeline leak', r'गळती',
        # Sewage & drainage overflow
        r'सांडपाणी रस्त्यावर', r'पाणी तुंबले', r'तुंबला', r'गटार तुंबले', r'sewage overflow', r'blocked drain',
        # Road deep pit & tree hazard
        r'मोठा खड्डा', r'खड्डे', r'deep pit', r'large pothole', r'मोठे झाड', r'फांदी लटकत', r'hanging branch',
        # Encroachment blocking public access
        r'रस्ता अडवला', r'फुटपाथ अडवला', r'blocking footpath', r'blocking road', r'अतिक्रमण'
    ]
    if any(re.search(pat, text_norm) for pat in high_indicators):
        return "High", "Significant civic disruption, collection failure, health hazard, or severe infrastructure issue."

    # Department-based default baseline priorities
    if department_name in ["Road & Transport Department", "Tree & Environment Department", "Public Health Department"]:
        return "High", "Standard priority assessment for public transport and environmental safety."

    # 3. MEDIUM PRIORITY (Standard localized maintenance)
    return "Medium", "Localized civic maintenance issue without immediate threat to public safety."

def run_rule_engine(description: str) -> Optional[Dict[str, Any]]:
    """
    Deterministic rule engine that checks for strong, unambiguous civic domain signals.
    High-priority routing rules prevent misclassifications based on superficial keywords.
    """
    text = normalize_text(description)

    # 1. ENCROACHMENT & ENFORCEMENT (High Priority Override)
    encroachment_patterns = [
        r'\bvendor\b', r'\bvendors\b', r'\bhawker\b', r'\bhawkers\b',
        r'\billegal stall\b', r'\billegal stalls\b', r'\bstalls\b',
        r'\bencroach\b', r'\bencroachment\b', r'\bencroaching\b',
        r'\bunauthorized occupation\b', r'\bunauthorized structure\b', r'\billegal structure\b',
        r'\boccupying\b', r'\boccupy\b', r'\boccupied\b',
        r'\bshopkeepers have extended\b', r'\bextending shop\b', r'\bextended their shops\b',
        r'\bfootpath encroachment\b', r'\broadside encroachment\b', r'\bpublic land occupied\b',
        r'\bblocking footpath\b', r'\bblocking pedestrian\b', r'\bunauthorized hoarding\b',
        r'\billegal parking\b',
        # Multilingual (Devanagari, Hinglish, Roman Marathi)
        r'अतिक्रमण', r'फेरीवाला', r'फेरीवाल्यांनी', r'ठेला', r'ठेले', r'कब्जा', r'हातगाड्या',
        r'feriwala', r'feriwalyanni', r'atikraman', r'thela', r'hatgadi', r'kabja'
    ]
    if any(re.search(pat, text) for pat in encroachment_patterns):
        if "garbage" in text or "dumped waste" in text or "कचरा" in text:
            if not any(k in text for k in ["occupying", "blocking", "footpath", "illegal stall", "structure", "फेरीवाल्यांनी", "अतिक्रमण"]):
                pass
            else:
                prio, prio_reason = determine_civic_priority(text, "Encroachment & Enforcement Department")
                return {
                    "primary_issue": "Public Space Encroachment & Obstruction",
                    "category": "Encroachment",
                    "subcategory": "Street Vendor / Public Space Encroachment",
                    "suggested_department": "Encroachment & Enforcement Department",
                    "department_id": "D9",
                    "priority": prio,
                    "reason": f"Complaint describes unauthorized occupation or encroachment on public road/footpath by vendors, stalls, or structures. {prio_reason}",
                    "confidence": 0.95
                }
        else:
            prio, prio_reason = determine_civic_priority(text, "Encroachment & Enforcement Department")
            return {
                "primary_issue": "Public Space Encroachment & Obstruction",
                "category": "Encroachment",
                "subcategory": "Street Vendor / Public Space Encroachment",
                "suggested_department": "Encroachment & Enforcement Department",
                "department_id": "D9",
                "priority": prio,
                "reason": f"Complaint describes unauthorized occupation or encroachment on public road/footpath by vendors, stalls, or structures. {prio_reason}",
                "confidence": 0.95
            }

    # 2. TREE & ENVIRONMENT (Primary issue is tree/branch even if on road)
    tree_patterns = [
        r'\bfallen tree\b', r'\btree fallen\b', r'\btree has fallen\b',
        r'\btree branch\b', r'\bbranches\b', r'\btree trimming\b', r'\bcut tree\b',
        r'\bdangerous tree\b', r'\bhanging branch\b',
        # Multilingual
        r'झाड', r'झाडाची', r'फांदी', r'पेड़', r'मोठे झाड', r'jhad', r'phandi'
    ]
    if any(re.search(pat, text) for pat in tree_patterns):
        prio, prio_reason = determine_civic_priority(text, "Tree & Environment Department")
        return {
            "primary_issue": "Fallen Tree / Overhanging Tree Hazard",
            "category": "Tree & Environment",
            "subcategory": "Fallen Tree / Branch Removal",
            "suggested_department": "Tree & Environment Department",
            "department_id": "D6",
            "priority": prio,
            "reason": f"The primary problem involves a tree hazard or fallen tree requiring environmental/tree department action. {prio_reason}",
            "confidence": 0.95
        }

    # 3. WASTE MANAGEMENT / SANITATION (Garbage/Trash primary issue even if on road)
    garbage_patterns = [
        r'\bgarbage\b', r'\btrash\b', r'\bwaste\b', r'\blitter\b',
        r'\bdumped\b', r'\brefuse\b', r'\brubbish\b', r'\buncollected garbage\b',
        r'कचरा', r'कचऱ्याची', r'कचरे', r'कचऱ्याचा', r'साचला', r'घाण',
        r'kachra', r'kachre', r'kachryachi', r'kachrachya', r'kachra gadi', r'कचरा गाडी',
        r'उचलला नाही', r'गाडी अजून आलेली नाही'
    ]
    if any(re.search(pat, text) for pat in garbage_patterns):
        prio, prio_reason = determine_civic_priority(text, "Waste Management / Sanitation Department")
        return {
            "primary_issue": "Uncollected Garbage / Waste Accumulation",
            "category": "Waste Management",
            "subcategory": "Garbage Clearance",
            "suggested_department": "Waste Management / Sanitation Department",
            "department_id": "D4",
            "priority": prio,
            "reason": f"Primary complaint concerns accumulated garbage, trash, or uncollected solid waste. {prio_reason}",
            "confidence": 0.95
        }

    # 4. DRAINAGE & SEWERAGE (Evaluated before water supply to correctly route sewage/wastewater/drain blockages)
    drain_patterns = [
        r'\bdrain\b', r'\bdrainage\b', r'\bsewer\b', r'\bsewage\b',
        r'\boverflowing drain\b', r'\bblocked drain\b', r'\bmanhole\b', r'\bsewer line\b',
        # Multilingual (Devanagari, Roman, Hinglish)
        r'नाला', r'नाल्यात', r'नाल्यातून', r'गटार', r'गटारात', r'सांडपाणी',
        r'तुंबला', r'तुंबले', r'तुंबलेली', r'tumbla', r'gatar', r'nala block'
    ]
    if any(re.search(pat, text) for pat in drain_patterns):
        prio, prio_reason = determine_civic_priority(text, "Drainage & Sewerage Department")
        return {
            "primary_issue": "Blocked Drain / Sewage Overflow",
            "category": "Drainage",
            "subcategory": "Sewerage & Drainage Maintenance",
            "suggested_department": "Drainage & Sewerage Department",
            "department_id": "D3",
            "priority": prio,
            "reason": f"Primary issue concerns drainage blockage, overflowing sewage, or manhole hazards. {prio_reason}",
            "confidence": 0.95
        }

    # 5. WATER SUPPLY (Clean municipal water, pipeline leak, supply outage)
    water_patterns = [
        r'\bwater leak\b', r'\bwater leakage\b', r'\bpipeline leak\b', r'\bbroken pipeline\b',
        r'\bwater supply\b', r'\bno water\b', r'\bdirty water\b', r'\btap water\b', r'\bdrinking water\b',
        # Multilingual (Clean/tap water, supply outage, pipe leaks)
        r'पाणी येत नाही', r'पाणी पुरवठा', r'पिण्याचे पाणी', r'पाण्याची पाइपलाइन', r'पाण्याची गळती',
        r'नळाला', r'गळती', r'पानी नहीं', r'nal', r'panyachi'
    ]
    if any(re.search(pat, text) for pat in water_patterns):
        if not any(k in text for k in ["सांडपाणी", "नाला", "नाल्यात", "गटार", "sewage", "sewer", "drain"]):
            prio, prio_reason = determine_civic_priority(text, "Water Supply Department")
            return {
                "primary_issue": "Water Pipeline Leakage / Supply Issue",
                "category": "Water Supply",
                "subcategory": "Pipeline Repair & Supply",
                "suggested_department": "Water Supply Department",
                "department_id": "D2",
                "priority": prio,
                "reason": f"Primary issue concerns municipal water pipeline leakage, contamination, or supply disruption. {prio_reason}",
                "confidence": 0.95
            }

    # 6. ELECTRICAL / STREET LIGHTING
    lighting_patterns = [
        r'\bstreetlight\b', r'\bstreet light\b', r'\blamp\b', r'\bpublic lighting\b',
        r'\belectrical pole\b', r'\blight pole\b', r'\belectric wire\b',
        # Multilingual
        r'स्ट्रीट लाईट', r'विजेचा', r'खांब', r'दिवे', r'दिवा', r'अंधार'
    ]
    if any(re.search(pat, text) for pat in lighting_patterns):
        prio, prio_reason = determine_civic_priority(text, "Electrical / Street Lighting Department")
        return {
            "primary_issue": "Non-functional Streetlight / Electrical Hazard",
            "category": "Electrical",
            "subcategory": "Streetlight & Electrical Repair",
            "suggested_department": "Electrical / Street Lighting Department",
            "department_id": "D5",
            "priority": prio,
            "reason": f"Primary issue concerns street lighting failure or electrical infrastructure. {prio_reason}",
            "confidence": 0.95
        }

    # 7. PUBLIC HEALTH
    health_patterns = [
        r'\bmosquito\b', r'\bmosquitoes\b', r'\bstagnant water\b', r'\bunhygienic\b',
        r'\bepidemic\b', r'\bhealth hazard\b',
        # Multilingual
        r'मच्छर', r'डास', r'डेंग्यू', r'रोगराई', r'dengue'
    ]
    if any(re.search(pat, text) for pat in health_patterns):
        prio, prio_reason = determine_civic_priority(text, "Public Health Department")
        return {
            "primary_issue": "Public Health Hazard / Mosquito Breeding",
            "category": "Public Health",
            "subcategory": "Sanitation & Vector Control",
            "suggested_department": "Public Health Department",
            "department_id": "D7",
            "priority": prio,
            "reason": f"Primary issue concerns public health risk, vector breeding, or unhygienic conditions. {prio_reason}",
            "confidence": 0.95
        }

    # 8. PUBLIC INFRASTRUCTURE
    infra_patterns = [
        r'\bpublic toilet\b', r'\bcommunity toilet\b', r'\bbroken bench\b',
        r'\bpublic bench\b', r'\bcommunity building\b', r'\bbus shelter\b',
        # Multilingual
        r'शौचालय', r'बाकडे', r'बेंच'
    ]
    if any(re.search(pat, text) for pat in infra_patterns):
        prio, prio_reason = determine_civic_priority(text, "Public Infrastructure Department")
        return {
            "primary_issue": "Damaged Public Infrastructure",
            "category": "Infrastructure",
            "subcategory": "Public Facilities Maintenance",
            "suggested_department": "Public Infrastructure Department",
            "department_id": "D8",
            "priority": prio,
            "reason": f"Primary issue concerns municipal public infrastructure damage. {prio_reason}",
            "confidence": 0.92
        }

    # 9. ROAD & TRANSPORT (Road surface damage, potholes)
    road_patterns = [
        r'\bpothole\b', r'\bpotholes\b', r'\broad damage\b', r'\bdamaged road\b',
        r'\broad surface\b', r'\broad crack\b', r'\bbroken divider\b', r'\btraffic sign\b',
        r'\bfootpath tiles\b', r'\bbroken footpath\b',
        # Multilingual
        r'खड्डा', r'खड्डे', r'गड्ढा', r'रस्ता', r'सड़क'
    ]
    if any(re.search(pat, text) for pat in road_patterns):
        prio, prio_reason = determine_civic_priority(text, "Road & Transport Department")
        return {
            "primary_issue": "Pothole / Damaged Road Infrastructure",
            "category": "Road",
            "subcategory": "Pothole & Road Repair",
            "suggested_department": "Road & Transport Department",
            "department_id": "D1",
            "priority": prio,
            "reason": f"Primary issue concerns road surface damage, potholes, or transport infrastructure. {prio_reason}",
            "confidence": 0.95
        }

    return None

def validate_and_resolve_department(
    description: str,
    raw_ai_res: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    Combines rule-based classification policy and Gemini response.
    Performs conflict detection, department taxonomy validation, and guarantees 
    a canonical department name from the official 10 departments list.
    """
    rule_res = run_rule_engine(description)
    
    suggested_dept_name = None
    ai_category = "General"
    ai_subcategory = "Civic Concern"
    ai_priority = "Medium"
    ai_reason = ""
    ai_primary_issue = None
    ai_confidence = 0.88
    conflict_detected = False

    if raw_ai_res:
        suggested_dept_name = raw_ai_res.get("suggested_department_name") or raw_ai_res.get("suggested_department")
        ai_category = raw_ai_res.get("category", "General")
        ai_subcategory = raw_ai_res.get("subcategory", "Civic Issue")
        ai_priority = raw_ai_res.get("priority", "Medium")
        ai_reason = raw_ai_res.get("reason", "")
        ai_primary_issue = raw_ai_res.get("primary_issue")
        ai_confidence = float(raw_ai_res.get("confidence", 0.90))

    # Validate Gemini department against official list
    matched_dept = None
    if suggested_dept_name:
        matched_dept = next((d for d in OFFICIAL_DEPARTMENTS if d["name"].lower() == suggested_dept_name.strip().lower()), None)

    # Conflict Detection & Resolution Policy
    if rule_res and rule_res.get("suggested_department"):
        rule_dept_name = rule_res["suggested_department"]
        # If Gemini returned invalid department OR returned Road & Transport / General when rule strongly indicates Encroachment / Tree / Waste / etc.
        if not matched_dept or (matched_dept["name"] in ["Road & Transport Department", "General Services Department"] and rule_dept_name != matched_dept["name"]):
            conflict_detected = True
            final_dept = next((d for d in OFFICIAL_DEPARTMENTS if d["name"] == rule_dept_name), OFFICIAL_DEPARTMENTS[-1])
            final_category = rule_res["category"]
            final_subcategory = rule_res["subcategory"]
            final_primary_issue = rule_res["primary_issue"]
            final_reason = rule_res["reason"]
            final_priority = rule_res["priority"]
            final_confidence = max(rule_res["confidence"], ai_confidence)
        else:
            final_dept = matched_dept
            final_category = ai_category if ai_category != "General" else matched_dept["category"]
            final_subcategory = ai_subcategory
            final_primary_issue = ai_primary_issue or f"{final_category} issue"
            final_reason = ai_reason or rule_res["reason"]
            final_priority = ai_priority
            final_confidence = ai_confidence
    else:
        if matched_dept:
            final_dept = matched_dept
            final_category = ai_category
            final_subcategory = ai_subcategory
            final_primary_issue = ai_primary_issue or f"{final_category} issue"
            final_reason = ai_reason
            final_priority = ai_priority
            final_confidence = ai_confidence
        else:
            final_dept = OFFICIAL_DEPARTMENTS[-1] # D10 General Services Department
            final_category = "General"
            final_subcategory = "General Civic Concern"
            final_primary_issue = "Unclassified Civic Issue"
            final_reason = "Evaluated by policy fallback. Admin verification recommended."
            final_priority = "Medium"
            final_confidence = 0.70

    return {
        "primary_issue": final_primary_issue,
        "category": final_category,
        "subcategory": final_subcategory,
        "suggested_department_id": final_dept["id"],
        "suggested_department_name": final_dept["name"],
        "priority": final_priority,
        "reason": final_reason,
        "confidence": final_confidence,
        "classification_conflict": conflict_detected
    }
