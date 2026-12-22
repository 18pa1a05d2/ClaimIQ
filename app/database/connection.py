from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

db_url = "postgresql+psycopg2://postgres:97979797@localhost:5432/claimIQ"
engine = create_engine(db_url)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db():
    from app.database.base import Base
    from app.models import customer, policy, claim, claim_analysis, claim_document
    Base.metadata.create_all(bind=engine)
    print("Tables created successfully")