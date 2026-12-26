from sqlalchemy import Column, BigInteger, Date, String, Numeric, ForeignKey
from app.database.base import Base

class Claims(Base):
    __tablename__ = "claims"

    #columns 
    claims_id = Column(BigInteger, primary_key=True, autoincrement= True )
    policy_id = Column(BigInteger, ForeignKey("policies.policy_id"), nullable=False)
    claim_number = Column(String, nullable=False, unique=True)
    incident_date = Column(Date, nullable=False)
    claim_amount = Column(Numeric, nullable=False)
    description = Column(String, nullable=True)
    status = Column(String, default="SUBMITTED", nullable=False)
    created_at = Column(Date)
    processing_status = Column(String,default="NOT_STARTED",nullable=False)