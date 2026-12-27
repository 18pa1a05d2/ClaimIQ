
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from app.database.dependencies import get_db
from sqlalchemy.orm import Session
from app.models.claim import Claims
from app.models.claim_analysis import Claim_Analysis
from app.models.policy import Policy
from app.models.customer import Customers
from app.models.claim_document import ClaimDocument
from app.schemas.claim import ClaimCreate, ClaimUpdate, HumanReviewRequest
import os
import shutil
import uuid
from app.services.document_processing.document_service import extract_document_text
from app.agents.document_agent import extract_claim_information
from app.agents.eligibility_agent import evaluate_eligibility
from app.models.policy import Policy
from app.agents.fraud_detection_agent import detect_fraud
from app.agents.claim_assessment_agent import assess_claim
from app.workflows.claim_workflow import ClaimWorkFlow
from langgraph.types import Command
import traceback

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

    documents = db.query(ClaimDocument).filter(
        ClaimDocument.claim_id == id
    ).all()

    if not documents:
        raise HTTPException(
            status_code=400,
            detail="No documents attached to this claim"
        )


    try:

        # 4. Update processing status
        claim.processing_status = "PROCESSING"
        db.commit()

        extracted_documents = []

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

        # 6. Prepare policy details
        policy_details = {
            "policy_id": policy.policy_id,
            "policy_number": policy.policy_number,
            "policy_type": policy.policy_type,
            "coverage_amount": float(policy.coverage_amount),
            "start_date": str(policy.start_date),
            "end_date": str(policy.end_date),
            "status": policy.status
        }

        # 7. Prepare claim details
        claim_details = {
            "claim_id": claim.claims_id,
            "claim_number": claim.claim_number,
            "claim_amount": float(claim.claim_amount),
            "incident_date": str(claim.incident_date),
            "description": claim.description
        }

        # 8. Fetch historical claims
        historical_claims = db.query(Claims).filter(
            Claims.policy_id == claim.policy_id,
            Claims.claims_id != claim.claims_id
        ).all()

        historical_claims = [
            {
                "claim_id": c.claims_id,
                "claim_number": c.claim_number,
                "claim_amount": float(c.claim_amount),
                "incident_date": str(c.incident_date),
                "description": c.description
            }
            for c in historical_claims
        ]

        print("CLAIM DETAILS:", claim_details)
        print("CLAIM DETAIL KEYS:", claim_details.keys())

        # 9. Prepare initial LangGraph State
        initial_state = {

            "claim_id": claim.claims_id,

            "claim_details": claim_details,

            "policy_details": policy_details,

            "extracted_documents": extracted_documents,

            "historical_claims": historical_claims
        }

         # 10. Initialize and execute Claim Workflow
        claim_workflow = ClaimWorkFlow()

        config = {
            "configurable": {
                "thread_id": f"claim-{id}"
            }
        }

        workflow_result = claim_workflow.execute(
            initial_state, config
        )

        if workflow_result.get("__interrupt__"):

            interrupt_data = workflow_result["__interrupt__"][0].value

            claim.processing_status = "PENDING_HUMAN_REVIEW"
            db.commit()

            return {
                "claim_id": id,
                "processing_status": "PENDING_HUMAN_REVIEW",
                "workflow_run_id": f"claim-{id}",
                "review_details": interrupt_data
            }

        # 11. Collect all agent results
        agent_results = {

            "DocumentAgent":
                workflow_result["document_extraction_result"],

            "EligibilityAgent":
                workflow_result["eligibility_result"],

            "FraudDetectionAgent":
                workflow_result["fraud_result"],

            "ClaimAssessmentAgent":
                workflow_result["claim_assessment_result"]
        }

        # 12. Save all agent results in Claim_Analysis
        for agent_name, result in agent_results.items():

            analysis = Claim_Analysis(
                claim_id=id,
                agent_name=agent_name,
                analysis_result=result,
                confidence_score=None
            )

            db.add(analysis)

        # 13. Update claim processing status
        claim.processing_status = "COMPLETED"

        db.commit()

        return {
            "message": "Claim processed successfully",
            "claim_id": id,
            "processing_status": claim.processing_status,
            "agent_results": agent_results
        }



    except Exception as e:

        # 6. Mark processing as failed
        db.rollback()

        claim.processing_status = "FAILED"
        db.commit()

        raise HTTPException(
            status_code=500,
            detail=f"Document processing failed: {str(e)}"
        )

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

@router.post("/claims/{id}/human-review")
def submit_human_review(
    id: int,
    review: HumanReviewRequest,
    db: Session = Depends(get_db)
):

    claim = db.query(Claims).filter(
        Claims.claims_id == id
    ).first()

    if not claim:
        raise HTTPException(
            status_code=404,
            detail="Claim not found"
        )

    claim_workflow = ClaimWorkFlow()

    config = {
        "configurable": {
            "thread_id": f"claim-{id}"
        }
    }

    human_response = {
        "decision": review.decision,
        "comments": review.comments,
        "reviewer_id": review.reviewer_id
    }

    try:

        result = claim_workflow.resume(
            human_response,
            config
        )

        # Check whether another human review is required
        if result.get("__interrupt__"):

            interrupt_data = result["__interrupt__"][0].value

            claim.processing_status = "PENDING_HUMAN_REVIEW"
            db.commit()

            return {
                "claim_id": id,
                "processing_status": "PENDING_HUMAN_REVIEW",
                "review_details": interrupt_data
            }

        # Workflow completed: save final agent results
        agent_results = {
            "DocumentAgent": result["document_extraction_result"],
            "EligibilityAgent": result["eligibility_result"],
            "FraudDetectionAgent": result["fraud_result"],
            "ClaimAssessmentAgent": result["claim_assessment_result"]
        }

        for agent_name, agent_result in agent_results.items():

            analysis = Claim_Analysis(
                claim_id=id,
                agent_name=agent_name,
                analysis_result=agent_result,
                confidence_score=None
            )

            db.add(analysis)

        claim.processing_status = "COMPLETED"
        db.commit()

        return {
            "claim_id": id,
            "processing_status": "COMPLETED",
            "agent_results": agent_results
        }

    except Exception as e:

        db.rollback()

        traceback.print_exc()

        raise HTTPException(
            status_code=500,
            detail=f"Human review processing failed: {str(e)}"
        )

