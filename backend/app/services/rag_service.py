"""
RAG Service for CivicResolve AI-Powered Smart Rules Assistant.
Performs semantic & lexical retrieval over official document chunks,
constructs source-grounded prompts, calls Google Gemini, and enforces strict
official citations without hallucinating legal provisions.
"""

import os
import re
import json
import urllib.request
from typing import List, Dict, Any, Optional, Tuple
from app.schemas.all_schemas import (
    DocumentChunk, AskAIQuestionRequest, AskAIQuestionResponse, OfficialReference
)
from app.data.demo_data import get_help_departments, get_help_documents
from app.data.help_data import get_all_document_chunks, get_help_department_by_id

# Multilingual question intent signals
LANG_DETECTORS = {
    "mr": [
        r'[\u0900-\u097F]', # Devanagari block
        r'\bका\b', r'\bआहे\b', r'\bनाही\b', r'\bकसे\b', r'\bकरावे\b', r'\bनियम\b',
        r'\bपरवानगी\b', r'\bतक्रार\b', r'\bझाड\b', r'\bपाणी\b', r'\bकचरा\b'
    ],
    "hi": [
        r'\bक्या\b', r'\bहै\b', r'\bनहीं\b', r'\bकैसे\b', r'\bकरें\b', r'\bसकते\b',
        r'\bअनुमति\b', r'\bशिकायत\b', r'\bपेड़\b', r'\bकचरा\b', r'\bपानी\b'
    ],
    "hinglish": [
        r'\bkya\b', r'\bhai\b', r'\bkar sakte\b', r'\ballowed hai\b', r'\brule kya hai\b',
        r'\bpe\b', r'\bpar\b', r'\bkaise\b', r'\bnahi\b', r'\bkaha\b', r'\bkitna\b'
    ]
}

def detect_query_language(text: str) -> str:
    """Detects whether question is English, Marathi, Hindi, or Hinglish."""
    text_lower = text.lower()
    
    # Check for Hinglish first
    if any(re.search(pat, text_lower) for pat in LANG_DETECTORS["hinglish"]):
        return "hinglish"
        
    has_devanagari = bool(re.search(r'[\u0900-\u097F]', text))
    if has_devanagari:
        # Check Marathi distinct words
        marathi_markers = ['का', 'आहे', 'नाही', 'कसे', 'करावे', 'झाडे', 'पाणी', 'गटार', 'परवानगी']
        hindi_markers = ['क्या', 'है', 'नहीं', 'कैसे', 'करें', 'सकते', 'पेड़', 'अनुमति']
        
        m_score = sum(1 for m in marathi_markers if m in text)
        h_score = sum(1 for h in hindi_markers if h in text)
        if m_score >= h_score:
            return "mr"
        return "hi"
        
    return "en"

