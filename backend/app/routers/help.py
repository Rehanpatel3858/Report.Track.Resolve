from datetime import datetime
from pathlib import Path
from typing import List, Optional, Dict, Any
from fastapi import APIRouter, HTTPException, Depends, Query, UploadFile, File, Form
from app.schemas.all_schemas import (
    HelpDepartment, HelpDepartmentCreate, HelpDepartmentUpdate,
    HelpDocument, HelpDocumentCreate, HelpDocumentUpdate, HelpFAQ,
    AskAIQuestionRequest, AskAIQuestionResponse,
    EligibilityCheckRequest, EligibilityCheckResponse,
    DocumentChunk, User
)
from app.data.demo_data import (
    get_help_departments, get_help_department_by_id,
    create_help_department, update_help_department, delete_help_department,
    get_help_documents, get_help_document_by_id,
    create_help_document, update_help_document, delete_help_document,
    get_help_faqs, find_rules_for_category,
    get_all_document_chunks, get_document_chunks,
    add_document_chunks, delete_document_chunks
)
from app.services.rag_service import answer_rules_question
from app.services.eligibility_service import DEPARTMENT_DIAGNOSTICS, evaluate_eligibility
from app.services.document_processor import (
    extract_text_from_pdf_bytes, chunk_document_content, generate_document_ai_summary
)
from app.routers.auth import get_current_admin

router = APIRouter()

# ----------------- PUBLIC ENDPOINTS -----------------

@router.get("/departments", response_model=List[HelpDepartment])
def list_departments(search: Optional[str] = None):
    departments = get_help_departments(include_inactive=False)
    if search:
        s = search.lower()
        departments = [
            d for d in departments 
            if s in d.name.lower() or s in (d.name_mr or "").lower() or s in (d.name_hi or "").lower() or s in d.description.lower() or any(s in t.lower() for t in d.topics)
        ]
    return departments

@router.get("/departments/{department_id}")
def get_department_detail(department_id: str):
    dept = get_help_department_by_id(department_id)
    if not dept:
        raise HTTPException(status_code=404, detail="Department not found")
    docs = get_help_documents(department_id=dept.id)
    faqs = get_help_faqs(department_id=dept.id)
    return {
        "department": dept,
        "documents": docs,
        "faqs": faqs,
        "document_count": len(docs)
    }

@router.get("/departments/{department_id}/diagnostics")
def get_department_diagnostics(department_id: str):
    dept = get_help_department_by_id(department_id)
    dept_id = dept.id if dept else department_id.upper()
    diag = DEPARTMENT_DIAGNOSTICS.get(dept_id)
    if not diag:
        diag = DEPARTMENT_DIAGNOSTICS["HELP-ROADS"]
    return {
        "departmentId": dept_id,
        "departmentName": dept.name if dept else "Civic Department",
        "icon": dept.icon if dept else "🏛️",
        "diagnostic": diag
    }

@router.post("/check-eligibility", response_model=EligibilityCheckResponse)
def check_eligibility_endpoint(req: EligibilityCheckRequest):
    return evaluate_eligibility(req.departmentId, req.answers)

@router.post("/ask-ai", response_model=AskAIQuestionResponse)
def ask_ai_rules_endpoint(req: AskAIQuestionRequest):
    if not req.question or not req.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty.")
    return answer_rules_question(req)

@router.get("/documents", response_model=List[HelpDocument])
def search_documents(
    q: Optional[str] = Query(None, description="Free text search query"),
    departmentId: Optional[str] = Query(None, description="Filter by department ID"),
    category: Optional[str] = Query(None, description="Filter by document or complaint category"),
    language: Optional[str] = Query(None, description="Filter by language"),
    status: Optional[str] = Query(None, description="Filter by document status")
):
    return get_help_documents(
        query=q,
        department_id=departmentId,
        category=category,
        language=language,
        status=status
    )

