from sentence_transformers import SentenceTransformer
from langchain_core.embeddings import Embeddings


# Load the embedding model
embedding_model = SentenceTransformer(
    "sentence-transformers/all-MiniLM-L6-v2"
)


def generate_embeddings(texts):

    embeddings = embedding_model.encode(texts)

    return embeddings

class ClaimEmbeddings(Embeddings):

    def embed_documents(self, texts):
        return generate_embeddings(texts).tolist()

    def embed_query(self, text):
        return generate_embeddings([text])[0].tolist()