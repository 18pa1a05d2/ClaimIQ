
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from app.database.dependencies import get_db
from sqlalchemy.orm import Session
from app.models.claim import Claims
from app.models.claim_analysis import Claim_Analysis
from app.models.policy import Policy
from app.models.customer import Customers
from app.models.claim_document import ClaimDocument
from app.schemas.claim import ClaimCreate, ClaimUpdate
import os
import shutil
import uuid
from app.services.document_processing.document_service import extract_document_text
from app.agents.document_agent import extract_claim_information
from app.agents.eligibility_agent import evaluate_eligibility
from app.models.policy import Policy

router = APIRouter()
UPLOAD_DIR = "uploads/claims"

@router.get("/claims")
def get_all_claims(db: Session = Depends(get_db)):
    claims = db.query(Claims).all()
    return claims

@router.get("/claims/{id}")
def get_claims_by_id(id: int, db: Session = Depends(get_db)):
    claim = db.query(Claims).filter(Claims.claims_id== id).first()
    if claim:
        return claim
    return "Claim with this ID doesn't exist"

@router.post("/claims")
def submit_claim(claim: ClaimCreate, db: Session = Depends(get_db)):
    db.add(Claims(**claim.model_dump()))
    db.commit()
    return "claim added succesfully"

@router.put("/claims/{id}")
def update_claim(id: int ,updateClaim: ClaimUpdate, db: Session = Depends(get_db)):
    claim = db.query(Claims).filter(Claims.claims_id== id).first()
    if claim:
        claim.policy_id = updateClaim.policy_id
        claim.claim_number = updateClaim.claim_number
        claim.claim_amount = updateClaim.claim_amount
        claim.incident_date = updateClaim.incident_date
        claim.description = updateClaim.description
        claim.status = updateClaim.status
        db.commit()
        return "Product Updated successfully"
    return "Claim ID doesn't exists n DB"


@router.post("/claims/{id}/documents")
def upload_claim_document(
    id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):

    # 1. Check whether claim exists
    claim = db.query(Claims).filter(
        Claims.claims_id == id
    ).first()

    if not claim:
        raise HTTPException(
            status_code=404,
            detail="Claim not found"
        )

    # 2. Create directory
    claim_dir = os.path.join(UPLOAD_DIR, str(id))
    os.makedirs(claim_dir, exist_ok=True)

    # 3. Generate unique filename
    extension = os.path.splitext(file.filename)[1]
    unique_filename = f"{uuid.uuid4()}{extension}"

    # 4. Save physical file
    file_path = os.path.join(claim_dir, unique_filename)

    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # 5. Save document metadata in database
        new_document = ClaimDocument(
            claim_id=id,
            document_name=file.filename,
            document_type=file.content_type or "application/octet-stream",
            storage_uri=file_path
        )

        db.add(new_document)
        db.commit()

    except Exception:
        db.rollback()

        if os.path.exists(file_path):
            os.remove(file_path)

        raise HTTPException(
            status_code=500,
            detail="Document upload failed"
        )

    finally:
        file.file.close()

    return {
        "message": "Document uploaded successfully",
        "document_id": new_document.document_id,
        "claim_id": id,
        "filename": file.filename
    }

@router.post("/claims/{id}/process")
def process_claim(
    id: int,
    db: Session = Depends(get_db)
):

    # 1. Check whether claim exists
    claim = db.query(Claims).filter(
        Claims.claims_id == id
    ).first()

    if not claim:
        raise HTTPException(
            status_code=404,
            detail="Claim not found"
        )
    policy = db.query(Policy).filter(
    Policy.policy_id == claim.policy_id
    ).first()

    if not policy:
        raise HTTPException(
            status_code=404,
            detail="Policy not found for this claim"
        )
    claim.processing_status = "PROCESSING"
    db.commit()
    # 2. Retrieve all documents attached to this claim
    documents = db.query(ClaimDocument).filter(
        ClaimDocument.claim_id == id
    ).all()

    if not documents:
        raise HTTPException(
            status_code=400,
            detail="No documents attached to this claim"
        )

    # 3. Extract text from each document
    extracted_documents = []

    try:

        for document in documents:

            file_path = document.storage_uri

            # Check whether physical file exists
            if not os.path.exists(file_path):
                raise HTTPException(
                    status_code=404,
                    detail=f"Document file not found: {document.document_name}"
                )

            extracted_pages = extract_document_text(file_path)

            extracted_documents.append({
                "document_id": document.document_id,
                "document_name": document.document_name,
                "extracted_pages": extracted_pages
            })
        # 5. Send extracted documents to LLM
        llm_response = extract_claim_information(
            extracted_documents
        )

        # 6. Convert Pydantic response into dictionary
        analysis_data = llm_response.model_dump(mode="json")

        # 7. Save LLM response in claim_analysis table
        new_analysis = Claim_Analysis(
            claim_id=id,
            agent_name="DocumentAgent",
            analysis_result=analysis_data,
            confidence_score=None
        )

        db.add(new_analysis)

        # 8. Prepare input for Eligibility Agent
        print("Rag call started")
        policy_details = {
            "policy_id": policy.policy_id,
            "policy_number": policy.policy_number,
            "policy_type": policy.policy_type,
            "coverage_amount": float(policy.coverage_amount),
            "start_date": str(policy.start_date),
            "end_date": str(policy.end_date),
            "status": policy.status
        }
        eligibility_input = {
            "claim_id": claim.claims_id,
            "claim_number": claim.claim_number,
            "claim_amount": claim.claim_amount,
            "incident_date": str(claim.incident_date),
            "description": claim.description,
            "extracted_documents": analysis_data,
            "policy_details": policy_details
        }

        # 9. Call Eligibility Agent (RAG)
        eligibility_result = evaluate_eligibility(
            eligibility_input, policy_details
        )

        # 10. Convert Eligibility Result into JSON-compatible dictionary
        if hasattr(eligibility_result, "model_dump"):
            eligibility_data = eligibility_result.model_dump(mode="json")
        else:
            eligibility_data = {"result": eligibility_result}

        eligibility_analysis = Claim_Analysis(
            claim_id=id,
            agent_name="EligibilityAgent",
            analysis_result=eligibility_data,
            confidence_score=None
        )

        db.add(eligibility_analysis)

        db.commit()
    except Exception as e:

        # 6. Mark processing as failed
        db.rollback()

        claim.processing_status = "FAILED"
        db.commit()

        raise HTTPException(
            status_code=500,
            detail=f"Document processing failed: {str(e)}"
        )


    # 4. Return extracted information
    print("Updating the status to COMPLETED")
    claim.processing_status = "COMPLETED"
    db.commit()
    return {
        "claim_id": id,
        "status": "COMPLETED",
        "message": "Document extraction completed successfully",
        "documents_processed": len(extracted_documents),
        "documents": extracted_documents
    }

@router.get("/claims/{id}/process")
def get_claim_processing_status(
    id: int,
    db: Session = Depends(get_db)
):

    # 1. Check whether claim exists
    claim = db.query(Claims).filter(
        Claims.claims_id == id
    ).first()

    if not claim:
        raise HTTPException(
            status_code=404,
            detail="Claim not found"
        )

    # 2. Return processing status
    return {
        "claim_id": id,
        "claim_number": claim.claim_number,
        "processing_status": claim.processing_status,
        "message": "Claim processing status retrieved successfully"
    }