@router.get("/documents/{document_id}", response_model=HelpDocument)
def get_document_by_id(document_id: str):
    doc = get_help_document_by_id(document_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Help document not found")
    return doc

@router.get("/faqs", response_model=List[HelpFAQ])
def list_faqs(departmentId: Optional[str] = None):
    return get_help_faqs(department_id=departmentId)

@router.get("/rules-for-complaint")
def get_rules_for_complaint(
    category: Optional[str] = Query(None, description="Selected complaint category or description snippet")
):
    if not category:
        category = "Road"
    return find_rules_for_category(category)

# ----------------- ADMIN ENDPOINTS -----------------

@router.get("/admin/all-departments", response_model=List[HelpDepartment], dependencies=[Depends(get_current_admin)])
def admin_list_all_departments():
    return get_help_departments(include_inactive=True)

@router.post("/admin/departments", response_model=HelpDepartment, dependencies=[Depends(get_current_admin)])
def admin_create_department(dept_in: HelpDepartmentCreate):
    created = create_help_department(dept_in.model_dump())
    return created

@router.put("/admin/departments/{department_id}", response_model=HelpDepartment, dependencies=[Depends(get_current_admin)])
def admin_update_department(department_id: str, dept_in: HelpDepartmentUpdate):
    updated = update_help_department(department_id, dept_in.model_dump(exclude_unset=True))
    if not updated:
        raise HTTPException(status_code=404, detail="Department not found")
    return updated

@router.delete("/admin/departments/{department_id}", dependencies=[Depends(get_current_admin)])
def admin_delete_department(department_id: str):
    success = delete_help_department(department_id)
    if not success:
        raise HTTPException(status_code=404, detail="Department not found")
    return {"message": f"Department {department_id} successfully deleted"}

@router.post("/admin/documents", response_model=HelpDocument, dependencies=[Depends(get_current_admin)])
def admin_create_document(doc_in: HelpDocumentCreate):
    created = create_help_document(doc_in.model_dump())
    return created

@router.put("/admin/documents/{document_id}", response_model=HelpDocument, dependencies=[Depends(get_current_admin)])
def admin_update_document(document_id: str, doc_in: HelpDocumentUpdate):
    updated = update_help_document(document_id, doc_in.model_dump(exclude_unset=True))
    if not updated:
        raise HTTPException(status_code=404, detail="Help document not found")
    return updated

@router.delete("/admin/documents/{document_id}", dependencies=[Depends(get_current_admin)])
def admin_delete_document(document_id: str):
    success = delete_help_document(document_id)
    if not success:
        raise HTTPException(status_code=404, detail="Help document not found")
    return {"message": f"Document {document_id} successfully deleted"}

@router.get("/admin/documents/{document_id}/chunks", response_model=List[DocumentChunk], dependencies=[Depends(get_current_admin)])
def admin_get_document_chunks(document_id: str):
    return get_document_chunks(document_id)

@router.post("/admin/documents/{document_id}/generate-summary", response_model=HelpDocument, dependencies=[Depends(get_current_admin)])
def admin_regenerate_summary(document_id: str):
    doc = get_help_document_by_id(document_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
        
    chunks = get_document_chunks(document_id)
    joined_text = doc.extractedText or " ".join([c.text for c in chunks])
    summary_data = generate_document_ai_summary(doc.title, doc.departmentName, doc.issuingAuthority, joined_text)
    
    updated = update_help_document(document_id, {
        "aiSummary": summary_data.get("aiSummary", doc.aiSummary),
        "keyRegulations": summary_data.get("keyRegulations", doc.keyRegulations),
        "restrictions": summary_data.get("restrictions", doc.restrictions),
        "penalties": summary_data.get("penalties", doc.penalties),
        "verificationStatus": "Pending Verification"
    })
    return updated

@router.post("/admin/documents/{document_id}/verify", response_model=HelpDocument, dependencies=[Depends(get_current_admin)])
def admin_verify_document_summary(document_id: str, payload: Dict[str, Any]):
    doc = get_help_document_by_id(document_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
        
    status = payload.get("verificationStatus", "Verified")
    updated = update_help_document(document_id, {
        "verificationStatus": status,
        "lastVerifiedDate": datetime.now().strftime("%Y-%m-%d")
    })
    return updated

@router.post("/admin/upload-pdf", response_model=HelpDocument, dependencies=[Depends(get_current_admin)])
async def admin_upload_pdf(
    file: UploadFile = File(...),
    departmentId: str = Form(...),
    title: str = Form(...),
    title_mr: Optional[str] = Form(""),
    title_hi: Optional[str] = Form(""),
    category: str = Form("Policy / Notification"),
    issuingAuthority: str = Form("Mira Bhayandar Municipal Corporation"),
    publicationDate: Optional[str] = Form(None),
    relatedCategories: Optional[str] = Form("")
):
    safe_name = Path(file.filename or "").name
    if not safe_name.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    max_bytes = 20 * 1024 * 1024  # 20 MB limit
    pdf_bytes = await file.read()
    if len(pdf_bytes) > max_bytes:
        raise HTTPException(status_code=413, detail="Uploaded PDF exceeds 20 MB maximum size.")
    pages_data = extract_text_from_pdf_bytes(pdf_bytes)
    
    full_text = "\n\n".join([f"--- Page {p['page']} ---\n" + p['text'] for p in pages_data])
    
    dept = get_help_department_by_id(departmentId)
    dept_name = dept.name if dept else "Civic Department"
    doc_prefix = dept.code.upper() if dept else "DOC"
    
    doc_id = f"DOC-{doc_prefix}-{len(get_help_documents()) + 1:03d}"
    
    # Generate initial AI summary
    summary_data = generate_document_ai_summary(title, dept_name, issuingAuthority, full_text[:4000])

    related_cats = [c.strip() for c in (relatedCategories or "").split(",") if c.strip()]
    
    # Create document record
    doc_record = create_help_document({
        "documentId": doc_id,
        "departmentId": departmentId,
        "title": title,
        "title_mr": title_mr,
        "title_hi": title_hi,
        "description": summary_data.get("aiSummary", f"Official {dept_name} regulatory document issued by {issuingAuthority}."),
        "category": category,
        "officialUrl": f"/documents/{safe_name}",
        "documentType": "PDF",
        "language": "English",
        "issuingAuthority": issuingAuthority,
        "publicationDate": publicationDate or datetime.now().strftime("%Y-%m-%d"),
        "lastVerifiedDate": datetime.now().strftime("%Y-%m-%d"),
        "status": "Active",
        "verificationStatus": "Pending Verification",
        "relatedComplaintCategories": related_cats,
        "aiSummary": summary_data.get("aiSummary", ""),
        "keyRegulations": summary_data.get("keyRegulations", []),
        "restrictions": summary_data.get("restrictions", []),
        "penalties": summary_data.get("penalties", []),
        "extractedText": full_text[:12000],
        "chunksCount": 0
    })
    
    # Chunk document for RAG vector retrieval
    chunks = chunk_document_content(
        document_id=doc_id,
        department_id=departmentId,
        document_title=title,
        official_url=f"/documents/{safe_name}",
        issuing_authority=issuingAuthority,
        pages_data=pages_data
    )
    add_document_chunks(chunks)
    update_help_document(doc_id, {"chunksCount": len(chunks)})
    
    doc_record.chunksCount = len(chunks)
    return doc_record