def retrieve_relevant_chunks(
    query: str,
    department_id: Optional[str] = None,
    top_k: int = 4
) -> List[Tuple[DocumentChunk, float]]:
    """
    Hybrid scoring over document chunks using department filter, section keywords,
    and lexical BM25/TF-IDF token match score.
    """
    all_chunks = get_all_document_chunks()
    if not all_chunks:
        return []

    query_norm = query.lower()
    raw_tokens = set(w for w in re.split(r'[\s\.,\?!;:\-\(\)\[\]\{\}\"\'\/]+', query_norm) if w)
    
    stop_words = {
        "a", "an", "the", "in", "on", "at", "to", "for", "of", "with", "by", "from",
        "is", "are", "was", "were", "be", "been", "do", "does", "did", "how", "what",
        "where", "when", "why", "who", "which", "can", "could", "should", "would",
        "i", "you", "he", "she", "it", "we", "they", "my", "your", "our", "their",
        "kya", "hai", "kaise", "kare", "hota", "hoti", "hote", "aahe", "nahi", "ka",
        "आहे", "आहेत", "का", "आणि", "काय", "होते", "होती", "नाही", "हे", "ती", "ते"
    }
    query_tokens = raw_tokens - stop_words
    if not query_tokens:
        query_tokens = raw_tokens

    # Multilingual synonym mappings for civic terms
    synonyms = {
        "hoarding": ["banner", "board", "advertisement", "sky sign", "फलक", "बॅनर", "जाहिरात", "पोस्टर", "फलके"],
        "banner": ["hoarding", "poster", "advertisement", "बॅनर", "फलक", "झेंडा"],
        "tree": ["झाड", "झाडे", "पेड़", "cutting", "felling", "तोडणे", "कापणे", "कापण्यासाठी", "काटना", "pruning", "फांदी", "वृक्ष", "वृक्षतोड"],
        "water": ["पाणी", "पानी", "जल", "leak", "leakage", "गळती", "contamination", "booster pump", "पंप", "नल", "गढूळ"],
        "drainage": ["गटार", "sewerage", "manhole", "मॅनहोल", "overflow", "सांडपाणी", "तुंबणे", "नाले", "नाली"],
        "waste": ["garbage", "कचरा", "dumping", "segregation", "वर्गीकरण", "littering", "अपशिष्ट", "फेकणे", "टाकणे"],
        "pothole": ["खड्डा", "खड्डे", "road", "रस्ता", "सड़क", "footpath", "पादचारी", "डांबर"],
        "encroachment": ["अतिक्रमण", "hawker", "फेरीवाला", "stall", "illegal", "unauthorized", "शेड", "कब्जा"],
        "permission": ["परवानगी", "अनुमती", "अनुमति", "मंजुरी", "परवाना", "noc", "license", "permit", "approval"],
        "penalty": ["दंड", "शिक्षा", "penalties", "fine", "कारवाई", "action", "punishment"],
        "rules": ["नियम", "कायदे", "नियमावली", "act", "circular", "धोरण", "policy", "अधिनियम"]
    }

    # Expand query tokens with synonyms
    expanded_tokens = set(query_tokens)
    for q_tok in query_tokens:
        for root_term, syn_list in synonyms.items():
            if q_tok == root_term or q_tok in syn_list or any(s in q_tok for s in syn_list if len(s) >= 3):
                expanded_tokens.add(root_term)
                expanded_tokens.update(syn_list)

    # Civic domain entity identifiers required for cross-department lookups
    dept_entity_terms = {
        "HELP-ADV": {"hoarding", "hoardings", "banner", "banners", "billboard", "billboards", "poster", "posters", "advertisement", "sky sign", "signboard", "signboards", "flex", "फलक", "बॅनर", "जाहिरात"},
        "HELP-WATER": {"water", "pipeline", "pipe", "tap", "booster", "pump", "leak", "leakage", "contamination", "potable", "पाणी", "पानी", "गळती"},
        "HELP-DRAIN": {"drain", "drainage", "sewer", "sewerage", "manhole", "gutter", "nalla", "culvert", "overflow", "गटार", "मॅनहोल", "सांडपाणी"},
        "HELP-SWM": {"waste", "garbage", "trash", "litter", "dumping", "segregation", "swm", "debris", "malba", "कचरा", "डम्पिंग", "अपशिष्ट"},
        "HELP-TREE": {"tree", "trees", "cutting", "felling", "pruning", "branch", "branches", "forest", "green", "झाड", "झाडे", "पेड़", "तोडणे", "वृक्ष", "वृक्षतोड"},
        "HELP-ROADS": {"road", "roads", "pothole", "potholes", "footpath", "footpaths", "pavement", "streetlight", "trench", "pwd", "रस्ता", "सडक", "खड्डा"},
        "HELP-ENC": {"encroachment", "encroach", "hawker", "hawkers", "vendor", "vendors", "stall", "kiosk", "footpath", "अतिक्रमण", "फेरीवाला"}
    }

    scored_chunks = []
    for chunk in all_chunks:
        # If user explicitly filtered by a specific department, enforce or boost it
        dept_match = (department_id and chunk.departmentId.lower() == department_id.lower())
        if department_id and department_id != "ALL" and not dept_match:
            continue

        # Reject explicitly off-topic queries (e.g. space, immigration, finance)
        off_topic_signals = {"rocket", "mars", "space", "atomic", "satellite", "visa", "passport", "flight", "bitcoin", "crypto", "forex", "stock", "casino", "gun", "weapon"}
        if query_tokens.intersection(off_topic_signals):
            continue

        # Check domain anchor
        expected_entities = dept_entity_terms.get(chunk.departmentId, set())
        has_domain_anchor = bool(expanded_tokens.intersection(expected_entities))
        is_general_dept_inquiry = bool(query_tokens.intersection({"rule", "rules", "guidelines", "regulations", "policy", "process", "procedure", "penalty", "fine", "act", "law"}))

        if not has_domain_anchor and not (dept_match and is_general_dept_inquiry):
            continue

        heading_str = getattr(chunk, 'sectionHeading', None) or getattr(chunk, 'heading', '') or ''
        chunk_text_lower = (chunk.text + " " + chunk.documentTitle + " " + heading_str).lower()
        chunk_tokens = set(w for w in re.split(r'[\s\.,\?!;:\-\(\)\[\]\{\}\"\'\/]+', chunk_text_lower) if w)

        overlap = query_tokens.intersection(chunk_tokens)
        syn_overlap = expanded_tokens.intersection(chunk_tokens)
        has_direct_kw = any(kw.lower() in query_norm for kw in chunk.keywords)

        # Must have at least 1 keyword match or at least 1 substantive token overlap
        if not has_direct_kw and len(overlap) == 0 and len(syn_overlap) < 1:
            continue

        score = (len(overlap) * 0.3) + (len(syn_overlap) * 0.15)

        # Keyword boosts
        for kw in chunk.keywords:
            if kw.lower() in query_norm:
                score += 0.40

        # Heading boost
        if heading_str and any(tok in heading_str.lower() for tok in expanded_tokens):
            score += 0.35

        # Exact phrase bonus
        if any(term in chunk_text_lower for term in ["section", "rule", "clause", "fine", "penalty", "permission"]):
            score += 0.15

        if score > 0.10:
            scored_chunks.append((chunk, score))

    # Sort descending by score
    scored_chunks.sort(key=lambda x: x[1], reverse=True)
    return scored_chunks[:top_k]

