import pymupdf
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from rag.store import CHROMA_DIR, POLICY_DIR, get_vector_store


def load_documents():
    documents = []
    for pdf_path in sorted(POLICY_DIR.glob("*.pdf")):
        with pymupdf.open(pdf_path) as pdf:
            for number, page in enumerate(pdf, start=1):
                text = page.get_text()
                if text.strip():
                    documents.append(Document(
                        page_content=text,
                        metadata={"source": pdf_path.name, "page": number}))
    return documents


def ingest_documents(embeddings=None, persist_dir=CHROMA_DIR) -> int:
    documents = load_documents()
    if not documents:
        raise ValueError("No policy PDFs found. Run: python create_policies.py")
    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=100)
    chunks = splitter.split_documents(documents)
    store = get_vector_store(embeddings, persist_dir)
    store.reset_collection()  # avoids duplicates when you run it again
    store.add_documents(chunks)
    return len(chunks)


if __name__ == "__main__":
    print(f"Stored {ingest_documents()} chunks in ChromaDB")
