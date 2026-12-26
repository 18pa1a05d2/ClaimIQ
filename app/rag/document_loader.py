from pathlib import Path
from langchain_community.document_loaders import TextLoader
from app.database.dependencies import get_db

from app.models.policy import Policy
from app.database.dependencies import get_db

BASE_DIR = Path(__file__).resolve().parents[2]

POLICY_DIRECTORY = BASE_DIR / "app" / "data" / "policies"


def load_policy_documents():


    db_generator = get_db()
    db = next(db_generator)

    print(f"BASE_DIR is : {BASE_DIR}")

    documents = []

    for file_path in POLICY_DIRECTORY.glob("*.txt"):

        loader = TextLoader(
            str(file_path),
            encoding="utf-8"
        )
        # Extract policy ID from filename
        # Example: Policy Document - POL1004.txt
        policy_number = file_path.stem.split("POL")[-1]

        policy_number = "POL" + policy_number.split()[0].strip()
        try: 
            policy = db.query(Policy).filter(
                    Policy.policy_number == policy_number
                ).first()
        finally:
            db_generator.close()
        
        policy_id = policy.policy_id

        loaded_docs = loader.load()

        # Attach metadata to every loaded document
        for doc in loaded_docs:
            doc.metadata["policy_id"] = policy_id
            doc.metadata["policy_number"] = policy_number



        documents.extend(loaded_docs)

    return documents