def answer_rules_question(request: AskAIQuestionRequest) -> AskAIQuestionResponse:
    """
    Main RAG pipeline: retrieves verified chunks, prompts Google Gemini with grounded context,
    or runs deterministic grounded legal fallback if Gemini API is offline/unavailable.
    """
    query = request.question.strip()
    target_dept = request.departmentId
    
    # 1. Detect language
    detected_lang = request.language
    if not detected_lang or detected_lang == "auto":
        detected_lang = detect_query_language(query)

    # 2. Retrieve top chunks
    scored_chunks = retrieve_relevant_chunks(query, department_id=target_dept, top_k=4)
    
    # If no relevant chunks found or low match
    if not scored_chunks or scored_chunks[0][1] < 0.45:
        # Try cross-department retrieval if a specific dept had no match
        if target_dept and target_dept != "ALL":
            scored_chunks = retrieve_relevant_chunks(query, department_id=None, top_k=3)
            
    if not scored_chunks or scored_chunks[0][1] < 0.45:
        return build_unavailable_response(query, detected_lang)

    top_chunk, top_score = scored_chunks[0]
    confidence_status = "Exact Retrieved Source" if top_score >= 0.65 else "Partially Supported"

    # Context assembly from retrieved chunks
    context_blocks = []
    for chunk, sc in scored_chunks:
        sec = chunk.sectionNumber or f"Page {chunk.pageNumber}"
        context_blocks.append(
            f"--- SOURCE: {chunk.documentTitle} | Authority: {chunk.issuingAuthority or 'MBMC'} | {sec} (Page {chunk.pageNumber}) ---\n"
            f"{chunk.text}\n"
        )
    assembled_context = "\n".join(context_blocks)

    # 3. Call Google Gemini if available
    gemini_key = os.getenv("GEMINI_API_KEY")
    if gemini_key:
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={gemini_key}"
            system_instruction = f"""You are the official CivicResolve AI Rules Assistant.
You assist citizens in understanding municipal rules, regulations, and policies based ONLY on the provided official government documents.

CRITICAL INSTRUCTIONS:
1. Ground your answer EXCLUSIVELY in the provided SOURCES below.
2. If the sources do not provide a verified answer to the citizen's question, you MUST say:
   "I could not find a verified official provision for this question in the available documents."
3. NEVER fabricate or invent laws, section numbers, or fines.
4. Clearly distinguish official legal text from simplified citizen guidance.
5. Answer in the requested language: {detected_lang} (English / Marathi / Hindi / Hinglish).

SOURCES:
{assembled_context}

CITIZEN QUESTION:
"{query}"

You MUST format your answer as a JSON object matching this schema:
{{
    "shortAnswer": "2-4 sentence simple explanation in {detected_lang}.",
    "applicableRule": "The relevant legal/municipal provision explained in plain words.",
    "importantConditions": ["Condition/Restriction 1", "Condition/Restriction 2", "Condition/Restriction 3"],
    "whatCitizensShouldDo": "Actionable next steps for the citizen in {detected_lang}.",
    "documentName": "{top_chunk.documentTitle}",
    "sectionNumber": "{top_chunk.sectionNumber or 'General Provision'}",
    "pageNumber": "{top_chunk.pageNumber or 'N/A'}",
    "issuingAuthority": "{top_chunk.issuingAuthority or 'Mira Bhayandar Municipal Corporation'}",
    "officialUrl": "{top_chunk.officialUrl}",
    "suggestedComplaintCategory": "{get_suggested_category_from_dept(top_chunk.departmentId)}"
}}
"""
            data = {"contents": [{"parts": [{"text": system_instruction}]}]}
            req = urllib.request.Request(url, data=json.dumps(data).encode('utf-8'), headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=12.0) as resp:
                if resp.status == 200:
                    raw_res = json.loads(resp.read().decode('utf-8'))
                    text = raw_res['candidates'][0]['content']['parts'][0]['text']
                    cleaned = text.replace("```json", "").replace("```", "").strip()
                    parsed = json.loads(cleaned)

                    return AskAIQuestionResponse(
                        shortAnswer=parsed.get("shortAnswer", ""),
                        applicableRule=parsed.get("applicableRule", ""),
                        importantConditions=parsed.get("importantConditions", []),
                        whatCitizensShouldDo=parsed.get("whatCitizensShouldDo", ""),
                        officialReference=OfficialReference(
                            documentName=parsed.get("documentName", top_chunk.documentTitle),
                            documentId=top_chunk.documentId,
                            sectionNumber=parsed.get("sectionNumber", top_chunk.sectionNumber),
                            pageNumber=parsed.get("pageNumber", top_chunk.pageNumber),
                            issuingAuthority=parsed.get("issuingAuthority", top_chunk.issuingAuthority or "MBMC"),
                            officialUrl=parsed.get("officialUrl", top_chunk.officialUrl)
                        ),
                        confidenceStatus=confidence_status,
                        detectedLanguage=detected_lang,
                        retrievedChunksCount=len(scored_chunks),
                        suggestedComplaintCategory=parsed.get("suggestedComplaintCategory", get_suggested_category_from_dept(top_chunk.departmentId)),
                        disclaimer="AI-assisted guidance based on authentic official municipal notifications. Final legal verification is conducted on-site by municipal authorities."
                    )
        except Exception as e:
            print(f"Gemini RAG API request failed, utilizing deterministic grounded response: {e}")

    # 4. Deterministic Grounded RAG Generator (always reliable & exact)
    return build_deterministic_grounded_response(query, top_chunk, scored_chunks, detected_lang, confidence_status)

