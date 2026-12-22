from sqlalchemy import Column, BigInteger, String
from app.database.base import Base

class Customers(Base):
    __tablename__ = "customers"

    #columns 
    customer_id = Column(BigInteger, primary_key=True, autoincrement= True )
    name = Column(String, nullable=False)
    email = Column(String, nullable=False, unique=True)
    phone = Column(String, nullable=True)
    