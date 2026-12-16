import json
from pathlib import Path
import numpy as np
import faiss
from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer, CrossEncoder
from config import EMBED_MODEL, RERANK_MODEL, INDEX_PATH, CHUNKS_PATH, TOP_K

_embedder = None
_reranker = None

def models():
    global _embedder, _reranker
    if _embedder is None:
        _embedder = SentenceTransformer(EMBED_MODEL)
    if _reranker is None:
        try:
            _reranker = CrossEncoder(RERANK_MODEL)
        except Exception:
            _reranker = None
    return _embedder, _reranker

def save_index(chunks):
    embedder, _ = models()
    texts = [c["content"] for c in chunks]
    vectors = embedder.encode(texts, convert_to_numpy=True, normalize_embeddings=True, show_progress_bar=False)
    index = faiss.IndexFlatIP(vectors.shape[1])
    index.add(vectors.astype("float32"))
    INDEX_PATH.parent.mkdir(parents=True, exist_ok=True)
    faiss.write_index(index, str(INDEX_PATH))
    CHUNKS_PATH.write_text(json.dumps(chunks, ensure_ascii=False, indent=2), encoding="utf-8")
    return len(chunks)

def load_index():
    if not INDEX_PATH.exists() or not CHUNKS_PATH.exists():
        return None, None
    return faiss.read_index(str(INDEX_PATH)), json.loads(CHUNKS_PATH.read_text(encoding="utf-8"))

def search(query, top_k=TOP_K):
    index, chunks = load_index()
    if index is None or not chunks:
        return []
    embedder, reranker = models()
    qvec = embedder.encode([query], convert_to_numpy=True, normalize_embeddings=True).astype("float32")
    _, semantic_ids = index.search(qvec, min(len(chunks), top_k * 5))
    semantic_rank = [int(i) for i in semantic_ids[0] if i >= 0]

    tokenized = [c["content"].lower().split() for c in chunks]
    bm25 = BM25Okapi(tokenized)
    lexical_scores = bm25.get_scores(query.lower().split())
    lexical_rank = list(np.argsort(lexical_scores)[::-1][:top_k * 5])

    # Reciprocal Rank Fusion (RRF)
    scores = {}
    for rank, idx in enumerate(semantic_rank):
        scores[idx] = scores.get(idx, 0) + 1 / (60 + rank + 1)
    for rank, idx in enumerate(lexical_rank):
        scores[int(idx)] = scores.get(int(idx), 0) + 1 / (60 + rank + 1)
    candidates = sorted(scores, key=scores.get, reverse=True)[:top_k * 5]

    if reranker and candidates:
        pairs = [(query, chunks[i]["content"]) for i in candidates]
        relevance = reranker.predict(pairs)
        candidates = [i for _, i in sorted(zip(relevance, candidates), reverse=True)]
    return [chunks[i] for i in candidates[:top_k]]
