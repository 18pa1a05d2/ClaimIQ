from sqlalchemy import Column, BigInteger, String, ForeignKey, DateTime
from sqlalchemy.sql import func
from app.database.base import Base

class ClaimDocument(Base):
    __tablename__ = "claim_documents"

    document_id = Column(BigInteger, primary_key=True, autoincrement=True)
    claim_id = Column(BigInteger, ForeignKey("claims.claims_id"), nullable=False)
    document_name = Column(String(255))
    document_type = Column(String(50))
    storage_uri = Column(String(500))
    uploaded_at = Column(DateTime, server_default=func.now())