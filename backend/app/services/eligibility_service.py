"""
Complaint Eligibility Checker Service for CivicResolve.
Evaluates preliminary citizen observations against applicable municipal rules,
suggests required photographic/location evidence, and prepares draft complaints.
Maintains non-blocking advisory policy (never automatically blocks complaints).
"""

from typing import Dict, Any, List
from app.schemas.all_schemas import EligibilityCheckRequest, EligibilityCheckResponse

# Diagnostic questionnaire schemas for all 7 civic departments
DEPARTMENT_DIAGNOSTICS = {
    "HELP-ADV": {
        "title": "Advertisement & Hoardings Assessment",
        "description": "Check if an advertising hoarding, banner, or sky sign may violate municipal advertising policies.",
        "questions": [
            {
                "id": "location_type",
                "label": "Where is the hoarding or advertisement banner located?",
                "options": [
                    {"value": "public_road", "label": "Public Road / Traffic Island / Footpath"},
                    {"value": "railway_station", "label": "Within 150m of Railway Station or Junction"},
                    {"value": "private_building", "label": "Private Building Terrace / Compound Wall"},
                    {"value": "tree_lightpole", "label": "Nailed to Tree / Tied to Electric Pole"}
                ]
            },
            {
                "id": "permit_info",
                "label": "Is there visible municipal permission information on the structure?",
                "options": [
                    {"value": "none", "label": "No license number, sticker, or QR code visible"},
                    {"value": "expired", "label": "Validity date displayed has expired"},
                    {"value": "visible_valid", "label": "Active municipal license plate & QR code visible"},
                    {"value": "unsure", "label": "Not sure / cannot see clearly from ground"}
                ]
            },
            {
                "id": "safety_hazard",
                "label": "Does the hoarding exhibit physical or structural hazards?",
                "options": [
                    {"value": "tilting_loose", "label": "Tilting, rusted frame, or torn banner hanging over traffic"},
                    {"value": "blocks_traffic_signal", "label": "Obstructs traffic signal, driver visibility, or pedestrian path"},
                    {"value": "structurally_intact", "label": "Appears firmly bolted without visible danger"},
                    {"value": "unsure", "label": "Uncertain about structural condition"}
                ]
            }
        ]
    },
    "HELP-WATER": {
        "title": "Water Supply Issue Assessment",
        "description": "Determine the nature of water supply disruption, pipeline leakage, or contamination.",
        "questions": [
            {
                "id": "issue_nature",
                "label": "What is the primary nature of the water problem?",
                "options": [
                    {"value": "main_leak", "label": "Water bursting/leaking from main street distribution pipe"},
                    {"value": "contamination", "label": "Tap water is discolored, foul-smelling, or contaminated"},
                    {"value": "no_supply", "label": "Total water cut for more than 48 hours without prior notice"},
                    {"value": "illegal_booster", "label": "Neighbor installed suction booster pump directly on main line"}
                ]
            },
            {
                "id": "affected_scope",
                "label": "Who is affected by this water issue?",
                "options": [
                    {"value": "entire_street", "label": "Entire street / neighborhood locality"},
                    {"value": "entire_building", "label": "Entire residential building / housing society"},
                    {"value": "single_flat", "label": "Only my individual internal apartment tap"}
                ]
            }
        ]
    },
    "HELP-DRAIN": {
        "title": "Drainage & Sewerage Assessment",
        "description": "Evaluate sewage overflow, open manholes, or stormwater drain blockage.",
        "questions": [
            {
                "id": "drain_issue",
                "label": "What type of drainage hazard are you reporting?",
                "options": [
                    {"value": "open_manhole", "label": "Open / missing manhole cover on public thoroughfare (Emergency Hazard)"},
                    {"value": "sewage_overflow", "label": "Sewage water overflowing from chamber onto public road"},
                    {"value": "nalla_choked", "label": "Stormwater nallah blocked with debris, causing waterlogging"},
                    {"value": "broken_pipeline", "label": "Underground sewer pipe collapsed or leaking foul effluent"}
                ]
            },
            {
                "id": "pedestrian_risk",
                "label": "Is the issue creating an immediate pedestrian or traffic hazard?",
                "options": [
                    {"value": "high_accident_risk", "label": "Yes: open hole or deep water creating severe accident risk"},
                    {"value": "foul_odor", "label": "No direct accident risk, but severe foul smell and mosquito breeding"}
                ]
            }
        ]
    },
    "HELP-SWM": {
        "title": "Solid Waste & Sanitation Assessment",
        "description": "Examine garbage accumulation, illegal dumping, or non-collection.",
        "questions": [
            {
                "id": "waste_type",
                "label": "What is the nature of the solid waste issue?",
                "options": [
                    {"value": "open_dumping", "label": "Chronic open garbage dumping on public pavement or vacant plot"},
                    {"value": "burning", "label": "Open burning of garbage, plastics, or garden leaves"},
                    {"value": "commercial_debris", "label": "Dumping of heavy construction demolition debris (malba)"},
                    {"value": "no_collection", "label": "Municipal collection vehicle has missed pickup for several days"}
                ]
            },
            {
                "id": "duration",
                "label": "How long has this waste accumulated?",
                "options": [
                    {"value": "few_days", "label": "2 to 3 days"},
                    {"value": "over_week", "label": "More than 7 days / chronic hotspot"},
                    {"value": "fresh", "label": "Dumped recently within last 24 hours"}
                ]
            }
        ]
    },
    "HELP-TREE": {
        "title": "Tree & Environment Assessment",
        "description": "Assess unauthorized tree felling, dangerous leaning trees, or environmental pollution.",
        "questions": [
            {
                "id": "tree_issue",
                "label": "What is the tree or environmental situation?",
                "options": [
                    {"value": "illegal_felling", "label": "Active cutting or felling of a tree without visible Tree Authority permit"},
                    {"value": "dangerous_collapse", "label": "Tree or large branch in imminent danger of collapsing on road/cables"},
                    {"value": "overhanging_cables", "label": "Branches entangled with electrical power cables causing sparks"},
                    {"value": "air_noise_pollution", "label": "Industrial smoke, chemical odor, or loudspeaker noise violation"}
                ]
            },
            {
                "id": "location",
                "label": "Where is the tree or source located?",
                "options": [
                    {"value": "public_roadside", "label": "Public roadside / municipal footpath"},
                    {"value": "private_society", "label": "Inside private residential society compound"},
                    {"value": "vacant_forest", "label": "Government land / mangrove zone"}
                ]
            }
        ]
    },
    "HELP-ROADS": {
        "title": "Roads & Public Works Assessment",
        "description": "Report dangerous potholes, broken footpaths, or non-functioning streetlights.",
        "questions": [
            {
                "id": "infra_issue",
                "label": "What infrastructure defect have you observed?",
                "options": [
                    {"value": "deep_pothole", "label": "Deep pothole causing risk of two-wheeler skid / traffic hazard"},
                    {"value": "damaged_footpath", "label": "Broken paver blocks / missing slab on pedestrian footpath"},
                    {"value": "unauthorized_trench", "label": "Unreinstated road trench dug by utility contractor"},
                    {"value": "dark_streetlights", "label": "Entire stretch of streetlights not functioning at night"}
                ]
            }
        ]
    },
    "HELP-ENC": {
        "title": "Encroachment & Non-Hawking Zone Assessment",
        "description": "Check if an unauthorized stall, shop extension, or hawker violates municipal right-of-way.",
        "questions": [
            {
                "id": "encroach_type",
                "label": "What type of encroachment is present?",
                "options": [
                    {"value": "railway_station_hawker", "label": "Hawker / vendor operating within 150m of railway station / hospital"},
                    {"value": "shop_extension", "label": "Permanent shop extension (concrete ramp/shed) built over footpath"},
                    {"value": "roadside_kiosk", "label": "Unauthorized wooden/tin kiosk erected on public road"},
                    {"value": "abandoned_vehicle", "label": "Abandoned scrap vehicle left stationary blocking public space"}
                ]
            },
            {
                "id": "obstruction_level",
                "label": "Does this encroachment force pedestrians onto the motor vehicular road?",
                "options": [
                    {"value": "total_block", "label": "Yes: footpath completely blocked, pedestrians forced into traffic"},
                    {"value": "partial_block", "label": "Partial bottleneck during peak morning/evening hours"}
                ]
            }
        ]
    }
}

