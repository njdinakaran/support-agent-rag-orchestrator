import os
import json
import time
import requests
from dotenv import load_dotenv

INPUT_PATH = "../data/chunks/chunks.json"
OUTPUT_PATH = "../data/embeddings/embeddings.json"

BATCH_SIZE = 32
LOG_INTERVAL = 200

JINA_URL = "https://api.jina.ai/v1/embeddings"

load_dotenv()

API_KEY = os.getenv("JINA_API_KEY")
if not API_KEY:
    raise ValueError("❌ JINA_API_KEY not found in .env")

HEADERS = {
    "Content-Type": "application/json",
    "Authorization": f"Bearer {API_KEY}"
}

with open(INPUT_PATH, "r", encoding="utf-8") as f:
    chunks = json.load(f)

print(f"🚀 Total chunks: {len(chunks)}")


if os.path.exists(OUTPUT_PATH):
    with open(OUTPUT_PATH, "r", encoding="utf-8") as f:
        embedded_data = json.load(f)
    start_index = len(embedded_data)
    print(f"🔁 Resuming from {start_index}")
else:
    embedded_data = []
    start_index = 0


def get_embeddings(texts, retries=5):
    for attempt in range(retries):
        try:
            response = requests.post(
                JINA_URL,
                headers=HEADERS,
                json={
                    "model": "jina-embeddings-v5-text-small",
                    "input": texts
                }
            )

            if response.status_code == 200:
                return response.json()["data"]

            elif response.status_code == 429:
                wait = 2 ** attempt
                print(f"⏳ Rate limited. Waiting {wait}s...")
                time.sleep(wait)

            elif response.status_code == 402:
                print("❌ Insufficient balance. Stop execution.")
                return None

            else:
                print("❌ API Error:", response.text)
                time.sleep(2)

        except Exception as e:
            print("❌ Request failed:", e)
            time.sleep(2)

    return None

start_time = time.time()

for i in range(start_index, len(chunks), BATCH_SIZE):
    batch = chunks[i:i + BATCH_SIZE]
    texts = [c["text"] for c in batch]

    result = get_embeddings(texts)

    if result is None:
        print(f"⚠️ Stopping at batch {i}")
        break

    for j, emb in enumerate(result):
        chunk = batch[j]

        embedded_data.append({
            "text": chunk["text"],
            "embedding": emb["embedding"],
            "source": chunk["source"],
            "title": chunk["title"],
            "related_articles": chunk.get("related_articles", [])
        })

    os.makedirs("../data/embeddings", exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(embedded_data, f)

    current = i + len(batch)

    if current % LOG_INTERVAL < BATCH_SIZE:
        elapsed = time.time() - start_time
        speed = current / elapsed if elapsed > 0 else 0
        remaining = len(chunks) - current
        eta = remaining / speed if speed > 0 else 0

        print("\n📊 -------- PROGRESS --------")
        print(f"Processed: {current}/{len(chunks)}")
        print(f"Speed: {speed:.2f} chunks/sec")
        print(f"ETA: {eta/60:.2f} min")
        print("----------------------------\n")

print("\n🎉 Embedding run completed (or stopped due to limits)")
print(f"📄 Saved to {OUTPUT_PATH}")