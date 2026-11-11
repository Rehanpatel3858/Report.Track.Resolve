import os
import sys

# Ensure backend path is on sys.path
sys.path.insert(0, os.path.abspath('backend'))

from app.schemas.all_schemas import AskAIQuestionRequest
from app.services.rag_service import answer_rules_question
from app.services.eligibility_service import evaluate_eligibility
from app.services.document_processor import chunk_document_content
from app.data.help_data import help_departments_db, help_documents_db, document_chunks_db

def test_suite():
    print("=" * 60)
    print("RUNNING CIVICRESOLVE AI RULES ASSISTANT VERIFICATION SUITE")
    print("=" * 60)

    # TEST 1: English Query - Hoardings
    print("\n--- TEST 1: English Hoardings Query ---")
    req1 = AskAIQuestionRequest(
        question="What are the rules regarding unauthorized roadside hoardings and permissions?",
        departmentId="HELP-ADV",
        language="en"
    )
    res1 = answer_rules_question(req1)
    print(f"Confidence: {res1.confidenceStatus}")
    print(f"Short Answer: {res1.shortAnswer[:120]}...")
    print(f"Official Ref: {res1.officialReference.documentName} | {res1.officialReference.sectionNumber} | Page {res1.officialReference.pageNumber}")
    assert res1.confidenceStatus in ["Exact Retrieved Source", "High", "Medium"]
    assert res1.officialReference.sectionNumber is not None
    assert res1.officialReference.pageNumber is not None
    print("✓ TEST 1 PASSED")

    # TEST 2: Marathi Query - Tree Cutting
    print("\n--- TEST 2: Marathi Tree Cutting Query ---")
    req2 = AskAIQuestionRequest(
        question="झाड कापण्यासाठी महापालिकेची पूर्वपरवानगी आवश्यक आहे का आणि नियम काय आहेत?",
        departmentId="HELP-TREE",
        language="mr"
    )
    res2 = answer_rules_question(req2)
    print(f"Confidence: {res2.confidenceStatus}")
    print(f"Short Answer: {res2.shortAnswer[:120]}...")
    print(f"Official Ref: {res2.officialReference.documentName} | {res2.officialReference.sectionNumber}")
    assert res2.confidenceStatus in ["Exact Retrieved Source", "High", "Medium"]
    assert "वृक्ष" in res2.shortAnswer or "परवानगी" in res2.shortAnswer or "Tree" in res2.officialReference.documentName
    print("✓ TEST 2 PASSED")

    # TEST 3: Hindi Query - Solid Waste Segregation
    print("\n--- TEST 3: Hindi Solid Waste Management Query ---")
    req3 = AskAIQuestionRequest(
        question="कचरा अलग-अलग करने और फेंकने के नियम क्या हैं?",
        departmentId="HELP-SWM",
        language="hi"
    )
    res3 = answer_rules_question(req3)
    print(f"Confidence: {res3.confidenceStatus}")
    print(f"Short Answer: {res3.shortAnswer[:120]}...")
    print(f"Official Ref: {res3.officialReference.documentName} | {res3.officialReference.sectionNumber}")
    assert res3.confidenceStatus in ["Exact Retrieved Source", "High", "Medium"]
    assert "अपशिष्ट" in res3.shortAnswer or "कचरा" in res3.shortAnswer or "Solid Waste" in res3.officialReference.documentName
    print("✓ TEST 3 PASSED")

    # TEST 4: Hinglish Query - Encroachment / Construction
    print("\n--- TEST 4: Hinglish Encroachment Query ---")
    req4 = AskAIQuestionRequest(
        question="Kya shopkeeper footpath par saman rakh sakta hai?",
        departmentId="HELP-ENC",
        language="hinglish"
    )
    res4 = answer_rules_question(req4)
    print(f"Confidence: {res4.confidenceStatus}")
    print(f"Short Answer: {res4.shortAnswer[:120]}...")
    print(f"Official Ref: {res4.officialReference.documentName} | {res4.officialReference.sectionNumber}")
    assert res4.confidenceStatus in ["Exact Retrieved Source", "High", "Medium", "Partially Supported"]
    print("✓ TEST 4 PASSED")

    # TEST 5: Unrelated Query - Strict Hallucination Guard
    print("\n--- TEST 5: Unrelated Query (No Fake Law) ---")
    req5 = AskAIQuestionRequest(
        question="How do I apply for a commercial rocket launch license to Mars with atomic propulsion?",
        departmentId="HELP-ADV",
        language="en"
    )
    res5 = answer_rules_question(req5)
    print(f"Confidence: {res5.confidenceStatus}")
    print(f"Short Answer: {res5.shortAnswer}")
    assert "could not find a verified official provision" in res5.shortAnswer.lower()
    assert res5.confidenceStatus == "Unavailable"
    print("✓ TEST 5 PASSED: Strict non-hallucination guard verified!")

    # TEST 6: Pre-Complaint Diagnostic Check
    print("\n--- TEST 6: Diagnostic Eligibility Checker ---")
    diag_res = evaluate_eligibility(
        department_id="HELP-ADV",
        answers={
            "adv_q1": "yes_commercial",
            "adv_q2": "no_permit",
            "adv_q3": "safety_hazard"
        }
    )
    print(f"Identified Issue: {diag_res.identifiedIssue}")
    print(f"Evidence Checklist: {diag_res.requiredEvidence}")
    print(f"Draft Complaint: {diag_res.draftDescription[:100]}...")
    assert "Unauthorized" in diag_res.identifiedIssue or "Hoarding" in diag_res.identifiedIssue or "Commercial" in diag_res.identifiedIssue
    assert len(diag_res.requiredEvidence) >= 2
    assert len(diag_res.draftDescription) > 20
    print("✓ TEST 6 PASSED")

    # TEST 7: Chunking & Page Preserving Extractor
    print("\n--- TEST 7: PDF Text Chunking Engine ---")
    sample_text = """
    MIRA BHAYANDAR MUNICIPAL CORPORATION
    REGULATION FOR ADVERTISEMENT HOARDINGS 2026
    
    Section 1: Short Title and Commencement
    These regulations shall be called the Mira Bhayandar Sky Sign and Display Regulations.
    
    Section 2: Definitions
    Sky sign means any sign, banner, hoarding, or illuminated board visible from public streets.
    
    Section 3: Mandatory Prior Permission
    No person shall erect, exhibit, fix, or retain upon or over any land or building any sky sign or advertisement without the written permission of the Municipal Commissioner.
    Any hoarding displayed without permission shall be deemed unauthorized.
    """
    pages_data = [{"page": 1, "text": sample_text}]
    chunks = chunk_document_content(
        document_id="DOC-TEST-001",
        department_id="HELP-ADV",
        document_title="Test Regulations",
        official_url="https://mbmc.gov.in/test.pdf",
        issuing_authority="Mira Bhayandar Municipal Corporation",
        pages_data=pages_data,
        chunk_size_words=200,
        overlap_words=30
    )
    print(f"Generated {len(chunks)} chunks from sample text")
    assert len(chunks) >= 1
    assert str(chunks[0].pageNumber) == "1"
    assert chunks[0].documentId == "DOC-TEST-001"
    print(f"Chunk 1 Heading: {chunks[0].heading}")
    print("✓ TEST 7 PASSED")

    # TEST 8: Department & Document Database Integrity
    print("\n--- TEST 8: 7 Core Departments & Database Integrity ---")
    print(f"Total Departments: {len(help_departments_db)}")
    print(f"Total Documents: {len(help_documents_db)}")
    print(f"Total Vector Chunks: {len(document_chunks_db)}")
    assert len(help_departments_db) == 7
    assert len(help_documents_db) >= 9
    assert len(document_chunks_db) >= 12
    for dept in help_departments_db:
        assert dept.aiSummary is not None
        assert len(dept.importantRegulations) > 0
        assert len(dept.permissions) > 0
        print(f"  • {dept.id} ({dept.code}): {dept.name} -> {len(dept.importantRegulations)} regulations, summary verified.")
    print("✓ TEST 8 PASSED")

    print("\n" + "=" * 60)
    print("ALL 8 VERIFICATION TESTS PASSED SUCCESSFULLY!")
    print("=" * 60)

if __name__ == "__main__":
    test_suite()
