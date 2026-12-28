from functools import lru_cache
from pathlib import Path

from langchain_chroma import Chroma

BASE_DIR = Path(__file__).resolve().parent.parent
POLICY_DIR = BASE_DIR / "data" / "policies"
CHROMA_DIR = BASE_DIR / "chroma_db"
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"


@lru_cache(maxsize=1)
def get_embeddings():
    # Imported here so tests can run without downloading the model.
    from langchain_huggingface import HuggingFaceEmbeddings
    return HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL)


def get_vector_store(embeddings=None, persist_dir=CHROMA_DIR):
    return Chroma(
        collection_name="enterprise_policies",
        embedding_function=embeddings or get_embeddings(),
        persist_directory=str(persist_dir),
    )