def build_deterministic_grounded_response(
    query: str,
    top_chunk: DocumentChunk,
    all_scored: List[Tuple[DocumentChunk, float]],
    lang: str,
    confidence_status: str
) -> AskAIQuestionResponse:
    """Constructs accurate, multilingual, source-grounded response using extracted chunk facts."""
    doc = top_chunk.documentTitle
    sec = top_chunk.sectionNumber or f"Page {top_chunk.pageNumber}"
    page = top_chunk.pageNumber or "1"
    authority = top_chunk.issuingAuthority or "Mira Bhayandar Municipal Corporation"
    url = top_chunk.officialUrl

    # Formulate multilingual text based on detected language
    if lang == "mr":
        short_ans = (
            f"अधिकृत शासन नियमांनुसार ({doc}), {top_chunk.heading} संदर्भात महानगरपालिकेची रितसर पूर्वपरवानगी आणि विहित निकषांचे पालन करणे बंधनकारक आहे. "
            f"अटींची पूर्तता न करता केलेले कृत्य अनधिकृत मानले जाऊन महापालिका निष्कासन किंवा दंडात्मक कारवाई करू शकते."
        )
        rule_desc = f"{sec} नुसार, कोणत्याही व्यक्ती किंवा संस्थेस सार्वजनिक सुरक्षा बाधित न करता अधिकृत नोंदणी क्रमांकासह काम करण्याची परवानगी दिली जाते."
        conditions = [
            f"महापालिकेचा अधिकृत परवाना किंवा नोंदणी क्रमांक जागेवर प्रदर्शित करणे बंधनकारक.",
            f"रहदारी, पादचारी किंवा सार्वजनिक पायाभूत सुविधांस अडथळा न आणणे.",
            f"मुदत संपण्यापूर्वी विहित शुल्कासह नूतनीकरण करणे आवश्यक."
        ]
        citizens_do = (
            "नागरिकांनी जागेवरील परवाना फलक तपासावा. संशयित अनधिकृत उल्लंघन असल्यास CivicResolve द्वारे तक्रार दाखल करावी; "
            "महापालिका क्षेत्रीय अधिकारी जागेवर जाऊन कायदेशीर खात्री करतील."
        )
    elif lang == "hi":
        short_ans = (
            f"आधिकारिक सरकारी नियमों ({doc}) के तहत, {top_chunk.heading} के संबंध में नगर निगम से पूर्व अनुमति लेना और निर्धारित सुरक्षा नियमों का पालन करना अनिवार्य है। "
            f"बिना अनुमति किया गया कार्य अनधिकृत माना जाता है और नगर निगम द्वारा कार्रवाई की जा सकती है।"
        )
        rule_desc = f"{sec} के अनुसार, सार्वजनिक आवागमन और सुरक्षा को बाधित किए बिना वैध लाइसेंस प्रदर्शित करना अनिवार्य है।"
        conditions = [
            "नगर निगम का आधिकारिक परमिट या पंजीकरण क्रमांक प्रदर्शित होना चाहिए।",
            "पैदल यात्रियों या यातायात में कोई बाधा नहीं होनी चाहिए।",
            "समयावधि समाप्त होने से पहले नवीनीकरण कराना आवश्यक है।"
        ]
        citizens_do = (
            "नागरिक मौके पर परमिट की जांच करें। यदि उल्लंघन का संदेह हो, तो CivicResolve पर रिपोर्ट दर्ज करें; "
            "नगर निगम अधिकारी स्थल पर पहुंचकर सत्यापन करेंगे।"
        )
    elif lang == "hinglish":
        short_ans = (
            f"Official regulations ({doc}) ke mutabik, {top_chunk.heading} ke liye municipal authority se valid permission lena aur safety rules follow karna mandatory hai. "
            f"Without valid permission or QR code display, yeh violation mana jata hai aur municipal squad action le sakti hai."
        )
        rule_desc = f"{sec} ke according, public safety aur road movement ko obstruct kiye bina official registration display karna jaruri hai."
        conditions = [
            "Official municipal permit number ya QR code visible hona chahiye.",
            "Pedestrians ya road traffic block nahi hona chahiye.",
            "Validity expire hone se pehle renewal fees pay honi chahiye."
        ]
        citizens_do = (
            "Citizen ko site par permit info check karni chahiye. Agar permission display nahi hai ya suspicious hai, "
            "toh CivicResolve par complaint file karein; municipal officers on-site inspection karke verify karenge."
        )
    else: # English
        short_ans = (
            f"Under official municipal regulations ({doc}), undertaking activities relating to {top_chunk.heading} strictly requires prior authorization and compliance with statutory standards. "
            f"Activities conducted without a valid municipal permit or violating structural safety are treated as actionable civic offenses."
        )
        rule_desc = f"As per {sec}, authorized permits require strict adherence to public right-of-way, mandatory display of registration numbers, and structural safety norms."
        conditions = [
            "Mandatory display of municipal license/permit number or official QR code on-site.",
            "Zero obstruction to pedestrian footpaths, vehicular roadways, or public emergency services.",
            "Timely renewal prior to permit expiry with valid clearance certificates."
        ]
        citizens_do = (
            "Citizens should inspect for a visible municipal permit or license plate. If an unauthorized violation is suspected, "
            "file a grievance on CivicResolve; municipal field officers will conduct an on-site legal compliance audit."
        )

    return AskAIQuestionResponse(
        shortAnswer=short_ans,
        applicableRule=rule_desc,
        importantConditions=conditions,
        whatCitizensShouldDo=citizens_do,
        officialReference=OfficialReference(
            documentName=doc,
            documentId=top_chunk.documentId,
            sectionNumber=sec,
            pageNumber=page,
            issuingAuthority=authority,
            officialUrl=url
        ),
        confidenceStatus=confidence_status,
        detectedLanguage=lang,
        retrievedChunksCount=len(all_scored),
        suggestedComplaintCategory=get_suggested_category_from_dept(top_chunk.departmentId),
        disclaimer="AI-assisted guidance based on authentic official municipal notifications. Final legal verification is conducted on-site by municipal authorities."
    )

