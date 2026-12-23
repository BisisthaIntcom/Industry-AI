"""
Live RAG demo engine: BM25 + ChromaDB hybrid search over the 25 GCP stories.
"""
import chromadb
from chromadb.utils import embedding_functions
from rank_bm25 import BM25Okapi
import re

_chroma_client = None
_collection = None
_bm25 = None
_corpus_docs = None

def _tokenize(text: str) -> list[str]:
    return re.findall(r"\w+", text.lower())

def _build_corpus(stories: list[dict]) -> list[dict]:
    docs = []
    for s in stories:
        text = " ".join([
            s["company"],
            s["use_case"],
            s["description"],
            s["roi_headline"],
            s["industry"],
            s["section"],
            " ".join(s["roi_metrics"].keys()),
            " ".join(str(v) for v in s["roi_metrics"].values()),
            " ".join(s["gcp_services"]),
        ])
        docs.append({"id": str(s["id"]), "text": text, "story": s})
    return docs

def init_rag(stories: list[dict]):
    global _chroma_client, _collection, _bm25, _corpus_docs
    if _collection is not None:
        return  # Already initialised

    _corpus_docs = _build_corpus(stories)

    # BM25
    tokenized = [_tokenize(d["text"]) for d in _corpus_docs]
    _bm25 = BM25Okapi(tokenized)

    # ChromaDB (in-memory)
    _chroma_client = chromadb.Client()
    ef = embedding_functions.DefaultEmbeddingFunction()
    _collection = _chroma_client.get_or_create_collection(
        name="gcp25_stories",
        embedding_function=ef,
    )
    if _collection.count() == 0:
        _collection.add(
            ids=[d["id"] for d in _corpus_docs],
            documents=[d["text"] for d in _corpus_docs],
            metadatas=[{"company": d["story"]["company"], "id": int(d["id"])} for d in _corpus_docs],
        )

def bm25_search(query: str, top_k: int = 5) -> list[dict]:
    tokens = _tokenize(query)
    scores = _bm25.get_scores(tokens)
    ranked = sorted(enumerate(scores), key=lambda x: x[1], reverse=True)[:top_k]
    results = []
    for idx, score in ranked:
        if score > 0:
            d = _corpus_docs[idx]
            results.append({"story": d["story"], "score": round(float(score), 4), "method": "BM25"})
    return results

def chroma_search(query: str, top_k: int = 5) -> list[dict]:
    res = _collection.query(query_texts=[query], n_results=top_k)
    results = []
    ids = res["ids"][0]
    distances = res["distances"][0]
    for doc_id, dist in zip(ids, distances):
        story = _corpus_docs[int(doc_id) - 1]["story"]
        similarity = round(1 - dist, 4)
        results.append({"story": story, "score": similarity, "method": "ChromaDB"})
    return results

def hybrid_search(query: str, top_k: int = 5) -> list[dict]:
    """Reciprocal Rank Fusion of BM25 + ChromaDB results."""
    bm25_res = bm25_search(query, top_k=10)
    chroma_res = chroma_search(query, top_k=10)

    # RRF scoring
    k = 60
    rrf_scores: dict[int, float] = {}

    for rank, r in enumerate(bm25_res):
        sid = r["story"]["id"]
        rrf_scores[sid] = rrf_scores.get(sid, 0) + 1 / (k + rank + 1)

    for rank, r in enumerate(chroma_res):
        sid = r["story"]["id"]
        rrf_scores[sid] = rrf_scores.get(sid, 0) + 1 / (k + rank + 1)

    # Sort and return top-k
    top_ids = sorted(rrf_scores, key=lambda x: rrf_scores[x], reverse=True)[:top_k]
    results = []
    for sid in top_ids:
        story = next(d["story"] for d in _corpus_docs if d["story"]["id"] == sid)
        results.append({"story": story, "score": round(rrf_scores[sid], 6), "method": "Hybrid (RRF)"})
    return results
