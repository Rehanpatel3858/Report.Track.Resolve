"""
Help Centre Data Store & Authentic Municipal Rules Repository for CivicResolve.
All official URLs and document references point to genuine government repositories:
- Mira Bhayandar Municipal Corporation (MBMC - mbmc.gov.in)
- Ministry of Environment, Forest and Climate Change (MoEFCC - moef.gov.in)
- Government of Maharashtra Law & Judiciary Department (lj.maharashtra.gov.in)
Includes RAG vector store chunks, AI summaries, permissions/restrictions, and eligibility diagnostics.
"""

from typing import List, Optional, Dict, Any
from datetime import datetime, timezone
import copy
from app.schemas.all_schemas import HelpDepartment, HelpDocument, HelpFAQ, DocumentChunk

# ----------------- 1. DEPARTMENTS DIRECTORY -----------------

help_departments_db: List[HelpDepartment] = [
    HelpDepartment(
        id="HELP-ADV",
        name="Advertisement & Hoardings",
        name_mr="जाहिरात आणि होर्डिंग्ज विभाग",
        name_hi="विज्ञापन एवं होर्डिंग्स विभाग",
        code="ADV",
        icon="📢",
        description="Official regulations governing public hoardings, commercial banners, sky signs, political displays, structural stability, and mandatory municipal licensing.",
        description_mr="सार्वजनिक होर्डिंग्ज, व्यावसायिक बॅनर, स्काय साईन्स, राजकीय जाहिराती, स्ट्रक्चरल सुरक्षितता आणि आवश्यक महापालिका परवान्यांचे नियम.",
        description_hi="सार्वजनिक होर्डिंग्स, व्यावसायिक बैनर, स्काई साइन, राजनीतिक विज्ञापन, संरचनात्मक सुरक्षा और अनिवार्य नगर निगम लाइसेंस संबंधी नियम।",
        officialWebsiteUrl="https://www.mbmc.gov.in/en/mbmc/advertisement",
        topics=[
            "Unauthorized hoardings",
            "Promotional banners and posters",
            "Political advertisements",
            "Shop signboards",
            "Sky signs",
            "Hoarding permissions and renewals",
            "Expired advertisement permissions",
            "Hoarding safety and location restrictions"
        ],
        topics_mr=[
            "अनधिकृत होर्डिंग्ज व फलक",
            "जाहिरात बॅनर आणि पोस्टर्स",
            "राजकीय जाहिराती व बॅनर्स",
            "दुकानांचे नामफलक",
            "स्काय साईन्स",
            "होर्डिंग परवानगी आणि नूतनीकरण",
            "मुदत संपलेली जाहिरात परवानगी",
            "होर्डिंग स्ट्रक्चरल सुरक्षा आणि जागा बंधने"
        ],
        topics_hi=[
            "अनधिकृत होर्डिंग्स व बैनर",
            "प्रचार बैनर और पोस्टर",
            "राजनीतिक विज्ञापन",
            "दुकानों के साइनबोर्ड",
            "स्काई साइन",
            "होर्डिंग अनुमति एवं नवीनीकरण",
            "समाप्त हो चुकी विज्ञापन अनुमति",
            "संरचनात्मक सुरक्षा एवं स्थान प्रतिबंध"
        ],
        aiSummary="Regulates all commercial billboards, political posters, building terrace hoardings, and banners across municipal limits to ensure public safety, prevent traffic hazards, and stop unpermitted sky signs.",
        aiSummary_mr="सार्वजनिक सुरक्षितता राखण्यासाठी आणि रहदारीस अडथळा होऊ नये म्हणून महापालिका क्षेत्रातील सर्व व्यावसायिक होर्डिंग्स, बॅनर आणि राजकीय फलकांचे नियंत्रण व परवाने नियमन केले जाते.",
        aiSummary_hi="सार्वजनिक सुरक्षा बनाए रखने और यातायात बाधाओं को रोकने के लिए नगर निगम सीमा में सभी व्यावसायिक होर्डिंग्स, बैनर और राजनीतिक विज्ञापनों का विनियमन किया जाता है।",
        importantRegulations=[
            "Mandatory display of Municipal License Number, validity duration, and scannable QR Code on every hoarding.",
            "Structural Stability Certificate certified by an empaneled structural engineer renewed every year.",
            "Strict prohibition of hoardings within 25 meters of traffic intersections, roundabouts, and pedestrian crossings.",
            "Erection of promotional banners on electric poles, street dividers, or trees without prior written sanction is strictly punishable under Section 244 of MMC Act."
        ],
        permissions=[
            "Commercial hoardings erected in designated municipal zones with approved tender sanction and fee receipt.",
            "Shop signboards within permitted fascia dimensions directly attached to licensed commercial establishments."
        ],
        restrictions=[
            "No political banners or congratulatory posters on public roads without prior temporary municipal permission.",
            "No bright or flickering digital LED billboards that dazzle drivers or cause road traffic blind spots.",
            "No hoardings on footpaths that obstruct the pedestrian right-of-way."
        ],
        citizenResponsibilities=[
            "Check for the mandatory municipal QR code or permit plate before booking commercial advertising space.",
            "Report rusted, tilting, or dangerously hanging hoarding frames immediately before stormy weather."
        ],
        commonViolations=[
            "Hoarding with expired municipal license duration continuing to display advertisements.",
            "Illegal temporary birthday/political flex banners tied to roadside streetlights or trees.",
            "Oversized rooftop structures exceeding sanctioned building terrace height restrictions."
        ],
        isActive=True,
        order=1
    ),
    HelpDepartment(
        id="HELP-WATER",
        name="Water Supply",
        name_mr="पाणी पुरवठा विभाग",
        name_hi="जल आपूर्ति विभाग",
        code="WATER",
        icon="💧",
        description="Official norms for potable drinking water distribution, authorized pipelines, connection procedures, leak containment, and anti-wastage regulations.",
        description_mr="पिण्याच्या पाण्याचे वितरण, अधिकृत नळ जोडणी, गळती नियंत्रण, जलसंधारण आणि पाणी अपव्यय प्रतिबंधक अधिकृत नियम.",
        description_hi="पेयजल वितरण, अधिकृत नल कनेक्शन, रिसाव नियंत्रण, जल संरक्षण और पानी की बर्बादी रोकथाम संबंधी नियम।",
        officialWebsiteUrl="https://mbmc.gov.in/en/mbmc/water-supply",
        topics=[
            "Water leakage",
            "Water contamination",
            "Irregular water supply",
            "Unauthorized water connections",
            "Water wastage",
            "Water supply infrastructure damage"
        ],
        topics_mr=[
            "पाईपलाईन पाणी गळती",
            "दूषित पाणी पुरवठा",
            "अनियमित पाणी पुरवठा",
            "अनधिकृत / बेकायदेशीर नळ जोडण्या",
            "पिण्याच्या पाण्याचा अपव्यय",
            "पाणी पुरवठा यंत्रणेचे नुकसान"
        ],
        topics_hi=[
            "पाइपलाइन जल रिसाव",
            "दूषित पानी की आपूर्ति",
            "अनियमित जल आपूर्ति",
            "अवैध जल कनेक्शन",
            "पीने के पानी की बर्बादी",
            "जल आपूर्ति अवसंरचना को नुकसान"
        ],
        aiSummary="Governs potable drinking water supply, pipeline upkeep, meter installations, and anti-wastage enforcement. Protects public health by resolving contamination alerts and illegal direct motor pumping.",
        aiSummary_mr="पिण्याच्या पाण्याचे वितरण, मुख्य जलवाहिनी देखभाल, वॉटर मीटर आणि पाणी गळती रोखण्यासाठी मार्गदर्शक नियमावली. दूषित पाणी तक्रारींवर तातडीने उपाययोजना केल्या जातात.",
        aiSummary_hi="पेयजल आपूर्ति, पाइपलाइन रखरखाव, पानी के मीटर और बर्बादी रोकने के नियम। दूषित पानी और अवैध मोटर पंपिंग पर कड़ी कार्रवाई की जाती है।",
        importantRegulations=[
            "Direct installation of suction/booster pumps on municipal main lines is illegal under water supply bylaws.",
            "Burst main feeder pipelines must be isolated and repaired within rapid emergency turnaround times.",
            "Water contamination alerts require immediate water sample testing and pipeline chlorination flushing."
        ],
        permissions=[
            "Authorized residential and commercial water connections sanctioned via official municipal tap application.",
            "Emergency water tanker supply deployment during scheduled canal or dam maintenance shutdowns."
        ],
        restrictions=[
            "No unmetered tapping or bypass connections from municipal transmission pipelines.",
            "No using potable drinking water for washing vehicles or construction curing during declared water deficit periods."
        ],
        citizenResponsibilities=[
            "Ensure building overhead and underground storage tanks are cleaned and certified every 6 months.",
            "Promptly report visible pipe bursts on public roads to prevent millions of liters of potable water loss."
        ],
        commonViolations=[
            "Installing electric booster pumps directly on municipal lines, causing negative suction and contaminating neighbor water.",
            "Commercial car washes utilizing unauthorized municipal potable drinking water taps."
        ],
        isActive=True,
        order=2
    ),
    HelpDepartment(
        id="HELP-DRAIN",
        name="Drainage & Sewerage",
        name_mr="मलनिस्सारण आणि ड्रेनेज विभाग",
        name_hi="जल निकासी एवं सीवरेज विभाग",
        code="DRAIN",
        icon="🚰",
        description="Standards governing underground sewage disposal, storm water nallah maintenance, desilting protocols, manhole covers, and domestic waste discharge.",
        description_mr="भूमिगत गटारे, सांडपाणी निचरा, पावसाळी नाले सफाई, मॅनहोल कव्हर सुरक्षा आणि मलनिस्सारण व्यवस्थापनाचे नियम.",
        description_hi="भूमिगत सीवरेज, जल निकासी, वर्षा नाला सफाई, मैनहोल ढक्कन सुरक्षा और सीवेज प्रबंधन नियम।",
        officialWebsiteUrl="https://mbmc.gov.in/en/mbmc/water-supply",
        topics=[
            "Blocked drainage",
            "Sewage overflow",
            "Open manholes",
            "Illegal sewage discharge",
            "Damaged drainage pipelines",
            "Stormwater drainage obstruction"
        ],
        topics_mr=[
            "तुंबलेली गटारे आणि ड्रेनेज",
            "सांडपाण्याचा रस्त्यावर निचरा",
            "उघडे व तुटलेले मॅनहोल",
            "बेकायदेशीर सांडपाणी सोडणे",
            "खराब झालेली मलनिस्सारण पाईपलाईन",
            "पावसाळी नाल्यांमधील अडथळे"
        ],
        topics_hi=[
            "अवरुद्ध नालियां एवं ड्रेनेज",
            "सड़क पर सीवेज ओवरफ्लो",
            "खुले व टूटे हुए मैनहोल",
            "अवैध सीवेज डिस्चार्ज",
            "क्षतिग्रस्त ड्रेनेज पाइपलाइन",
            "वर्षा नालों में रुकावट"
        ],
        aiSummary="Manages municipal sewer pipelines, stormwater culverts, nallah desilting, and manhole security to prevent urban flooding, fatal open pit accidents, and vector-borne diseases.",
        aiSummary_mr="सांडपाणी निचरा, पावसाळी नाले गाळ काढणे, भूमिगत मलनिस्सारण वाहिन्या आणि उघड्या मॅनहोल्सवर सुरक्षित झाकणे बसवण्याची जबाबदारी हा विभाग पार पाडतो.",
        aiSummary_hi="सीवेज पाइपलाइन, वर्षा नालों की सफाई, और खुले मैनहोल को ढकने का प्रबंधन ताकि जलभराव और दुर्घटनाओं से नागरिकों की सुरक्षा हो सके।",
        importantRegulations=[
            "Missing or damaged manhole covers on public streets must be replaced within 4 to 6 hours as emergency public hazards.",
            "Pre-monsoon desilting of stormwater nallahs must maintain clear waterway depth down to natural bed level.",
            "Untreated industrial effluent or raw septic sewage discharge into natural creeks or open gutters is strictly banned."
        ],
        permissions=[
            "Connecting authorized building domestic sewer lines to the municipal underground network via sanctioned inspection chambers."
        ],
        restrictions=[
            "Dumping construction debris, plastic waste, or solid garbage into open roadside drains or nallahs.",
            "Removal of manhole covers by unauthorized persons during heavy rainfall without municipal barricading."
        ],
        citizenResponsibilities=[
            "Immediately report any missing, broken, or dislodged manhole cover to prevent fatal vehicular/pedestrian accidents.",
            "Prevent restaurant grease or solid household waste from choking public street sewer chambers."
        ],
        commonViolations=[
            "Open manholes left unbarricaded by utility contractors after cable/pipe trenching.",
            "Hotels and roadside eateries dumping cooking fat and solid kitchen waste directly into stormwater gutters."
        ],
        isActive=True,
        order=3
    ),
    HelpDepartment(
        id="HELP-SWM",
        name="Solid Waste Management",
        name_mr="घनकचरा व्यवस्थापन विभाग",
        name_hi="ठोस अपशिष्ट प्रबंधन विभाग",
        code="SWM",
        icon="🧹",
        description="Statutory guidelines under Solid Waste Management Rules 2016, segregation at source, commercial garbage collection, littering bans, and processing plants.",
        description_mr="घनकचरा व्यवस्थापन नियम २०१६, ओला-सुका कचरा वर्गीकरण, संकलन वेळापत्रक, कचरा जाळण्यास बंदी आणि प्रक्रिया प्रकल्प नियम.",
        description_hi="ठोस अपशिष्ट प्रबंधन नियम 2016, कचरा पृथक्करण, समय पर कचरा उठाव, खुले में कचरा जलाने पर प्रतिबंध और प्रसंस्करण संयंत्र नियम।",
        officialWebsiteUrl="https://mbmc.gov.in/en/mbmc/solid-waste",
        topics=[
            "Garbage dumping",
            "Waste accumulation",
            "Irregular garbage collection",
            "Improper waste segregation",
            "Illegal dumping",
            "Public cleanliness",
            "Construction and demolition waste"
        ],
        topics_mr=[
            "कचरा उघड्यावर टाकणे",
            "कचऱ्याचे ढीग साचणे",
            "अनियमित कचरा संकलन गाडी",
            "कचरा वर्गीकरण न करणे",
            "बेकायदेशीर कचरा डम्पिंग",
            "सार्वजनिक स्वच्छता व अस्वच्छता",
            "बांधकाम व राडारोडा (C&D) कचरा"
        ],
        topics_hi=[
            "खुले में कचरा फेंकना",
            "कचरे का ढेर जमा होना",
            "अनियमित कचरा संग्रहण वाहन",
            "गीला-सूखा कचरा अलग न करना",
            "अवैध कचरा डंपिंग",
            "सार्वजनिक स्वच्छता उल्लंघन",
            "निर्माण व विध्वंस (C&D) मलबा"
        ],
        aiSummary="Enforces national Solid Waste Management Rules 2016 across households and commercial units: mandatory source segregation (wet, dry, domestic hazardous), zero open burning, and prompt clearing.",
        aiSummary_mr="केंद्र सरकारच्या घनकचरा व्यवस्थापन नियम २०१६ ची अंमलबजावणी: ओला व सुका कचरा वर्गीकरण, कचरा जाळण्यास सक्त मनाई, घरोघरी संकलन आणि सार्वजनिक अस्वच्छतेवर दंडात्मक कारवाई.",
        aiSummary_hi="ठोस अपशिष्ट प्रबंधन नियम 2016 का क्रियान्वयन: स्रोत पर गीला-सूखा कचरा पृथक्करण, खुले में कचरा जलाने पर पूर्ण रोक, और दैनिक घर-घर कचरा संग्रहण।",
        importantRegulations=[
            "Mandatory 3-stream waste segregation at source: Wet Biodegradable (Green), Dry Recyclable (Blue), and Domestic Hazardous.",
            "Strict prohibition of open burning of garbage, leaves, or plastic waste punishable under National Green Tribunal (NGT) directives.",
            "Bulk waste generators (housing societies with >100 units or commercial entities producing >100kg/day) must process organic wet waste on-site."
        ],
        permissions=[
            "Handing over segregated waste daily to designated municipal sanitation compactors during scheduled ward timings.",
            "Transport of Construction and Demolition (C&D) debris to authorized municipal recycling facilities with prior permit."
        ],
        restrictions=[
            "Throwing garbage bags onto open streets, vacant plots, or waterbodies (spot fines applicable).",
            "Mixing chemical/sanitary hazardous waste with ordinary household wet garbage."
        ],
        citizenResponsibilities=[
            "Hand over segregated garbage to collection workers and avoid open road littering.",
            "Report chronic roadside dumping blackspots so municipal surveillance cameras and squads can be deployed."
        ],
        commonViolations=[
            "Dumping construction debris (malba) roadside at night to evade municipal disposal tipping fees.",
            "Open burning of accumulated dry leaves and plastic wrappers by commercial shops or sweepers."
        ],
        isActive=True,
        order=4
    ),
    HelpDepartment(
        id="HELP-TREE",
        name="Trees & Environment",
        name_mr="झाडे आणि पर्यावरण संवर्धन विभाग",
        name_hi="वृक्ष एवं पर्यावरण संरक्षण विभाग",
        code="TREE",
        icon="🌳",
        description="Legal provisions under the Maharashtra (Urban Areas) Protection & Preservation of Trees Act 1975, tree felling sanctions, air quality policies, and noise limits.",
        description_mr="महाराष्ट्र वृक्ष संरक्षण व संवर्धन कायदा १९७५, वृक्षतोड परवानगी नियम, धोकादायक झाडे छाटणी, ध्वनी व हवा प्रदूषण नियंत्रण मार्गदर्शक तत्त्वे.",
        description_hi="महाराष्ट्र वृक्ष संरक्षण अधिनियम 1975, वृक्ष कटाई अनुमति, खतरनाक पेड़ों की वैज्ञानिक छंटाई, वायु एवं ध्वनि प्रदूषण नियंत्रण दिशानिर्देश।",
        officialWebsiteUrl="https://mbmc.gov.in/en/mbmc/garden-tree-department",
        topics=[
            "Unauthorized tree cutting",
            "Dangerous trees",
            "Tree damage",
            "Air pollution",
            "Water pollution",
            "Noise pollution",
            "Environmental violations"
        ],
        topics_mr=[
            "अनधिकृत / बेकायदेशीर वृक्षतोड",
            "पडण्याच्या स्थितीत असलेली धोकादायक झाडे",
            "झाडांचे नुकसान व छाटणी उल्लंघन",
            "हवा प्रदूषण व धूर",
            "जल प्रदूषण",
            "ध्वनी प्रदूषण (लाऊडस्पीकर नियम)",
            "पर्यावरण नियमांचे उल्लंघन"
        ],
        topics_hi=[
            "अवैध पेड़ कटाई",
            "खतरनाक या गिरने वाले पेड़",
            "पेड़ों को क्षति पहुंचाना",
            "वायु प्रदूषण व धुआं",
            "जल प्रदूषण",
            "ध्वनि प्रदूषण",
            "पर्यावरण नियमों का उल्लंघन"
        ],
        aiSummary="Enforces statutory tree protection under the Maharashtra Tree Act 1975. Felling or heavily pruning any tree without written Tree Authority sanction is a criminal offense punishable by fine and imprisonment.",
        aiSummary_mr="महाराष्ट्र वृक्ष संरक्षण कायदा १९७५ नुसार नागरी भागातील झाडांचे रक्षण. खाजगी आवारातील झाड तोडण्यासाठीही वृक्ष अधिकाऱ्यांची पूर्वपरवानगी घेणे बंधनकारक आहे.",
        aiSummary_hi="महाराष्ट्र वृक्ष संरक्षण अधिनियम 1975 के तहत पेड़ों की रक्षा। बिना वृक्ष अधिकारी की लिखित अनुमति के निजी या सार्वजनिक पेड़ काटना कानूनी अपराध है।",
        importantRegulations=[
            "Section 8 of Maharashtra Tree Act 1975: No tree may be felled or cut without prior written permission of the Municipal Tree Officer.",
            "Compulsory compensatory planting: For every permitted tree felled, 5 new saplings must be planted and geo-tagged.",
            "Dangerous or dead trees leaning over roads or buildings require municipal arborist inspection before certified pruning."
        ],
        permissions=[
            "Scientific pre-monsoon pruning of overgrown branches touching live electric cables conducted by municipal teams.",
            "Regulated tree trimming permitted after formal inspection and issuance of written Tree Authority sanction."
        ],
        restrictions=[
            "No hacking, de-branching, pouring acid/chemicals on roots, or nail-hammering into tree trunks.",
            "No felling of indigenous or heritage trees (aged over 50 years) without state-level preservation committee review."
        ],
        citizenResponsibilities=[
            "Apply via the municipal portal for Tree Officer inspection if a tree inside private society premises is leaning dangerously.",
            "Immediately report unauthorized tree felling underway so enforcement officers can seize woodcutter equipment."
        ],
        commonViolations=[
            "Builders or commercial shopkeepers secretly poisoning or cutting roadside trees to increase building visibility.",
            "Unscientific, drastic hacking of entire tree crowns instead of regulated branch trimming."
        ],
        isActive=True,
        order=5
    ),
    HelpDepartment(
        id="HELP-ROADS",
        name="Roads & Public Works",
        name_mr="रस्ते आणि सार्वजनिक बांधकाम विभाग",
        name_hi="सड़क एवं लोक निर्माण विभाग",
        code="ROADS",
        icon="🛣️",
        description="Engineering standards, PWD guidelines for public thoroughfares, asphalt pothole restoration, pedestrian footpath maintenance, and utility trenching rules.",
        description_mr="सार्वजनिक बांधकाम (PWD) संहिता, रस्ते डांबरीकरण, खड्डे दुरुस्ती नियम, पदपथ देखभाल आणि खोदकाम परवानग्या.",
        description_hi="लोक निर्माण विभाग (PWD) संहिता, सड़क डामरीकरण, गड्ढों की मरम्मत, फुटपाथ रखरखाव और उपयोगिता खुदाई नियम।",
        officialWebsiteUrl="https://mbmc.gov.in/en/mbmc/pwd",
        topics=[
            "Road damage",
            "Potholes",
            "Damaged footpaths",
            "Road obstruction",
            "Unsafe public infrastructure",
            "Damaged streetlights"
        ],
        topics_mr=[
            "खराब झालेले रस्ते व डांबरीकरण",
            "रस्त्यावरील धोकादायक खड्डे",
            "तुटलेले पदपथ (फूटपाथ)",
            "वाहतुकीस अडथळा आणणारे साहित्य",
            "धोकादायक सार्वजनिक पायाभूत सुविधा",
            "बंद किंवा तुटलेले पथदिवे (स्ट्रीटलाईट)"
        ],
        topics_hi=[
            "टूटी सड़कें एवं डामर क्षति",
            "सड़क पर खतरनाक गड्ढे",
            "टूटे हुए फुटपाथ पेवर ब्लॉक",
            "सड़क पर अवरोधक सामग्री",
            "असुरक्षित सार्वजनिक बुनियादी ढांचा",
            "बंद या खराब स्ट्रीट लाइट"
        ],
        aiSummary="Maintains municipal roadways, flyovers, pedestrian walkways, and streetlighting. Mandates rapid pothole filling, strict asphalt defect liability periods, and regulated utility trench reinstatement.",
        aiSummary_mr="सार्वजनिक रस्ते, पदपथ, पूल आणि पथदिव्यांची देखभाल. खड्डे तात्काळ बुजवणे आणि खोदकाम केलेल्या रस्त्यांची पुनर्भरणी वेळेत पूर्ण करण्याचे नियम.",
        aiSummary_hi="सार्वजनिक सड़कों, फुटपाथों और स्ट्रीट लाइटों का रखरखाव। गड्ढों की त्वरित मरम्मत और सड़क खुदाई के बाद निर्धारित समय में पुनर्निर्माण नियम।",
        importantRegulations=[
            "PWD Schedule of Rates: Utility providers (gas, electricity, telecom) must pay trenching deposits and execute reinstatement within 48 hours.",
            "Pothole filling protocols mandate cold/hot-mix mastic asphalt application with proper edge trimming and mechanical compaction.",
            "Streetlight failure along arterial roads must be restored by maintenance contractors within designated SLA hours."
        ],
        permissions=[
            "Sanctioned road digging with valid municipal PWD NOC and traffic police diversion approval."
        ],
        restrictions=[
            "No unauthorized road cutting, trenching, or installing unapproved private speed-breakers without PWD permission.",
            "No leaving construction sand, gravel, or metal sheets dumped unattended on active vehicular lanes."
        ],
        citizenResponsibilities=[
            "Report dangerous deep potholes with clear photos and landmark locations to avoid motorcycle skidding accidents.",
            "Alert authorities if private developers excavate public road shoulders without installing safety barricades."
        ],
        commonViolations=[
            "Contractors abandoning open trenches on roads without refilling or compacting the surface.",
            "Erecting unauthorized iron/concrete speed-breakers that violate Indian Road Congress (IRC) height standards."
        ],
        isActive=True,
        order=6
    ),
    HelpDepartment(
        id="HELP-ENC",
        name="Encroachment & Unauthorized Construction",
        name_mr="अतिक्रमण आणि अनधिकृत बांधकाम विभाग",
        name_hi="अतिक्रमण एवं अनधिकृत निर्माण विभाग",
        code="ENC",
        icon="⚠️",
        description="Enforcement under Maharashtra Municipal Corporations Act for public right-of-way, anti-encroachment drives, hawker non-vending zones, and illegal structures.",
        description_mr="महाराष्ट्र महानगरपालिका अधिनियमांतर्गत सार्वजनिक रस्ते व पदपथ मोकळे ठेवणे, फेरीवाला प्रतिबंधित क्षेत्र आणि अनधिकृत बांधकामांवरील कारवाई.",
        description_hi="महाराष्ट्र नगर निगम अधिनियम के तहत सार्वजनिक सड़कों और फुटपाथों को अतिक्रमण मुक्त रखना, फेरीवाला निषेध क्षेत्र और अवैध निर्माण ध्वस्तीकरण।",
        officialWebsiteUrl="https://mbmc.gov.in/en/mbmc/encrochment",
        topics=[
            "Footpath encroachment",
            "Unauthorized structures",
            "Illegal occupation of public spaces",
            "Roadside encroachment",
            "Unauthorized construction"
        ],
        topics_mr=[
            "पादचारी पदपथावरील अतिक्रमण",
            "अनधिकृत बांधकामे व शेड",
            "सार्वजनिक जागेवर बेकायदेशीर ताबा",
            "रस्त्यावरील हातगाड्या व दुकानांचे अतिक्रमण",
            "परवानगी नसलेले बांधकाम विस्तार"
        ],
        topics_hi=[
            "फुटपाथ पर अवैध कब्जा",
            "अनधिकृत निर्माण एवं शेड",
            "सार्वजनिक भूमि पर अवैध कब्जा",
            "सड़क किनारे ठेले और दुकानों का फैलाव",
            "बिना अनुमति भवन निर्माण विस्तार"
        ],
        aiSummary="Enforces public right-of-way under the MMC Act (Sections 260/478). Prohibits hawking within 150 meters of railway stations and schools, and demolishes unauthorized commercial extensions on footpaths.",
        aiSummary_mr="सार्वजनिक रस्ते व पदपथ नागरिकांना चालण्यासाठी मोकळे ठेवणे. रेल्वे स्थानके व शाळांच्या १५० मीटर परिसरात फेरीवाला बंदी आणि पदपथावरील अनधिकृत शेड निष्कासन करणे.",
        aiSummary_hi="सार्वजनिक सड़कों और फुटपाथों को अतिक्रमण मुक्त रखना। रेलवे स्टेशन व अस्पतालों के 150 मीटर के दायरे में फेरीवालों पर पूर्ण प्रतिबंध और अवैध शेड हटाना।",
        importantRegulations=[
            "High Court & Municipal Directives: Strict 150-meter radius around all railway stations, hospitals, and school gates is a Non-Hawking Zone.",
            "Sections 260 & 478 of MMC Act: Powers to seize unauthorized merchandise, dismantle illegal kiosks, and recover demolition costs.",
            "Footpath encroachment: Commercial shop extensions (concrete steps, display counters, iron grills) over public walkways are illegal."
        ],
        permissions=[
            "Registered street vendors operating strictly within demarcated, officially designated municipal Hawker Plazas."
        ],
        restrictions=[
            "No setting up wooden stalls, tin sheds, or cooking food on public pedestrian footpaths.",
            "No parking abandoned scrap vehicles or commercial storage containers permanently on public roadsides."
        ],
        citizenResponsibilities=[
            "Report commercial establishments that completely block pedestrian sidewalks, forcing pedestrians into hazardous roadway traffic.",
            "Support designated anti-encroachment drives by not encouraging unauthorized stalls in Non-Hawking Zones."
        ],
        commonViolations=[
            "Hawkers completely blocking railway station skywalk stairs and station entry-exit circulating areas.",
            "Automobile garages occupying entire public footpaths and parking customer vehicles on the road."
        ],
        isActive=True,
        order=7
    )
]

