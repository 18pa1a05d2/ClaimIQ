from sqlalchemy import Column, BigInteger, DateTime, String, Numeric, ForeignKey, func
from sqlalchemy.dialects.postgresql import JSONB
from app.database.base import Base

class Claim_Analysis(Base):
    __tablename__ = "claim_analysis"

    #columns 
    analysis_id = Column(BigInteger, primary_key=True, autoincrement= True )
    claim_id = Column(BigInteger, ForeignKey("claims.claims_id"), nullable=False)
    agent_name = Column(String, nullable=False)
    analysis_result = Column(JSONB, nullable=False)
    confidence_score = Column(Numeric, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)