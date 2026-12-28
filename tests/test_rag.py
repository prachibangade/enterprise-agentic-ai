"""Checks PDF loading, chunking and ChromaDB storage with fake embeddings.
Retrieval QUALITY is measured separately in evaluation/evaluate.py."""
from langchain_core.embeddings import DeterministicFakeEmbedding

from create_policies import create_policies
from rag.ingestion import ingest_documents, load_documents
from rag.store import get_vector_store


def test_ingestion(tmp_path):
    create_policies()
    assert len(load_documents()) == 4
    embeddings = DeterministicFakeEmbedding(size=32)
    count = ingest_documents(embeddings, tmp_path)
    assert ingest_documents(embeddings, tmp_path) == count  # no duplicates
    store = get_vector_store(embeddings, tmp_path)
    assert len(store.get()["ids"]) == count