# ----------------- 2. DOCUMENTS REPOSITORY -----------------

help_documents_db: List[HelpDocument] = [
    # ADV
    HelpDocument(
        documentId="DOC-ADV-001",
        departmentId="HELP-ADV",
        departmentName="Advertisement & Hoardings",
        title="Maharashtra State Advertisement Policy Notification Dated 09.05.2022",
        title_mr="महाराष्ट्र राज्य जाहिरात धोरण अधिसूचना (दिनांक ०९.०५.२०२२)",
        title_hi="महाराष्ट्र राज्य विज्ञापन नीति अधिसूचना (दिनांक 09.05.2022)",
        description="Comprehensive state policy framework specifying permissible hoarding sizes, structural stability certificate requirements, minimum distances from road intersections, illumination guidelines, and mandatory display of municipal license number.",
        description_mr="होर्डिंगचे अधिकृत आकारमान, स्ट्रक्चरल सुरक्षितता प्रमाणपत्र, रस्त्यांच्या चौकांपासूनचे सुरक्षित अंतर आणि परवाना क्रमांक प्रदर्शित करण्याचे राज्य नियम.",
        description_hi="होर्डिंग का वैध आकार, संरचनात्मक स्थिरता प्रमाण पत्र, सड़क चौराहों से न्यूनतम दूरी और अनिवार्य लाइसेंस नंबर प्रदर्शन के राज्य नियम।",
        category="Policy / Notification",
        officialUrl="https://www.mbmc.gov.in/assets/uploads/file-6858.pdf",
        documentType="PDF",
        language="Bilingual",
        issuingAuthority="Urban Development Department, Government of Maharashtra & MBMC",
        publicationDate="2022-05-09",
        lastVerifiedDate="2026-10-15",
        status="Active",
        verificationStatus="Verified",
        relatedComplaintCategories=["Unauthorized Hoarding", "Promotional Banners", "Political Advertisements", "Sky Signs", "Hoarding Safety"],
        aiSummary="Specifies technical specifications for all commercial hoardings. Mandates display of official permit number, QR code, annual structural stability audits, and prohibits hoardings within 25 meters of traffic junctions.",
        keyRegulations=[
            "Section 3(A): Mandatory display of municipal license plate and validity date visible from ground level.",
            "Section 4(B): Annual structural stability certification by an empaneled engineer.",
            "Section 6: Prohibition of hoardings blocking driver sightlines or traffic signals."
        ],
        restrictions=["No hoardings on traffic islands, medians, or pedestrian footpaths."],
        penalties=["Confiscation of hoarding structure, compounding fines, and criminal filing under MMC Act."],
        chunksCount=4,
        createdAt="2026-09-01T10:00:00Z",
        updatedAt="2026-10-15T12:00:00Z"
    ),
    HelpDocument(
        documentId="DOC-ADV-002",
        departmentId="HELP-ADV",
        departmentName="Advertisement & Hoardings",
        title="Directive on Enforcement Action Against Unauthorized Advertisements & Notice Boards",
        title_mr="अनधिकृत जाहिराती, फलक आणि बॅनर्सवर निष्कासन कारवाईबाबत आदेश",
        title_hi="अनधिकृत विज्ञापनों और होर्डिंग्स पर निष्कासन कार्रवाई आदेश",
        description="Official MBMC order empowering civic squads to remove and confiscate banners, flags, and hoardings erected without prior municipal permission or fee payment under Section 244/245 of MMC Act.",
        description_mr="महापालिकेची पूर्वपरवानगी न घेता लावलेले बॅनर, झेंडे व फलक जप्त करून दंडात्मक कारवाई करण्याचे अधिकृत आदेश.",
        description_hi="बिना पूर्व अनुमति लगाए गए बैनर, पोस्टर व होर्डिंग्स को जब्त करने और जुर्माना लगाने का आधिकारिक आदेश।",
        category="Circular",
        officialUrl="https://www.mbmc.gov.in/assets/uploads/file-6776.pdf",
        documentType="PDF",
        language="Marathi",
        issuingAuthority="Mira Bhayandar Municipal Corporation (Advertisement Dept)",
        publicationDate="2023-08-18",
        lastVerifiedDate="2026-10-20",
        status="Active",
        verificationStatus="Verified",
        relatedComplaintCategories=["Unauthorized Hoarding", "Promotional Banners", "Political Advertisements", "Shop Signboards"],
        aiSummary="Directs municipal enforcement squads to conduct daily ward drives to confiscate unauthorized political and commercial flex banners tied to electric poles, dividers, or footpaths.",
        keyRegulations=["Section 244 MMC Act: Prohibition of erecting banners without municipal fee receipt."],
        restrictions=["No political congratulatory banners across public roads."],
        penalties=["Confiscation of flex material and lodging of police complaints against advertising agency."],
        chunksCount=3,
        createdAt="2026-09-01T10:00:00Z",
        updatedAt="2026-10-20T10:00:00Z"
    ),
    HelpDocument(
        documentId="DOC-ADV-003",
        departmentId="HELP-ADV",
        departmentName="Advertisement & Hoardings",
        title="Directive on Implementation of Hoarding Management Software & Mandatory QR Code Display",
        title_mr="होर्डिंग व्यवस्थापन सॉफ्टवेअर आणि क्युआर कोड (QR Code) अनिवार्यतेबाबत परिपत्रक",
        title_hi="होर्डिंग प्रबंधन सॉफ्टवेयर एवं अनिवार्य क्यूआर कोड प्रदर्शन परिपत्र",
        description="Mandatory requirement for all legally approved hoardings within municipal limits to embed and display an official QR Code. Citizens can scan this QR code on-site to verify validity dates and license boundaries.",
        description_mr="सर्व कायदेशीर होर्डिंग्सवर महापालिकेचा क्युआर कोड लावणे बंधनकारक आहे, ज्याद्वारे नागरिक जागेवरच परवान्याची पडताळणी करू शकतात.",
        description_hi="सभी स्वीकृत होर्डिंग्स पर आधिकारिक क्यूआर कोड लगाना अनिवार्य है, जिससे नागरिक वैधता की पुष्टि कर सकते हैं।",
        category="Guidelines",
        officialUrl="https://www.mbmc.gov.in/assets/uploads/file-6865.pdf",
        documentType="PDF",
        language="English",
        issuingAuthority="Mira Bhayandar Municipal Corporation",
        publicationDate="2023-11-12",
        lastVerifiedDate="2026-10-10",
        status="Active",
        verificationStatus="Verified",
        relatedComplaintCategories=["Hoarding Permissions", "Expired Permissions", "Unauthorized Hoarding"],
        aiSummary="Establishes digital QR code verification on all billboards. If a hoarding lacks an active municipal QR code, it is classified as suspected unauthorized advertising.",
        keyRegulations=["Mandatory 10x10 inch scannable municipal QR code display on bottom left corner of hoarding."],
        restrictions=["Any hoarding without functioning QR code is subject to automatic audit notice."],
        penalties=["Cancellation of advertising agency license upon repeated non-display."],
        chunksCount=2,
        createdAt="2026-09-01T10:00:00Z",
        updatedAt="2026-10-10T11:00:00Z"
    ),
    # WATER
    HelpDocument(
        documentId="DOC-WAT-001",
        departmentId="HELP-WATER",
        departmentName="Water Supply",
        title="Establishment Order on Special Squad for Water Distribution Vigilance & Illegal Connection Prevention",
        title_mr="पाणी पुरवठा नियोजन व अनधिकृत नळ जोडण्या प्रतिबंध विशेष पथक नेमणूक आदेश",
        title_hi="जल वितरण निगरानी एवं अवैध कनेक्शन रोकथाम विशेष दस्ता आदेश",
        description="Official establishment order instituting dedicated inspection squads across municipal divisions to detect illegal tapping, booster pump usage on direct lines, and water wastage.",
        description_mr="थेट पाईपलाईनवर बेकायदेशीर जोडणी आणि बूस्टर पंप लावून पाणी ओढणाऱ्यांवर फौजदारी कारवाई व दंड आकारणीबाबतचा आदेश.",
        description_hi="मुख्य लाइन पर सीधे अवैध पंप लगाकर पानी खींचने वालों पर जब्ती और जुर्माना कार्रवाई का आदेश।",
        category="Circular",
        officialUrl="https://www.mbmc.gov.in/assets/uploads/file-4114.pdf",
        documentType="PDF",
        language="Marathi",
        issuingAuthority="Establishment & Water Supply Dept, MBMC",
        publicationDate="2024-04-12",
        lastVerifiedDate="2026-10-18",
        status="Active",
        verificationStatus="Verified",
        relatedComplaintCategories=["Unauthorized Water Connections", "Water Wastage", "Irregular Water Supply"],
        aiSummary="Deploys special vigilance squads across municipal wards. Empowers officers to disconnect unauthorized water taps, confiscate booster motors directly attached to mains, and levy fines.",
        keyRegulations=["Direct suction booster pump installation on municipal supply lines is strictly prohibited."],
        restrictions=["No drawing water directly from feeder distribution mains without an authorized meter."],
        penalties=["Immediate confiscation of electric pump, tap disconnection, and financial penalty."],
        chunksCount=3,
        createdAt="2026-09-01T10:00:00Z",
        updatedAt="2026-10-18T09:00:00Z"
    ),
    # DRAIN
    HelpDocument(
        documentId="DOC-DRN-002",
        departmentId="HELP-DRAIN",
        departmentName="Drainage & Sewerage",
        title="Regulations on Open Manhole Safety, Sewer Network Security & Rapid Covering",
        title_mr="उघड्या मॅनहोल्सची सुरक्षा आणि भूमिगत गटार पाईपलाईन दुरुस्ती नियम",
        title_hi="खुले मैनहोल सुरक्षा एवं सीवर नेटवर्क त्वरित आवरण नियम",
        description="Public safety directives mandating urgent replacement of damaged or missing manhole covers within 4 to 6 hours to prevent fatal falls and pedestrian road hazards.",
        description_mr="उघड्या व धोकादायक मॅनहोलवर तात्काळ झाकण बसवणे आणि अपघात टाळण्यासाठी सुरक्षा उपाययोजनांचे नियम.",
        description_hi="सार्वजनिक सड़कों पर टूटे या खुले मैनहोल पर 4-6 घंटे के भीतर सुरक्षित ढक्कन लगाने का अनिवार्य नियम।",
        category="Circular",
        officialUrl="https://www.mbmc.gov.in/assets/uploads/file-8015.pdf",
        documentType="PDF",
        language="English",
        issuingAuthority="Mira Bhayandar Municipal Corporation (PWD & Sanitation)",
        publicationDate="2024-03-20",
        lastVerifiedDate="2026-10-25",
        status="Active",
        verificationStatus="Verified",
        relatedComplaintCategories=["Open Manholes", "Sewage Overflow", "Damaged Drainage Pipelines"],
        aiSummary="Treats missing or broken manhole covers as critical public safety emergencies. Ward disaster teams must install concrete or ductile iron covers with reflective caution barricades within 4-6 hours.",
        keyRegulations=["Emergency 4-6 hour mandatory SLA for replacing open or damaged manhole covers."],
        restrictions=["Strict prohibition against removing manhole covers during rain without authorized municipal presence."],
        penalties=["Contractor blacklisting and negligence inquiry in case of open manhole pedestrian injury."],
        chunksCount=2,
        createdAt="2026-09-01T10:00:00Z",
        updatedAt="2026-10-25T11:00:00Z"
    ),
    # SWM
    HelpDocument(
        documentId="DOC-SWM-001",
        departmentId="HELP-SWM",
        departmentName="Solid Waste Management",
        title="Solid Waste Management Rules, 2016 (MoEFCC Official Gazette Notification)",
        title_mr="घनकचरा व्यवस्थापन नियम २०१६ (भारत सरकार अधिकृत राजपत्र)",
        title_hi="ठोस अपशिष्ट प्रबंधन नियम 2016 (भारत सरकार आधिकारिक राजपत्र)",
        description="National statutory framework defining mandatory waste segregation at source (wet, dry, domestic hazardous), bulk waste generator duties, prohibition of open littering or burning, and penalties for non-compliance.",
        description_mr="कचरा निर्माणकर्त्यांसाठी ओला व सुका कचरा वर्गीकरण, कचरा जाळण्यास मनाई आणि स्थानिक स्वराज्य संस्थांची कायदेशीर कर्तव्ये.",
        description_hi="स्रोत पर गीला, सूखा व घरेलू हानिकारक कचरा पृथक्करण, खुले में कचरा जलाने पर प्रतिबंध और कानूनी प्रावधान।",
        category="Act / Rules",
        officialUrl="https://moef.gov.in/uploads/pdf-uploads/pdf_69a16e3b04c107.91022257.pdf",
        documentType="PDF",
        language="English",
        issuingAuthority="Ministry of Environment, Forest and Climate Change (MoEFCC), Govt. of India",
        publicationDate="2016-04-08",
        lastVerifiedDate="2026-10-15",
        status="Active",
        verificationStatus="Verified",
        relatedComplaintCategories=["Garbage Dumping", "Waste Accumulation", "Waste Segregation", "Illegal Dumping", "Public Cleanliness"],
        aiSummary="National statutory law governing waste generators. Mandates strict segregation at source into 3 streams, prohibits open burning and road littering, and prescribes duties for residential societies and commercial bulk generators.",
        keyRegulations=[
            "Rule 4: Duties of waste generators to segregate waste into wet, dry, and domestic hazardous streams.",
            "Rule 15: Duties of local municipal authorities to establish door-to-door segregated collection and processing.",
            "Prohibition of burning dry leaves, municipal solid waste, and plastic in public or open spaces."
        ],
        restrictions=["Zero tolerance for open burning or littering of garbage on public footpaths."],
        penalties=["Compounding spot fines and penal action under Environment (Protection) Act, 1986."],
        chunksCount=5,
        createdAt="2026-09-01T10:00:00Z",
        updatedAt="2026-10-15T15:00:00Z"
    ),
    # TREE
    HelpDocument(
        documentId="DOC-ENV-001",
        departmentId="HELP-TREE",
        departmentName="Trees & Environment",
        title="The Maharashtra (Urban Areas) Protection and Preservation of Trees Act, 1975",
        title_mr="महाराष्ट्र (नागरी क्षेत्र) झाडांचे संरक्षण व संवर्धन अधिनियम १९७५ (सुधारित प्रत)",
        title_hi="महाराष्ट्र (नागरी क्षेत्र) वृक्ष संरक्षण एवं संवर्धन अधिनियम 1975",
        description="Principal statutory legislation prohibiting unauthorized felling, cutting, girdling, or burning of any tree within urban municipal areas. Outlines formal Tree Authority permission procedures, public notice requirements, compulsory compensatory tree planting, and stringent penal provisions.",
        description_mr="नागरी भागातील झाडे बेकायदेशीरपणे तोडणे किंवा नुकसान पोहोचवण्यास बंदी, वृक्ष प्राधिकरणाची रितसर परवानगी आणि वृक्षतोडीवरील शिक्षेचे कायदेशीर कलम.",
        description_hi="शहरी क्षेत्रों में बिना वृक्ष अधिकारी की अनुमति के पेड़ों को काटने, नुकसान पहुंचाने पर प्रतिबंध और दंडात्मक प्रावधान।",
        category="Act / Rules",
        officialUrl="https://lj.maharashtra.gov.in/en/document-category/reprint-of-the-act/page/120/",
        documentType="Webpage",
        language="Bilingual",
        issuingAuthority="Law and Judiciary Department, Government of Maharashtra",
        publicationDate="1975-09-15",
        lastVerifiedDate="2026-10-18",
        status="Active",
        verificationStatus="Verified",
        relatedComplaintCategories=["Unauthorized Tree Cutting", "Tree Damage", "Environmental Violations"],
        aiSummary="Statutory law protecting all trees in urban Maharashtra. Felling any tree—even in private compounds—is prohibited without prior written sanction from the Municipal Tree Officer. Mandates compensatory planting of 5 trees per tree felled.",
        keyRegulations=[
            "Section 8: Restriction on felling of trees without previous permission of Tree Officer.",
            "Section 11: Compulsory planting of five saplings for every tree permitted to be felled.",
            "Section 21: Penalty of fine up to ₹1,00,000 and imprisonment for unauthorized tree cutting."
        ],
        restrictions=["Strict prohibition against felling, de-branching, or burning trees without official Tree Authority certificate."],
        penalties=["Fine up to ₹1 lakh and imprisonment up to 1 year under Section 21."],
        chunksCount=4,
        createdAt="2026-09-01T10:00:00Z",
        updatedAt="2026-10-18T11:00:00Z"
    ),
    # ROADS
    HelpDocument(
        documentId="DOC-PWD-002",
        departmentId="HELP-ROADS",
        departmentName="Roads & Public Works",
        title="Standard Specifications for Pothole Filling, Trench Reinstatement & Road Safety",
        title_mr="खड्डे दुरुस्ती, केबल खोदकाम पुनर्भरणी आणि रस्ता सुरक्षा मार्गदर्शक तत्त्वे",
        title_hi="गड्ढों की मरम्मत, सड़क खुदाई पुनर्निर्माण एवं सड़क सुरक्षा मानक",
        description="Mandatory guidelines requiring utility providers (electricity, telecom, gas) to obtain municipal trenching permissions and execute immediate cold/hot mix reinstatement within specified hours.",
        description_mr="रस्ते खोदकाम परवानगी आणि खड्डे तात्काळ बुजवून रस्ता वाहतुकीस सुरक्षित करण्याचे नियम.",
        description_hi="सड़क खुदाई अनुमति एवं गड्ढों को तकनीकी मानकों के अनुसार भरकर सड़क सुरक्षित करने के नियम।",
        category="Guidelines",
        officialUrl="https://www.mbmc.gov.in/assets/uploads/file-8415.pdf",
        documentType="PDF",
        language="English",
        issuingAuthority="Mira Bhayandar Municipal Corporation (PWD)",
        publicationDate="2023-11-05",
        lastVerifiedDate="2026-10-24",
        status="Active",
        verificationStatus="Verified",
        relatedComplaintCategories=["Potholes", "Road Damage", "Road Obstruction", "Damaged Footpaths"],
        aiSummary="Defines technical specifications for pothole repairs using mechanical compaction. Utility contractors must reinstate all road trenches within 48 hours to prevent two-wheeler skids and traffic jams.",
        keyRegulations=["Section 4: Mandatory cold-mix asphalt compaction for pothole patching during monsoon."],
        restrictions=["No unauthorized trenching or cutting across asphalt roads without PWD road-opening permit."],
        penalties=["Forfeiture of security deposit and penalty of ₹50,000 for unreinstated trenches."],
        chunksCount=3,
        createdAt="2026-09-01T10:00:00Z",
        updatedAt="2026-10-24T14:00:00Z"
    ),
    # ENC
    HelpDocument(
        documentId="DOC-ENC-002",
        departmentId="HELP-ENC",
        departmentName="Encroachment & Unauthorized Construction",
        title="Order on Non-Hawking Zones & Restriction on Hawking near Railway Stations & Public Junctions",
        title_mr="रेल्वे स्थानक परिसर आणि मुख्य चौकांत फेरीवाला प्रतिबंधित क्षेत्र आदेश",
        title_hi="रेलवे स्टेशन व मुख्य चौराहों के समीप फेरीवाला निषेध क्षेत्र आदेश",
        description="Strict civic order declaring 150-meter radius around railway stations, hospitals, schools, and major road intersections as strict Non-Hawking / No-Vending Zones for pedestrian safety and unimpeded traffic flow.",
        description_mr="रेल्वे स्थानके, रुग्णालये आणि शाळांच्या १५० मीटर परिसरात फेरीवाल्यांना व्यवसाय करण्यास सक्त मनाई करणारा अधिकृत आदेश.",
        description_hi="रेलवे स्टेशनों, अस्पतालों और स्कूलों के 150 मीटर के दायरे में फेरीवालों के व्यापार पर पूर्ण प्रतिबंध का आदेश।",
        category="Circular",
        officialUrl="https://www.mbmc.gov.in/assets/uploads/file-6773.pdf",
        documentType="PDF",
        language="Marathi",
        issuingAuthority="Controller of Encroachment, MBMC",
        publicationDate="2023-12-04",
        lastVerifiedDate="2026-10-26",
        status="Active",
        verificationStatus="Verified",
        relatedComplaintCategories=["Footpath Encroachment", "Roadside Encroachment", "Illegal Occupation"],
        aiSummary="Enforces strict 150-meter Non-Hawking Zones around railway station entrances, hospital gates, and busy pedestrian crossings. Empowers encroachment squads to seize goods and clear walkways.",
        keyRegulations=["Zero-tolerance 150-meter buffer zone around railway stations and skywalks."],
        restrictions=["No vending, setting up stalls, or extending shop displays onto footpaths."],
        penalties=["Seizure of goods, dismantling of stalls, and compounding fines under Section 260 of MMC Act."],
        chunksCount=3,
        createdAt="2026-09-01T10:00:00Z",
        updatedAt="2026-10-26T15:00:00Z"
    )
]