def evaluate_eligibility(department_id: str, answers: Dict[str, Any]) -> EligibilityCheckResponse:
    """Evaluates answers and generates preliminary evidence requirements and draft description."""
    dept_id = department_id.upper()
    
    # 1. ADVERTISEMENT & HOARDINGS
    if dept_id == "HELP-ADV":
        loc = answers.get("location_type", "")
        permit = answers.get("permit_info", "")
        hazard = answers.get("safety_hazard", "")

        is_high_risk = (loc in ["public_road", "railway_station", "tree_lightpole"]) or (permit in ["none", "expired"]) or (hazard in ["tilting_loose", "blocks_traffic_signal"])
        
        issue = "Suspected Unauthorized Hoarding on Public Thoroughfare" if (loc in ["public_road", "railway_station"]) else "Suspected Unpermitted Commercial Advertisement Structure"
        if hazard == "tilting_loose":
            issue += " with Critical Structural Collapse Risk"

        rules = [
            "Maharashtra State Advertisement Policy Notification 09.05.2022 (Permissible sizes and mandatory municipal license plate).",
            "Section 244 & 245 of Maharashtra Municipal Corporations (MMC) Act (Prohibition of unauthorized sky signs and hoarding displays).",
            "MBMC Hoarding Regulations (Mandatory display of official QR code and expiry date visible from ground)."
        ]

        evidence = [
            "Clear wide-angle photograph of the hoarding showing its location relative to the road or junction.",
            "Close-up photo of the bottom structure showing the absence of an official municipal permit / QR code.",
            "Exact street address and landmark where the hoarding is erected."
        ]

        next_steps = [
            "Submit the grievance via CivicResolve for on-site verification by the MBMC Advertisement Department.",
            "Municipal inspection squad will check the hoarding registration database against GPS coordinates.",
            "If unauthorized, the municipal enforcement squad will issue a seizure notice under Section 244."
        ]

        draft_desc = f"Reporting suspected unauthorized advertisement hoarding located at {loc.replace('_', ' ')}. Visible permit info: {permit.replace('_', ' ')}. Physical condition: {hazard.replace('_', ' ')}. Requesting municipal inspection and permit validity audit."

        return EligibilityCheckResponse(
            departmentId=dept_id,
            identifiedIssue=issue,
            applicableRules=rules,
            requiredEvidence=evidence,
            suggestedNextSteps=next_steps,
            suggestedCategory="Advertisement & Hoardings",
            draftDescription=draft_desc,
            disclaimer="This eligibility assessment is for citizen guidance. The Municipal Corporation will conduct an official on-site inspection to verify license legitimacy."
        )

    # 2. WATER SUPPLY
    elif dept_id == "HELP-WATER":
        issue_nature = answers.get("issue_nature", "")
        scope = answers.get("affected_scope", "")

        issue = "Major Municipal Feeder Pipeline Leakage" if issue_nature == "main_leak" else "Drinking Water Quality / Contamination Concern"
        if issue_nature == "illegal_booster":
            issue = "Unauthorized Direct Suction Booster Pump Violation"

        rules = [
            "MBMC Water Distribution Vigilance Squad Directives (Prohibition of direct suction pumps on distribution mains).",
            "Standard Operating Procedure for Feeder Main Pipeline Maintenance and Rapid Leakage Containment."
        ]
        evidence = [
            "Photo or short video showing water gushing/ponding on the street or discolored tap water in a clear container.",
            "Exact street location or nearest building number experiencing supply disruption."
        ]
        next_steps = [
            "Log the complaint to alert the Water Supply Department's emergency response squad.",
            "In case of main pipeline rupture, the valve controller will isolate the sector for rapid welding."
        ]
        draft_desc = f"Water supply issue ({issue_nature.replace('_', ' ')}) affecting {scope.replace('_', ' ')}. Urgent municipal intervention required to prevent wastage and contamination."

        return EligibilityCheckResponse(
            departmentId=dept_id,
            identifiedIssue=issue,
            applicableRules=rules,
            requiredEvidence=evidence,
            suggestedNextSteps=next_steps,
            suggestedCategory="Water Supply",
            draftDescription=draft_desc,
            disclaimer="Internal building plumbing issues are the responsibility of the housing society. Municipal lines outside the compound are handled by MBMC."
        )

    # 3. DRAINAGE & SEWERAGE
    elif dept_id == "HELP-DRAIN":
        drain_issue = answers.get("drain_issue", "")
        risk = answers.get("pedestrian_risk", "")

        issue = "Emergency: Open / Missing Manhole on Public Thoroughfare" if drain_issue == "open_manhole" else "Public Sewage Overflow and Drainage Blockage"
        rules = [
            "MBMC Public Safety Directives on Open Manholes (Mandatory replacement of missing cover within 4-6 hours).",
            "Pre-Monsoon Stormwater Drainage and Nallah Cleaning Safety Specifications."
        ]
        evidence = [
            "Photo showing the open hole or sewage overflowing across the road.",
            "Prominent landmark (shop name, electric pole number, intersection) for quick squad dispatch."
        ]
        next_steps = [
            "Emergency grievance routing prioritized with Critical SLA for immediate barricading and manhole covering."
        ]
        draft_desc = f"Urgent drainage hazard reported: {drain_issue.replace('_', ' ')}. Pedestrian risk status: {risk.replace('_', ' ')}. Requires immediate covering/desilting."

        return EligibilityCheckResponse(
            departmentId=dept_id,
            identifiedIssue=issue,
            applicableRules=rules,
            requiredEvidence=evidence,
            suggestedNextSteps=next_steps,
            suggestedCategory="Drainage & Sewerage",
            draftDescription=draft_desc,
            disclaimer="Open manholes on public streets are treated with emergency priority."
        )

    # 4. SOLID WASTE MANAGEMENT
    elif dept_id == "HELP-SWM":
        waste_type = answers.get("waste_type", "")
        dur = answers.get("duration", "")

        issue = "Illegal Public Dumping and Chronic Waste Accumulation" if waste_type == "open_dumping" else "Violation of Solid Waste Management Rules 2016"
        rules = [
            "Solid Waste Management Rules, 2016 (MoEFCC Official Gazette Notification).",
            "MBMC Swachh Bharat Mission 2.0 Operational Sanitation and Spot-Fine Bylaws."
        ]
        evidence = [
            "Photograph of the garbage heap or burning waste showing its approximate volume and surrounding area.",
            "Timestamped location."
        ]
        next_steps = [
            "CivicResolve will dispatch the complaint to the Ward Sanitation Inspector for compactor vehicle clearing."
        ]
        draft_desc = f"Solid waste violation: {waste_type.replace('_', ' ')} accumulating for {dur.replace('_', ' ')}. Requesting immediate clearing and spot surveillance."

        return EligibilityCheckResponse(
            departmentId=dept_id,
            identifiedIssue=issue,
            applicableRules=rules,
            requiredEvidence=evidence,
            suggestedNextSteps=next_steps,
            suggestedCategory="Solid Waste Management",
            draftDescription=draft_desc,
            disclaimer="Bulk generators (hotels, commercial complexes) must segregate at source under SWM Rules 2016."
        )

    # 5. TREES & ENVIRONMENT
    elif dept_id == "HELP-TREE":
        tree_issue = answers.get("tree_issue", "")
        loc = answers.get("location", "")

        issue = "Suspected Unauthorized Tree Felling in Progress" if tree_issue == "illegal_felling" else "Dangerous Tree Hazard Requiring Regulated Pruning"
        rules = [
            "The Maharashtra (Urban Areas) Protection and Preservation of Trees Act, 1975 (Section 8: Prior sanction mandatory).",
            "MBMC Tree Authority Guidelines on Dangerous Tree Trimming."
        ]
        evidence = [
            "Photograph showing the tree, cut trunk, or dangerous leaning angle over road/property.",
            "Exact location and whether workers are actively cutting without an official Tree Authority permit copy."
        ]
        next_steps = [
            "Grievance forwarded to the Municipal Tree Officer and Garden Department for site inspection."
        ]
        draft_desc = f"Tree and environment issue: {tree_issue.replace('_', ' ')} located at {loc.replace('_', ' ')}. Requesting Tree Officer verification under the Tree Act 1975."

        return EligibilityCheckResponse(
            departmentId=dept_id,
            identifiedIssue=issue,
            applicableRules=rules,
            requiredEvidence=evidence,
            suggestedNextSteps=next_steps,
            suggestedCategory="Trees & Environment",
            draftDescription=draft_desc,
            disclaimer="Even in private compounds, tree felling without Tree Authority approval is punishable under the Maharashtra Tree Act."
        )

    # 6. ROADS & PUBLIC WORKS
    elif dept_id == "HELP-ROADS":
        infra_issue = answers.get("infra_issue", "")
        issue = "Dangerous Pothole / Road Surface Damage" if infra_issue == "deep_pothole" else "Public Pedestrian Footpath Infrastructure Defect"
        rules = [
            "PWD Civil Infrastructure Code & Schedule of Rates.",
            "Standard Specifications for Pothole Filling, Trench Reinstatement & Road Safety."
        ]
        evidence = [
            "Photo showing the pothole depth or damaged pavement relative to the lane.",
            "Street name and landmark."
        ]
        next_steps = [
            "PWD Ward Junior Engineer will schedule asphalt cold/hot-mix patching."
        ]
        draft_desc = f"Road and public works defect: {infra_issue.replace('_', ' ')}. Requires civil repair and restoration by PWD."

        return EligibilityCheckResponse(
            departmentId=dept_id,
            identifiedIssue=issue,
            applicableRules=rules,
            requiredEvidence=evidence,
            suggestedNextSteps=next_steps,
            suggestedCategory="Roads & Public Works",
            draftDescription=draft_desc,
            disclaimer="Utility trenches must be reinstated within designated hours by the contractor."
        )

    # 7. ENCROACHMENT & UNAUTHORIZED CONSTRUCTION
    else:
        enc_type = answers.get("encroach_type", "")
        obs = answers.get("obstruction_level", "")

        issue = "Hawker Violation in Designated 150m Non-Vending Zone" if enc_type == "railway_station_hawker" else "Unauthorized Footpath Encroachment and Pedestrian Obstruction"
        rules = [
            "MBMC Non-Hawking Zones Order near Railway Stations and Public Junctions.",
            "Section 260/478 of MMC Act regarding removal of unauthorized stalls and public encroachments."
        ]
        evidence = [
            "Photo showing the encroaching stall/hawker and pedestrian right-of-way obstruction.",
            "Landmark (station exit gate, hospital entrance, or street crossing)."
        ]
        next_steps = [
            "Encroachment squad will deploy anti-encroachment vehicle and issue clearance notices."
        ]
        draft_desc = f"Public space encroachment: {enc_type.replace('_', ' ')}. Obstruction level: {obs.replace('_', ' ')}. Requesting right-of-way enforcement."

        return EligibilityCheckResponse(
            departmentId="HELP-ENC",
            identifiedIssue=issue,
            applicableRules=rules,
            requiredEvidence=evidence,
            suggestedNextSteps=next_steps,
            suggestedCategory="Encroachment & Unauthorized Construction",
            draftDescription=draft_desc,
            disclaimer="Pedestrian footpaths must remain accessible for public movement."
        )

