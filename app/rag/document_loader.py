from pathlib import Path
from langchain_community.document_loaders import TextLoader

BASE_DIR = Path(__file__).resolve().parents[2]

POLICY_DIRECTORY = BASE_DIR / "app" / "data" / "policies"


def load_policy_documents():

    print(f"BASE_DIR is : {BASE_DIR}")

    documents = []

    for file_path in POLICY_DIRECTORY.glob("*.txt"):

        loader = TextLoader(
            str(file_path),
            encoding="utf-8"
        )

        loaded_docs = loader.load()

        documents.extend(loaded_docs)

    return documents