# ----------------- 3. RAG DOCUMENT CHUNKS VECTOR STORE -----------------

document_chunks_db: List[DocumentChunk] = [
    # ADV Chunks
    DocumentChunk(
        chunkId="CHK-ADV-001-P1",
        documentId="DOC-ADV-001",
        departmentId="HELP-ADV",
        documentTitle="Maharashtra State Advertisement Policy Notification Dated 09.05.2022",
        pageNumber="3",
        sectionNumber="Section 3(A)",
        heading="Mandatory Municipal License & QR Code Display",
        text="Section 3(A): Every commercial advertisement hoarding, billboard, or promotional structure erected within municipal limits must prominently display the official Municipal License Number, validity duration, and an authorized scannable QR Code at the bottom left corner of the structure. The code must be visible and scannable by citizens from ground level. Erection of hoardings without visible permit information constitutes an unauthorized structure under Section 244 of the MMC Act.",
        keywords=["hoarding", "permission", "license", "qr code", "validity", "unauthorized", "banner"],
        officialUrl="https://www.mbmc.gov.in/assets/uploads/file-6858.pdf",
        issuingAuthority="Urban Development Department & MBMC"
    ),
    DocumentChunk(
        chunkId="CHK-ADV-001-P2",
        documentId="DOC-ADV-001",
        departmentId="HELP-ADV",
        documentTitle="Maharashtra State Advertisement Policy Notification Dated 09.05.2022",
        pageNumber="4",
        sectionNumber="Section 4(B)",
        heading="Structural Stability & Inspection Certificate",
        text="Section 4(B): All advertising hoarding agencies and property owners permitting rooftop or ground billboards must submit an annual Structural Stability Certificate issued by an empaneled structural engineer certified by the Municipal Corporation. Billboards with rusted steel trusses, loose anchoring bolts, or structures exceeding sanctioned load limits must be dismantled immediately upon notice. Hoardings showing visible tilting or structural deformation pose an imminent hazard to vehicular and pedestrian traffic.",
        keywords=["structural stability", "safety", "hazard", "inspection", "collapse", "rust", "tilting"],
        officialUrl="https://www.mbmc.gov.in/assets/uploads/file-6858.pdf",
        issuingAuthority="Urban Development Department & MBMC"
    ),
    DocumentChunk(
        chunkId="CHK-ADV-001-P3",
        documentId="DOC-ADV-001",
        departmentId="HELP-ADV",
        documentTitle="Maharashtra State Advertisement Policy Notification Dated 09.05.2022",
        pageNumber="6",
        sectionNumber="Section 6",
        heading="Location Restrictions & Traffic Visibility",
        text="Section 6: No hoarding or advertisement display shall be permitted within 25 meters of any road intersection, traffic junction, rotary, or pedestrian zebra crossing. Hoardings that obstruct traffic control lights, blinkers, or road safety signage are strictly prohibited. Digital LED displays must not emit flashing or excessively bright luminance exceeding standard lumen limits that cause temporary driver blindness or traffic distraction.",
        keywords=["traffic junction", "intersection", "pedestrian", "led", "bright", "road safety", "distance"],
        officialUrl="https://www.mbmc.gov.in/assets/uploads/file-6858.pdf",
        issuingAuthority="Urban Development Department & MBMC"
    ),
    DocumentChunk(
        chunkId="CHK-ADV-002-P1",
        documentId="DOC-ADV-002",
        departmentId="HELP-ADV",
        documentTitle="Directive on Enforcement Action Against Unauthorized Advertisements & Notice Boards",
        pageNumber="1",
        sectionNumber="Clause 2.1",
        heading="Action Against Unauthorized Promotional Banners",
        text="Clause 2.1: Municipal ward squads are empowered to conduct continuous enforcement drives against unauthorized promotional, political, and commercial flex banners. Tying banners or nailing signboards to roadside trees, streetlights, overhead foot-over-bridges, or road dividers is illegal under Section 244 of the MMC Act. Civic squads shall immediately seize the material, record photographic evidence, and initiate penal recovery of dismantling costs against the advertising entity.",
        keywords=["banner", "poster", "political", "unauthorized", "tree", "electric pole", "seizure", "fine"],
        officialUrl="https://www.mbmc.gov.in/assets/uploads/file-6776.pdf",
        issuingAuthority="MBMC Advertisement Department"
    ),

    # WATER Chunks
    DocumentChunk(
        chunkId="CHK-WAT-001-P1",
        documentId="DOC-WAT-001",
        departmentId="HELP-WATER",
        documentTitle="Establishment Order on Special Squad for Water Distribution Vigilance",
        pageNumber="2",
        sectionNumber="Clause 3",
        heading="Ban on Direct Suction Booster Pumps",
        text="Clause 3: Installing suction pumps or electric booster motors directly onto municipal distribution lines is strictly prohibited under municipal water bylaws. Direct suction induces severe negative pressure, collapses aged distribution mains, draws in sewage wastewater from surrounding soil causing dangerous contamination, and deprives tail-end neighborhood consumers of drinking water. Squads are authorized to disconnect water service, seize booster motors, and levy punitive reconnection charges.",
        keywords=["booster pump", "suction pump", "illegal connection", "contamination", "water pressure", "disconnection"],
        officialUrl="https://www.mbmc.gov.in/assets/uploads/file-4114.pdf",
        issuingAuthority="MBMC Water Supply Department"
    ),
    DocumentChunk(
        chunkId="CHK-WAT-001-P2",
        documentId="DOC-WAT-001",
        departmentId="HELP-WATER",
        documentTitle="Establishment Order on Special Squad for Water Distribution Vigilance",
        pageNumber="4",
        sectionNumber="Clause 5",
        heading="Pipeline Leakage & Contamination Emergency Protocol",
        text="Clause 5: Burst municipal main lines or overhead reservoir valve failures causing large-scale water loss must be addressed through emergency valve throttling and rapid repair squads. When citizens report foul smell or cloudy water in municipal tap lines, the ward health inspector must immediately collect water samples for laboratory bacteriological testing and initiate line flushing with certified chlorine dosing.",
        keywords=["leakage", "pipeline burst", "contamination", "chlorine", "testing", "foul smell", "turbid"],
        officialUrl="https://www.mbmc.gov.in/assets/uploads/file-4114.pdf",
        issuingAuthority="MBMC Water Supply Department"
    ),

    # DRAIN Chunks
    DocumentChunk(
        chunkId="CHK-DRN-002-P1",
        documentId="DOC-DRN-002",
        departmentId="HELP-DRAIN",
        documentTitle="Regulations on Open Manhole Safety, Sewer Network Security & Rapid Covering",
        pageNumber="1",
        sectionNumber="Clause 1.2",
        heading="Emergency Mandate for Open Manhole Covering",
        text="Clause 1.2: Any open or broken manhole on a public roadway, footpath, or open space represents an imminent, critical threat to human life. Upon receipt of a grievance or squad report, the Drainage Department must dispatch a repair team to install reflective warning barricades immediately and replace the missing cover with a certified precast concrete or ductile iron cover within 4 to 6 hours. Contractors leaving manholes open during ongoing desilting or drainage works face immediate blacklisting and penal action.",
        keywords=["open manhole", "manhole cover", "missing cover", "pedestrian safety", "accident", "emergency", "barricade"],
        officialUrl="https://www.mbmc.gov.in/assets/uploads/file-8015.pdf",
        issuingAuthority="MBMC PWD & Drainage Department"
    ),

    # SWM Chunks
    DocumentChunk(
        chunkId="CHK-SWM-001-P1",
        documentId="DOC-SWM-001",
        departmentId="HELP-SWM",
        documentTitle="Solid Waste Management Rules, 2016",
        pageNumber="6",
        sectionNumber="Rule 4",
        heading="Duties of Waste Generators & Source Segregation",
        text="Rule 4 of Solid Waste Management Rules 2016: Every waste generator, including households, commercial establishments, and institutions, shall segregate and store waste at source into three distinct streams: Biodegradable wet waste, Dry recyclable waste (paper, plastic, metal, glass), and Domestic Hazardous waste (sanitary napkins, expired medicines, batteries). Waste must be handed over in separate bins to authorized municipal collection vehicles. Open dumping or mixing of waste streams is strictly punishable by spot fines.",
        keywords=["solid waste", "segregation", "wet waste", "dry waste", "hazardous", "dumping", "household", "rules 2016"],
        officialUrl="https://moef.gov.in/uploads/pdf-uploads/pdf_69a16e3b04c107.91022257.pdf",
        issuingAuthority="MoEFCC, Government of India"
    ),
    DocumentChunk(
        chunkId="CHK-SWM-001-P2",
        documentId="DOC-SWM-001",
        departmentId="HELP-SWM",
        documentTitle="Solid Waste Management Rules, 2016",
        pageNumber="8",
        sectionNumber="Rule 4(2)",
        heading="Prohibition of Open Waste Burning",
        text="Rule 4(2): No waste generator, municipal staff, or individual shall throw, burn, or bury municipal solid waste, tree leaves, plastics, or sanitary items on public streets, open grounds, or vacant private lands. Open burning releases carcinogenic dioxins, furans, and toxic particulate matter, constituting a severe environmental violation punishable under National Green Tribunal orders and the Environment Protection Act.",
        keywords=["burning", "open burning", "plastic burning", "leaves", "air pollution", "fine", "ngt"],
        officialUrl="https://moef.gov.in/uploads/pdf-uploads/pdf_69a16e3b04c107.91022257.pdf",
        issuingAuthority="MoEFCC, Government of India"
    ),

    # TREE Chunks
    DocumentChunk(
        chunkId="CHK-ENV-001-P1",
        documentId="DOC-ENV-001",
        departmentId="HELP-TREE",
        documentTitle="The Maharashtra (Urban Areas) Protection and Preservation of Trees Act, 1975",
        pageNumber="4",
        sectionNumber="Section 8",
        heading="Restriction on Felling of Trees",
        text="Section 8: Notwithstanding anything contained in any other law for the time being in force, no person, society, or authority shall fell, cut, girdle, or damage any tree situated within urban municipal limits, whether on private property or public land, without obtaining previous permission in writing from the Municipal Tree Officer. Applications must specify the reasons for felling, such as imminent danger of collapse, dead tree, or essential infrastructure. Felling without sanction is a cognizable criminal offense.",
        keywords=["tree cutting", "tree felling", "permission", "tree officer", "private property", "section 8", "illegal cutting"],
        officialUrl="https://lj.maharashtra.gov.in/en/document-category/reprint-of-the-act/page/120/",
        issuingAuthority="Law and Judiciary Department, Govt. of Maharashtra"
    ),
    DocumentChunk(
        chunkId="CHK-ENV-001-P2",
        documentId="DOC-ENV-001",
        departmentId="HELP-TREE",
        documentTitle="The Maharashtra (Urban Areas) Protection and Preservation of Trees Act, 1975",
        pageNumber="7",
        sectionNumber="Section 21",
        heading="Penalties for Unauthorized Tree Cutting",
        text="Section 21: Whoever fells or cuts any tree or causes any tree to be felled in contravention of the provisions of this Act shall, on conviction, be punished with a fine of not less than ₹1,000 and which may extend up to ₹1,00,000 for each tree cut, or with imprisonment for a term which may extend to one year, or with both. The machinery, electric saws, and vehicles used for unauthorized felling are liable for immediate police confiscation.",
        keywords=["penalty", "fine", "imprisonment", "jail", "confiscation", "section 21", "tree act"],
        officialUrl="https://lj.maharashtra.gov.in/en/document-category/reprint-of-the-act/page/120/",
        issuingAuthority="Law and Judiciary Department, Govt. of Maharashtra"
    ),

    # ROADS Chunks
    DocumentChunk(
        chunkId="CHK-PWD-002-P1",
        documentId="DOC-PWD-002",
        departmentId="HELP-ROADS",
        documentTitle="Standard Specifications for Pothole Filling, Trench Reinstatement & Road Safety",
        pageNumber="2",
        sectionNumber="Section 4",
        heading="Pothole Repair & Utility Trench Compaction",
        text="Section 4: Road trenches excavated by telecommunication, electricity, or gas utility contractors must be backfilled and restored with compacted asphalt within 48 hours of work completion. Potholes on municipal arterial roads must be trimmed with vertical square edges, cleaned of water, and filled with hot/cold-mix mastic asphalt compacted to 98% density. Unreinstated road trenches causing vehicular accidents render the responsible agency liable for statutory contractor penalties.",
        keywords=["pothole", "trench", "road damage", "asphalt", "restoration", "compaction", "accident", "pwd"],
        officialUrl="https://www.mbmc.gov.in/assets/uploads/file-8415.pdf",
        issuingAuthority="MBMC Public Works Department"
    ),

    # ENC Chunks
    DocumentChunk(
        chunkId="CHK-ENC-002-P1",
        documentId="DOC-ENC-002",
        departmentId="HELP-ENC",
        documentTitle="Order on Non-Hawking Zones & Restriction on Hawking near Railway Stations",
        pageNumber="1",
        sectionNumber="Directive 1.1",
        heading="150-Meter Non-Hawking Buffer Zone",
        text="Directive 1.1: In compliance with Hon'ble High Court orders and Section 260 of the Maharashtra Municipal Corporations Act, a strict 150-meter radius around all railway station entrances, foot-over-bridges, and government hospitals is designated an absolute Non-Hawking / No-Vending Zone. Stationary street vendors, cooking carts, or temporary kiosks within this perimeter are prohibited to ensure free pedestrian movement and emergency vehicle access. Municipal anti-encroachment squads are instructed to conduct daily clearing drives and seize unauthorized vending paraphernalia.",
        keywords=["railway station", "hawker", "vendor", "non-hawking zone", "150m", "footpath", "encroachment", "seizure"],
        officialUrl="https://www.mbmc.gov.in/assets/uploads/file-6773.pdf",
        issuingAuthority="Controller of Encroachment, MBMC"
    )
]

