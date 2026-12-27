from pydantic import BaseModel, Field
from datetime import date
from decimal import Decimal
from typing import Optional, List, Literal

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

class DocumentExtraction(BaseModel):

    patient_name: Optional[str] = None
    policy_number: Optional[str] = None
    hospital_name: Optional[str] = None

    admission_date: Optional[str] = None
    discharge_date: Optional[str] = None

    diagnosis: Optional[str] = None

    bill_number: Optional[str] = None
    total_bill_amount: Optional[float] = None

    sum_insured: Optional[float] = None
    policy_start_date: Optional[str] = None
    policy_end_date: Optional[str] = None

    missing_fields: list[str] = Field(default_factory=list)

class EligibilityResult(BaseModel):

    policy_number_match: bool

    policy_status: Literal[
        "ACTIVE",
        "INACTIVE",
        "EXPIRED",
        "UNKNOWN"
    ]

    incident_date_check: Literal[
        "PASSED",
        "FAILED",
        "NOT_VERIFIED"
    ]

    coverage_check: Literal[
        "PASSED",
        "FAILED",
        "NOT_VERIFIED"
    ]

    exclusion_check: Literal[
        "PASSED",
        "FAILED",
        "NOT_VERIFIED"
    ]

    waiting_period_check: Literal[
        "PASSED",
        "FAILED",
        "NOT_VERIFIED"
    ]

    document_completeness: Literal[
        "COMPLETE",
        "INCOMPLETE",
        "NOT_VERIFIED"
    ]

    eligibility_status: Literal[
        "ELIGIBLE",
        "INELIGIBLE",
        "PENDING_REVIEW",
        "INSUFFICIENT_INFORMATION"
    ]

    reasons: List[str]

    confidence_score: Optional[float] = Field(
        default=None,
        ge=0,
        le=1
    )


class FraudDetectionResult(BaseModel):

    document_consistency: Literal[
        "CONSISTENT",
        "INCONSISTENT",
        "NOT_VERIFIED"
    ]

    duplicate_claim_check: Literal[
        "PASSED",
        "FAILED",
        "NOT_VERIFIED"
    ]

    amount_anomaly_check: Literal[
        "NORMAL",
        "SUSPICIOUS",
        "NOT_VERIFIED"
    ]

    date_consistency_check: Literal[
        "CONSISTENT",
        "INCONSISTENT",
        "NOT_VERIFIED"
    ]

    information_mismatch_check: Literal[
        "PASSED",
        "FAILED",
        "NOT_VERIFIED"
    ]

    fraud_risk_level: Literal[
        "LOW",
        "MEDIUM",
        "HIGH",
        "UNKNOWN"
    ]

    fraud_status: Literal[
        "NO_SIGNIFICANT_INDICATORS",
        "SUSPICIOUS",
        "REQUIRES_INVESTIGATION",
        "INSUFFICIENT_INFORMATION"
    ]

    reasons: List[str]

    confidence_score: Optional[float] = Field(
        default=None,
        ge=0,
        le=1
    )


class ClaimAssessmentResult(BaseModel):

    claimed_amount: float

    eligible_expenses: float

    non_payable_expenses: float

    deductible_amount: float

    recommended_payable_amount: float

    coverage_check: Literal[
        "PASSED",
        "FAILED",
        "NOT_VERIFIED"
    ]

    expense_validation: Literal[
        "PASSED",
        "FAILED",
        "NOT_VERIFIED"
    ]

    assessment_status: Literal[
        "COMPLETED",
        "PENDING_REVIEW",
        "INSUFFICIENT_INFORMATION"
    ]

    reasons: List[str]

    confidence_score: Optional[float] = Field(
        default=None,
        ge=0,
        le=1
    )

class HumanReviewRequest(BaseModel):

    decision: str
    comments: Optional[str] = None
    reviewer_id: int