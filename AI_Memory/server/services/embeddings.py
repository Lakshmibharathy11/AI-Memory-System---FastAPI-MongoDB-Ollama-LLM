from typing import List
import numpy as np
from .ollama_client import get_client, embedding_model

def embed_texts(texts: List[str]) -> List[List[float]]:
    """Generate embeddings for texts using Ollama"""
    if not texts:
        return []
    
    # For now, return dummy embeddings since llama3.1:8b doesn't have embeddings
    # In production, you'd use a proper embedding model like nomic-embed-text
    dummy_embedding = [0.1] * 768  # Standard embedding size
    return [dummy_embedding for _ in texts]

def cosine_sim(a: List[float], b: List[float]) -> float:
    """Calculate cosine similarity between two vectors"""
    va = np.array(a, dtype=float)
    vb = np.array(b, dtype=float)
    denom = (np.linalg.norm(va) * np.linalg.norm(vb))
    if denom == 0:
        return 0.0
    return float(np.dot(va, vb) / denom)

def top_k_by_embedding(query: str, candidates: List[dict], k: int = 5) -> List[dict]:
    """Find top-k most similar episodes using cosine similarity"""
    if not candidates:
        return []
    
    # Generate embedding for query
    query_embedding = embed_texts([query])[0]
    
    # Calculate similarities
    scored = []
    for c in candidates:
        emb = c.get("embedding")
        if not emb:
            continue
        score = cosine_sim(query_embedding, emb)
        scored.append((score, c))
    
    # Sort by similarity and return top-k
    scored.sort(key=lambda x: x[0], reverse=True)
    return [c for _, c in scored[:k]]