# ----------------- 4. FAQS REPOSITORY -----------------

help_faqs_db: List[HelpFAQ] = [
    HelpFAQ(
        id="FAQ-ADV-1",
        departmentId="HELP-ADV",
        question="How can I determine if an advertising hoarding or billboard is legally authorized or illegal?",
        question_mr="एखादे होर्डिंग किंवा जाहिरात फलक कायदेशीर आहे की अनधिकृत हे नागरिक कसे ओळखू शकतात?",
        question_hi="कोई विज्ञापन होर्डिंग वैध है या अवैध, नागरिक इसकी पहचान कैसे कर सकते हैं?",
        answer="Under the Maharashtra State Advertisement Policy and MBMC directives, all legally authorized commercial hoardings are legally mandated to display an official Municipal License Number, validity duration, and a scannable municipal QR code prominently at the bottom of the structure. If a hoarding lacks an official permit display, is erected on road dividers without municipal tender, or obstructs traffic signals/pedestrian vision, citizens can report it as a suspected violation. CivicResolve will forward the location to the municipal advertising squad for on-site license verification.",
        answer_mr="राज्य जाहिरात धोरणानुसार अधिकृत होर्डिंगवर महापालिकेचा परवाना क्रमांक, मुदत आणि क्युआर कोड ठळकपणे असणे बंधनकारक आहे. असा फलक नसल्यास किंवा रहदारीस अडथळा ठरत असल्यास नागरिक संशयित उल्लंघन म्हणून तक्रार करू शकतात. महापालिका पथक परवान्याची खात्री करेल.",
        answer_hi="विज्ञापन नीति के तहत वैध होर्डिंग पर नगर निगम का लाइसेंस नंबर, वैधता अवधि और क्यूआर कोड प्रदर्शित होना अनिवार्य है। यदि यह जानकारी नहीं है या होर्डिंग ट्रैफिक में बाधा है, तो नागरिक संदिग्ध उल्लंघन के रूप में रिपोर्ट कर सकते हैं।",
        relatedRule="Maharashtra State Advertisement Policy Notification 09.05.2022 (DOC-ADV-001)"
    ),
    HelpFAQ(
        id="FAQ-TREE-1",
        departmentId="HELP-TREE",
        question="Can a housing society or private property owner cut or heavily prune a tree without permission?",
        question_mr="सोसायटी किंवा खाजगी जागेतील झाड परस्पर तोडता किंवा मोठ्या प्रमाणात छाटता येते का?",
        question_hi="क्या कोई हाउसिंग सोसायटी या निजी संपत्ति मालिक बिना अनुमति पेड़ काट सकता है?",
        answer="No. Under Section 8 of The Maharashtra (Urban Areas) Protection and Preservation of Trees Act 1975, cutting or felling any tree—even inside private compounds—is strictly prohibited without prior written sanction from the Municipal Tree Officer. For overgrown or dangerous branches touching electric wires or leaning over structures, an application must be submitted to the MBMC Tree Authority. Municipal arborists inspect the tree and grant regulated pruning permission. Unauthorized felling is a punishable offense.",
        answer_mr="नाही. महाराष्ट्र वृक्ष संरक्षण व संवर्धन कायद्यानुसार खाजगी जागेतील झाडही वृक्ष अधिकाऱ्यांच्या लेखी परवानगीशिवाय तोडणे गुन्हा आहे. धोकादायक फांद्यांसाठी पालिकेकडे अर्ज करणे आवश्यक असते.",
        answer_hi="नहीं। महाराष्ट्र वृक्ष संरक्षण अधिनियम के तहत निजी संपत्ति में भी बिना वृक्ष अधिकारी की लिखित अनुमति के पेड़ काटना गैरकानूनी है। खतरनाक शाखाओं के लिए नगर निगम में आवेदन करना आवश्यक है।",
        relatedRule="The Maharashtra (Urban Areas) Protection & Preservation of Trees Act, 1975 (DOC-ENV-001)"
    ),
    HelpFAQ(
        id="FAQ-SWM-1",
        departmentId="HELP-SWM",
        question="What constitutes an actionable solid waste dumping violation?",
        question_mr="घनकचरा व्यवस्थापनात कोणत्या गोष्टी नियमांचे उल्लंघन मानल्या जातात?",
        question_hi="ठोस अपशिष्ट प्रबंधन में किन गतिविधियों को नियम उल्लंघन माना जाता है?",
        answer="Under the Solid Waste Management Rules 2016 and MBMC sanitation bylaws, actionable violations include: open dumping of garbage on public footpaths or vacant plots, burning of waste/leaves, non-segregation of wet and dry waste by commercial complexes, dumping of construction debris (debris/malba) by road sides, and littering in public areas. Municipal sanitation squads are empowered to levy spot fines on non-compliant entities.",
        answer_mr="सार्वजनिक ठिकाणी कचरा टाकणे, कचरा जाळणे, हॉटेल किंवा सोसायट्यांनी कचरा वेगळा न करणे, आणि रस्त्याकडेला बांधकामाचा राडारोडा टाकणे हे नियमबाह्य असून दंडास पात्र आहे.",
        answer_hi="खुले में कचरा फेंकना, कचरा या पत्ते जलाना, गीला-सूखा कचरा अलग न करना और सड़क किनारे निर्माण मलबा फेंकना नियम विरुद्ध है और जुर्माने का प्रावधान है।",
        relatedRule="Solid Waste Management Rules, 2016 (DOC-SWM-001)"
    ),
    HelpFAQ(
        id="FAQ-ENC-1",
        departmentId="HELP-ENC",
        question="Where are street vendors and hawkers strictly prohibited from setting up stalls?",
        question_mr="फेरीवाले आणि हातगाड्या लावण्यास कोणत्या ठिकाणी सक्त मनाई आहे?",
        question_hi="फेरीवालों और ठेलों के संचालन पर किन स्थानों पर सख्त प्रतिबंध है?",
        answer="In accordance with municipal notifications and High Court directives, an absolute 150-meter radius around all railway stations, busy traffic roundabouts, government hospitals, and school entrances is designated as a strict Non-Hawking Zone. Furthermore, permanent brick or tin extensions by roadside shopkeepers onto public pedestrian footpaths constitute illegal encroachment under the MMC Act.",
        answer_mr="रेल्वे स्थानक, मुख्य चौक, रुग्णालये व शाळांच्या १५० मीटर परिसरात फेरीवाल्यांना बंदी आहे. तसेच दुकानदारांनी पदपथावर शेड किंवा कट्टे बांधणे हे अतिक्रमण मानले जाते.",
        answer_hi="रेलवे स्टेशनों, अस्पतालों और स्कूलों के 150 मीटर के दायरे में फेरी लगाना प्रतिबंधित है। फुटपाथ पर पक्के शेड या दुकान का विस्तार भी अवैध अतिक्रमण है।",
        relatedRule="MBMC Non-Hawking Zone Notification (DOC-ENC-002)"
    ),
    HelpFAQ(
        id="FAQ-WAT-1",
        departmentId="HELP-WATER",
        question="Is installing an electric booster pump directly on the main municipal supply line illegal?",
        question_mr="महापालिकेच्या मुख्य पाईपलाईनवर थेट इलेक्ट्रिक मोटार किंवा पंप लावणे बेकायदेशीर आहे का?",
        question_hi="क्या नगर निगम की मुख्य जल पाइपलाइन पर सीधा मोटर पंप लगाना गैरकानूनी है?",
        answer="Yes. Installing suction pumps or electric booster motors directly onto municipal distribution lines creates negative suction pressure, contaminates the neighborhood pipeline, and deprives neighboring homes of water. It violates municipal water supply bylaws and is subject to immediate disconnection, confiscation of the motor, and financial penalties.",
        answer_mr="होय. मुख्य पाईपलाईनवरून थेट मोटारीने पाणी ओढल्याने शेजारील नागरिकांचा पाणी पुरवठा विस्कळीत होतो व दूषित पाणी मिसळण्याचा धोका असतो. असा पंप जप्त करून दंडात्मक कारवाई केली जाते.",
        answer_hi="हाँ। मुख्य पाइपलाइन से सीधा पंप लगाकर पानी खींचने से पाइपलाइन में दूषित पानी मिलने का खतरा होता है और पड़ोसियों का पानी रुकता है। ऐसा पंप जब्त किया जाता है और जुर्माना लगाया जाता है।",
        relatedRule="MBMC Water Distribution Vigilance Squad Directives (DOC-WAT-001)"
    )
]

