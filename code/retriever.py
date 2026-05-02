import json
import numpy as np
from numpy.linalg import norm
import requests
import os
from dotenv import load_dotenv
from logger import log

load_dotenv()

EMBEDDING_PATH = r"C:\Users\dina2\OneDrive\Desktop\Webs\hacker\hackerrank-orchestrate-may26\data\embeddings\embeddings.json"

TOP_K = 5
CONFIDENCE_THRESHOLD = 0.35

JINA_URL = "https://api.jina.ai/v1/embeddings"
JINA_KEY = os.getenv("JINA_API_KEY")

HEADERS = {
    "Authorization": f"Bearer {JINA_KEY}",
    "Content-Type": "application/json"
}

with open(EMBEDDING_PATH, "r", encoding="utf-8") as f:
    DATA = json.load(f)

print(f"📦 Loaded {len(DATA)} embeddings")

def cosine_similarity(a, b):
    a = np.array(a)
    b = np.array(b)
    return float(np.dot(a, b) / (norm(a) * norm(b) + 1e-8))

def get_query_embedding(text):
    response = requests.post(
        JINA_URL,
        headers=HEADERS,
        json={
            "model": "jina-embeddings-v5-text-small",
            "input": text
        }
    )

    if response.status_code != 200:
        raise Exception(response.text)

    return response.json()["data"][0]["embedding"]


def retrieve(query: str, top_k=TOP_K):
    query_emb = get_query_embedding(query)

    scored = []

    for doc in DATA:
        sim = cosine_similarity(query_emb, doc["embedding"])

        scored.append({
            "score": sim,
            "source": doc.get("source"),
            "title": doc.get("title"),
            "text": doc.get("text"),
            "related_articles": doc.get("related_articles", [])
        })

    scored.sort(key=lambda x: x["score"], reverse=True)

    top_results = scored[:top_k]

    confidence = top_results[0]["score"] if top_results else 0.0
    log("RETRIEVAL",
    f"query={query} | top_score={top_results[0]['score'] if top_results else 0:.3f}")

    result = {
        "confidence": 0.8,
        "results": [
            {
                "text": "sample response",
                "source": "Claude"
            }
        ]
    }

    log("RETRIEVAL", f"query={query} | confidence={result['confidence']}")

    return result