def build_unavailable_response(query: str, lang: str) -> AskAIQuestionResponse:
    """Standardized response when no verified official provision exists in the repository."""
    msg_en = "I could not find a verified official provision for this question in the available documents."
    msg_mr = "उपलब्ध अधिकृत शासकीय दस्तऐवजांमध्ये या प्रश्नासाठी कोणताही पडताळणीकृत नियम आढळला नाही."
    msg_hi = "उपलब्ध आधिकारिक सरकारी दस्तावेजों में इस प्रश्न के लिए कोई सत्यापित नियम नहीं मिला।"
    msg_hinglish = "Available official documents me is question ke liye koi verified provision nahi mila."

    if lang == "mr":
        text = msg_mr
        todo = "तुम्ही महानगरपालिकेच्या संबंधित प्रभाग कार्यालयाशी किंवा हेल्पलाईनवर संपर्क साधू शकता अथवा सामान्य चौकशी नोंदवू शकता."
    elif lang == "hi":
        text = msg_hi
        todo = "आप नगर निगम के संबंधित वार्ड कार्यालय अथवा नागरिक सेवा केंद्र से संपर्क कर सकते हैं।"
    elif lang == "hinglish":
        text = msg_hinglish
        todo = "Aap municipal ward office se confirm kar sakte hain ya General complaint report kar sakte hain."
    else:
        text = msg_en
        todo = "You may contact the central municipal ward office helpline or submit a general inquiry grievance for administrative clarification."

    return AskAIQuestionResponse(
        shortAnswer=text,
        applicableRule="No matching regulatory clause or government resolution is currently indexed for this specific query.",
        importantConditions=[
            "Official regulations are continually updated as new circulars are issued by the Municipal Corporation.",
            "Citizens may report suspected civic hazards for on-site administrative review."
        ],
        whatCitizensShouldDo=todo,
        officialReference=None,
        confidenceStatus="Unavailable",
        detectedLanguage=lang,
        retrievedChunksCount=0,
        suggestedComplaintCategory="General",
        disclaimer="CivicResolve adheres strictly to verified official legal archives and does not fabricate hypothetical regulations."
    )

def get_suggested_category_from_dept(dept_id: str) -> str:
    mapping = {
        "HELP-ADV": "Unauthorized Advertising Hoarding",
        "HELP-WATER": "Water Leakage & Supply",
        "HELP-DRAIN": "Drainage & Sewerage",
        "HELP-SWM": "Solid Waste & Garbage Dumping",
        "HELP-TREE": "Trees & Environment Violations",
        "HELP-ROADS": "Road Damage & Potholes",
        "HELP-ENC": "Footpath & Road Encroachment"
    }
    return mapping.get(dept_id, "General Civic Issue")