# ----------------- 5. DATABASE ACCESS & HELPER FUNCTIONS -----------------

def get_help_departments(include_inactive: bool = False) -> List[HelpDepartment]:
    if include_inactive:
        return help_departments_db
    return [d for d in help_departments_db if d.isActive]

def get_help_department_by_id(dept_id: str) -> Optional[HelpDepartment]:
    for d in help_departments_db:
        if d.id == dept_id or d.code.lower() == dept_id.lower():
            return d
    return None

def create_help_department(dept_data: dict) -> HelpDepartment:
    new_id = f"HELP-{dept_data.get('code', 'GEN').upper()}"
    existing = get_help_department_by_id(new_id)
    if existing:
        new_id = f"{new_id}-{len(help_departments_db) + 1}"
    
    dept = HelpDepartment(
        id=new_id,
        name=dept_data["name"],
        name_mr=dept_data.get("name_mr") or dept_data["name"],
        name_hi=dept_data.get("name_hi") or dept_data["name"],
        code=dept_data.get("code", "GEN").upper(),
        icon=dept_data.get("icon", "🏛️"),
        description=dept_data["description"],
        description_mr=dept_data.get("description_mr") or dept_data["description"],
        description_hi=dept_data.get("description_hi") or dept_data["description"],
        officialWebsiteUrl=dept_data["officialWebsiteUrl"],
        topics=dept_data.get("topics", []),
        topics_mr=dept_data.get("topics_mr", []),
        topics_hi=dept_data.get("topics_hi", []),
        aiSummary=dept_data.get("aiSummary", ""),
        aiSummary_mr=dept_data.get("aiSummary_mr", ""),
        aiSummary_hi=dept_data.get("aiSummary_hi", ""),
        importantRegulations=dept_data.get("importantRegulations", []),
        permissions=dept_data.get("permissions", []),
        restrictions=dept_data.get("restrictions", []),
        citizenResponsibilities=dept_data.get("citizenResponsibilities", []),
        commonViolations=dept_data.get("commonViolations", []),
        isActive=dept_data.get("isActive", True),
        order=dept_data.get("order", len(help_departments_db) + 1)
    )
    help_departments_db.append(dept)
    return dept

