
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

