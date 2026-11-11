"""
Document Processor Service for CivicResolve AI Knowledge Base.
Extracts text from official PDFs, parses sections and page numbers,
chunks content for RAG, and generates citizen-friendly summaries.
"""

import os
import re
import json
from io import BytesIO
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime, timezone
from pypdf import PdfReader
from app.schemas.all_schemas import DocumentChunk

def extract_text_from_pdf_bytes(pdf_bytes: bytes) -> List[Dict[str, Any]]:
    """
    Extracts text page by page from raw PDF bytes.
    Returns list of dicts: [{"page": 1, "text": "...", "headings": [...]}, ...]
    """
    pages_data = []
    try:
        reader = PdfReader(BytesIO(pdf_bytes))
        total_pages = len(reader.pages)
        for i, page in enumerate(reader.pages):
            page_num = i + 1
            extracted = page.extract_text() or ""
            # Basic cleanup of extra linebreaks and spaces
            cleaned_text = re.sub(r'[ \t]+', ' ', extracted)
            cleaned_text = re.sub(r'\n\s*\n+', '\n\n', cleaned_text).strip()
            
            # Simple heading heuristic: lines that look like Section, Clause, Rule, or all caps
            headings = []
            for line in cleaned_text.split('\n')[:8]:
                line_str = line.strip()
                if re.match(r'^(section|rule|clause|notification|chapter|भाग|कलम|नियम)\s+[\d\w\.\-]+', line_str, re.I):
                    headings.append(line_str)
                elif line_str.isupper() and 4 < len(line_str) < 60:
                    headings.append(line_str)
            
            pages_data.append({
                "page": page_num,
                "text": cleaned_text,
                "headings": headings
            })
    except Exception as e:
        print(f"Error reading PDF bytes: {e}")
        
    return pages_data

def chunk_document_content(
    document_id: str,
    department_id: str,
    document_title: str,
    official_url: str,
    issuing_authority: str,
    pages_data: List[Dict[str, Any]],
    chunk_size_words: int = 250,
    overlap_words: int = 40
) -> List[DocumentChunk]:
    """
    Splits document pages into semantic chunks while maintaining page number,
    heading, and section metadata for grounded RAG citation.
    """
    chunks: List[DocumentChunk] = []
    chunk_counter = 1

    for p in pages_data:
        page_num = str(p["page"])
        page_text = p["text"]
        primary_heading = p["headings"][0] if p.get("headings") else f"Page {page_num} Overview"

        if not page_text.strip():
            continue

        words = page_text.split()
        if len(words) <= chunk_size_words:
            # Entire page fits in one chunk
            sec_match = re.search(r'(section|clause|rule|कलम|नियम)\s+([\d\w\.\-]+)', page_text, re.I)
            sec_num = sec_match.group(0) if sec_match else f"Section on Page {page_num}"
            
            keywords = extract_keywords(page_text)
            chunks.append(DocumentChunk(
                chunkId=f"CHK-{document_id}-P{page_num}-C{chunk_counter}",
                documentId=document_id,
                departmentId=department_id,
                documentTitle=document_title,
                pageNumber=page_num,
                sectionNumber=sec_num,
                heading=primary_heading,
                text=page_text,
                keywords=keywords,
                officialUrl=official_url,
                issuingAuthority=issuing_authority
            ))
            chunk_counter += 1
        else:
            # Slide window with overlap
            i = 0
            sub_idx = 1
            while i < len(words):
                chunk_words = words[i:i + chunk_size_words]
                chunk_text = " ".join(chunk_words)
                sec_match = re.search(r'(section|clause|rule|कलम|नियम)\s+([\d\w\.\-]+)', chunk_text, re.I)
                sec_num = sec_match.group(0) if sec_match else f"Section on Page {page_num}"
                
                keywords = extract_keywords(chunk_text)
                chunks.append(DocumentChunk(
                    chunkId=f"CHK-{document_id}-P{page_num}-C{chunk_counter}_{sub_idx}",
                    documentId=document_id,
                    departmentId=department_id,
                    documentTitle=document_title,
                    pageNumber=page_num,
                    sectionNumber=sec_num,
                    heading=primary_heading,
                    text=chunk_text,
                    keywords=keywords,
                    officialUrl=official_url,
                    issuingAuthority=issuing_authority
                ))
                sub_idx += 1
                i += (chunk_size_words - overlap_words)
            chunk_counter += 1

    return chunks