def update_help_department(dept_id: str, updates: dict) -> Optional[HelpDepartment]:
    for idx, d in enumerate(help_departments_db):
        if d.id == dept_id:
            dept_dict = d.model_dump()
            for k, v in updates.items():
                if v is not None:
                    dept_dict[k] = v
            updated_dept = HelpDepartment(**dept_dict)
            help_departments_db[idx] = updated_dept
            return updated_dept
    return None

def delete_help_department(dept_id: str) -> bool:
    global help_departments_db
    initial_len = len(help_departments_db)
    help_departments_db = [d for d in help_departments_db if d.id != dept_id]
    return len(help_departments_db) < initial_len

# Documents CRUD

def get_help_documents(
    query: Optional[str] = None,
    department_id: Optional[str] = None,
    category: Optional[str] = None,
    language: Optional[str] = None,
    status: Optional[str] = None
) -> List[HelpDocument]:
    results = help_documents_db
    
    if department_id:
        dept_norm = department_id.strip().lower()
        results = [
            d for d in results 
            if d.departmentId.lower() == dept_norm or dept_norm in d.departmentName.lower()
        ]
        
    if category:
        cat_norm = category.strip().lower()
        results = [
            d for d in results 
            if cat_norm in d.category.lower() or any(cat_norm in r.lower() for r in d.relatedComplaintCategories)
        ]
        
    if language:
        lang_norm = language.strip().lower()
        results = [
            d for d in results 
            if lang_norm in d.language.lower() or d.language.lower() == "bilingual"
        ]
        
    if status:
        stat_norm = status.strip().lower()
        results = [d for d in results if d.status.lower() == stat_norm]

    if query:
        q = query.strip().lower()
        def matches(doc: HelpDocument) -> bool:
            if q in doc.title.lower() or (doc.title_mr and q in doc.title_mr.lower()) or (doc.title_hi and q in doc.title_hi.lower()):
                return True
            if q in doc.description.lower() or (doc.description_mr and q in doc.description_mr.lower()):
                return True
            if q in doc.departmentName.lower() or q in doc.issuingAuthority.lower():
                return True
            if any(q in cat.lower() for cat in doc.relatedComplaintCategories):
                return True
            return False
        results = [d for d in results if matches(d)]

    return results

