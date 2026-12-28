from functools import lru_cache

from rag.store import get_vector_store


@lru_cache(maxsize=1)
def _store():
    return get_vector_store()


def search_policies(query: str, k: int = 3) -> list[dict]:
    return [
        {"content": d.page_content,
         "source": d.metadata["source"],
         "page": d.metadata["page"]}
        for d in _store().similarity_search(query, k=k)
    ]
