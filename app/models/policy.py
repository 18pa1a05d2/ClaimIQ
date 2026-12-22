from sqlalchemy import Column, BigInteger, Date, String, Numeric, ForeignKey
from app.database.base import Base
class Policy(Base):
    __tablename__ = "policies"

    #columns 
    policy_id = Column(BigInteger, primary_key=True, autoincrement= True )
    customer_id = Column(BigInteger, ForeignKey("customers.customer_id"), nullable=False)
    policy_number = Column(String, nullable=False, unique=True)
    policy_type = Column(String, nullable=False)
    coverage_amount = Column(Numeric, nullable=False)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    status = Column(String, nullable=False)