def get_help_document_by_id(doc_id: str) -> Optional[HelpDocument]:
    for doc in help_documents_db:
        if doc.documentId == doc_id:
            return doc
    return None

def create_help_document(doc_data: dict) -> HelpDocument:
    dept = get_help_department_by_id(doc_data["departmentId"])
    dept_name = dept.name if dept else "Civic Department"
    
    doc_id = doc_data.get("documentId")
    if not doc_id:
        doc_prefix = dept.code.upper() if dept else "DOC"
        doc_id = f"DOC-{doc_prefix}-{len(help_documents_db) + 1:03d}"

    now = datetime.now(timezone.utc).isoformat()
    new_doc = HelpDocument(
        documentId=doc_id,
        departmentId=doc_data["departmentId"],
        departmentName=dept_name,
        title=doc_data["title"],
        title_mr=doc_data.get("title_mr") or doc_data["title"],
        title_hi=doc_data.get("title_hi") or doc_data["title"],
        description=doc_data["description"],
        description_mr=doc_data.get("description_mr") or doc_data["description"],
        description_hi=doc_data.get("description_hi") or doc_data["description"],
        category=doc_data.get("category", "Official Document"),
        officialUrl=doc_data["officialUrl"],
        documentType=doc_data.get("documentType", "PDF"),
        language=doc_data.get("language", "English"),
        issuingAuthority=doc_data.get("issuingAuthority", "Mira Bhayandar Municipal Corporation"),
        publicationDate=doc_data.get("publicationDate", datetime.now().strftime("%Y-%m-%d")),
        lastVerifiedDate=doc_data.get("lastVerifiedDate", datetime.now().strftime("%Y-%m-%d")),
        status=doc_data.get("status", "Active"),
        verificationStatus=doc_data.get("verificationStatus", "Verified"),
        relatedComplaintCategories=doc_data.get("relatedComplaintCategories", []),
        aiSummary=doc_data.get("aiSummary", ""),
        keyRegulations=doc_data.get("keyRegulations", []),
        restrictions=doc_data.get("restrictions", []),
        penalties=doc_data.get("penalties", []),
        extractedText=doc_data.get("extractedText", ""),
        chunksCount=doc_data.get("chunksCount", 0),
        createdAt=now,
        updatedAt=now
    )
    help_documents_db.append(new_doc)
    return new_doc

