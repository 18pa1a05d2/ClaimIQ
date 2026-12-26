from pydantic import BaseModel
from datetime import date
from decimal import Decimal
from typing import Optional, List

class ClaimCreate(BaseModel):
    policy_id: int
    claim_number: str
    claim_amount: float
    incident_date: date
    description: Optional[str] = None
    created_at: date

class ClaimUpdate(BaseModel):
    policy_id: int
    claim_number: str
    claim_amount: Decimal
    incident_date: date
    description: Optional[str] = None
    status: str


class EligibilityResult(BaseModel):
    policy_number_match: bool
    policy_status: str
    coverage_check: str
    eligibility_status: str
    reasons: List[str]
    confidence_score: Optional[float] = None