def extract_keywords(text: str) -> List[str]:
    """Extracts prominent domain keywords for fast lexical index matching."""
    text_lower = text.lower()
    common_terms = [
        "hoarding", "advertisement", "banner", "poster", "sky sign", "permission", "license",
        "qr code", "structural stability", "water supply", "pipeline", "leakage", "contamination",
        "booster pump", "illegal connection", "drainage", "sewerage", "manhole", "overflow",
        "solid waste", "garbage", "segregation", "wet waste", "dry waste", "littering", "dumping",
        "debris", "tree cutting", "tree felling", "pruning", "tree officer", "air pollution",
        "noise pollution", "pothole", "footpath", "pwd", "road damage", "streetlight", "encroachment",
        "hawker", "non-vending zone", "unauthorized structure", "demolition", "fine", "penalty"
    ]
    found = [term for term in common_terms if term in text_lower]
    return list(set(found))[:8]

def generate_document_ai_summary(
    title: str,
    department_name: str,
    issuing_authority: str,
    extracted_text: str
) -> Dict[str, Any]:
    """
    Calls Google Gemini (or uses structured legal fallback) to create citizen-friendly
    summaries, key regulations, permissions, restrictions, and penalties.
    """
    gemini_key = os.getenv("GEMINI_API_KEY")
    if gemini_key and len(extracted_text.strip()) > 50:
        try:
            import urllib.request
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={gemini_key}"
            
            prompt = f"""You are a municipal legal expert assisting citizens in understanding official government regulations.
Analyze this official municipal document:
Title: {title}
Department: {department_name}
Authority: {issuing_authority}
Document Text Excerpt:
{extracted_text[:4000]}

Generate a citizen-friendly analysis in simple language.
Return ONLY a valid JSON object matching this schema:
{{
    "aiSummary": "2-3 sentences explaining what this document regulates in plain English.",
    "aiSummary_mr": "2-3 sentences explaining this in Marathi (मराठी).",
    "aiSummary_hi": "2-3 sentences explaining this in Hindi (हिंदी).",
    "keyRegulations": ["Rule 1...", "Rule 2...", "Rule 3..."],
    "permissions": ["Permitted activity 1...", "Permitted activity 2..."],
    "restrictions": ["Restriction or prohibited activity 1...", "Restriction 2..."],
    "citizenResponsibilities": ["Citizen duty 1...", "Citizen duty 2..."],
    "penalties": ["Penalty or action for violation 1...", "Penalty 2..."]
}}
"""
            data = {"contents": [{"parts": [{"text": prompt}]}]}
            req = urllib.request.Request(url, data=json.dumps(data).encode('utf-8'), headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=12.0) as resp:
                if resp.status == 200:
                    raw_res = json.loads(resp.read().decode('utf-8'))
                    text = raw_res['candidates'][0]['content']['parts'][0]['text']
                    cleaned = text.replace("```json", "").replace("```", "").strip()
                    parsed = json.loads(cleaned)
                    return parsed
        except Exception as e:
            print(f"Gemini document summary call failed: {e}")

    # Deterministic domain fallback based on title and department
    return {
        "aiSummary": f"This official notification from {issuing_authority} sets statutory rules and safety requirements regarding {department_name}. It specifies permissible boundaries, mandatory municipal licenses, and inspection standards.",
        "aiSummary_mr": f"{issuing_authority} द्वारे जारी करण्यात आलेली ही अधिकृत नियमावली {department_name} संदर्भातील वैधानिक निकष आणि सुरक्षा नियम स्पष्ट करते.",
        "aiSummary_hi": f"{issuing_authority} द्वारा जारी यह आधिकारिक नियमावली {department_name} से संबंधित कानूनी नियम और सुरक्षा मानक निर्धारित करती है।",
        "keyRegulations": [
            "Mandatory prior registration and municipal sanction before undertaking activity.",
            "Display of valid license or registration number visible on site.",
            "Compliance with public safety and right-of-way boundaries."
        ],
        "permissions": [
            "Legally sanctioned activities with active municipal authorization and fee receipt.",
            "Pre-approved maintenance within designated schedule hours."
        ],
        "restrictions": [
            "Strict prohibition of activity obstructing traffic, pedestrians, or public services.",
            "No unauthorized display, connection, excavation, or alteration without prior approval."
        ],
        "citizenResponsibilities": [
            "Verify official license information or permit boards at the site.",
            "Report suspected unpermitted or hazardous activities to the municipal department."
        ],
        "penalties": [
            "Confiscation of unauthorized materials or disconnection of illegal utility taps.",
            "Levying of compounding spot fines and demolition/removal costs recovered from violators."
        ]
    }