def update_help_document(doc_id: str, updates: dict) -> Optional[HelpDocument]:
    for idx, doc in enumerate(help_documents_db):
        if doc.documentId == doc_id:
            doc_dict = doc.model_dump()
            for k, v in updates.items():
                if v is not None:
                    doc_dict[k] = v
            if "departmentId" in updates and updates["departmentId"]:
                dept = get_help_department_by_id(updates["departmentId"])
                if dept:
                    doc_dict["departmentName"] = dept.name
            doc_dict["updatedAt"] = datetime.now(timezone.utc).isoformat()
            updated_doc = HelpDocument(**doc_dict)
            help_documents_db[idx] = updated_doc
            return updated_doc
    return None

def delete_help_document(doc_id: str) -> bool:
    global help_documents_db
    initial_len = len(help_documents_db)
    help_documents_db = [d for d in help_documents_db if d.documentId != doc_id]
    delete_document_chunks(doc_id)
    return len(help_documents_db) < initial_len

# Chunks Vector Store Methods

def get_all_document_chunks() -> List[DocumentChunk]:
    return document_chunks_db

def get_document_chunks(doc_id: str) -> List[DocumentChunk]:
    return [c for c in document_chunks_db if c.documentId == doc_id]

def add_document_chunks(chunks: List[DocumentChunk]):
    global document_chunks_db
    document_chunks_db.extend(chunks)

def delete_document_chunks(doc_id: str):
    global document_chunks_db
    document_chunks_db = [c for c in document_chunks_db if c.documentId != doc_id]

def get_help_faqs(department_id: Optional[str] = None) -> List[HelpFAQ]:
    if department_id:
        return [f for f in help_faqs_db if f.departmentId.lower() == department_id.lower()]
    return help_faqs_db

def find_rules_for_category(category_or_text: str) -> Dict[str, Any]:
    """Finds relevant department, guidelines, and rules for a complaint category or text."""
    if not category_or_text:
        return {"department": None, "documents": [], "faqs": [], "guidance": ""}
        
    query_str = category_or_text.lower()
    
    mapping = {
        "hoarding": "HELP-ADV",
        "advertisement": "HELP-ADV",
        "banner": "HELP-ADV",
        "sky sign": "HELP-ADV",
        "poster": "HELP-ADV",
        "signboard": "HELP-ADV",
        
        "water": "HELP-WATER",
        "leak": "HELP-WATER",
        "contamination": "HELP-WATER",
        "pipeline": "HELP-WATER",
        "booster": "HELP-WATER",
        
        "drainage": "HELP-DRAIN",
        "sewage": "HELP-DRAIN",
        "manhole": "HELP-DRAIN",
        "nalla": "HELP-DRAIN",
        "gutter": "HELP-DRAIN",
        
        "waste": "HELP-SWM",
        "garbage": "HELP-SWM",
        "sanitation": "HELP-SWM",
        "dumping": "HELP-SWM",
        "litter": "HELP-SWM",
        "debris": "HELP-SWM",
        
        "tree": "HELP-TREE",
        "environment": "HELP-TREE",
        "cutting": "HELP-TREE",
        "pruning": "HELP-TREE",
        "pollution": "HELP-TREE",
        "air": "HELP-TREE",
        "noise": "HELP-TREE",
        
        "road": "HELP-ROADS",
        "pothole": "HELP-ROADS",
        "footpath": "HELP-ROADS",
        "pwd": "HELP-ROADS",
        "streetlight": "HELP-ROADS",
        
        "encroachment": "HELP-ENC",
        "hawker": "HELP-ENC",
        "vendor": "HELP-ENC",
        "illegal construction": "HELP-ENC",
        "stall": "HELP-ENC",
        "unauthorized": "HELP-ENC",
    }
    
    target_dept_id = None
    for kw, dept_id in mapping.items():
        if kw in query_str:
            target_dept_id = dept_id
            break
            
    if not target_dept_id:
        target_dept_id = "HELP-ROADS"
        
    dept = get_help_department_by_id(target_dept_id)
    docs = [d for d in help_documents_db if d.departmentId == target_dept_id and d.status == "Active"]
    faqs = [f for f in help_faqs_db if f.departmentId == target_dept_id]
    
    guidance = (
        f"Citizens reporting issues related to '{category_or_text}' should review the official regulations "
        f"issued by the {dept.name if dept else 'Civic Department'}. If you suspect an unauthorized violation, "
        f"you may proceed to register your grievance. Municipal field officers will verify the permit validity on-site."
    )
    
    return {
        "department": dept,
        "documents": docs,
        "faqs": faqs,
        "guidance": guidance,
        "disclaimer": "Do not refrain from reporting if you are unsure whether a permit exists. CivicResolve ensures all suspected civic violations undergo on-site municipal verification."
    }
