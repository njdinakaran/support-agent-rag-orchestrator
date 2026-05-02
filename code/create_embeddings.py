import os
import json
import time
from dotenv import load_dotenv
from google import genai


INPUT_PATH = "../data/chunks/chunks.json"
OUTPUT_PATH = "../data/embeddings/embeddings.json"

LOG_INTERVAL = 100
SAVE_INTERVAL = 20
SLEEP_TIME = 0.05  # faster now


load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise ValueError("❌ GEMINI_API_KEY not found in .env")

client = genai.Client(api_key=api_key)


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

start_time = time.time()

for i in range(start_index, len(chunks)):
    chunk = chunks[i]

    try:
        result = client.models.embed_content(
            model="gemini-embedding-2",
            contents=chunk["text"]   
        )

        embedding = result.embeddings[0].values

        embedded_data.append({
            "text": chunk["text"],
            "embedding": embedding,
            "source": chunk["source"],
            "title": chunk["title"],
            "related_articles": chunk.get("related_articles", [])
        })

        if i % SAVE_INTERVAL == 0:
            os.makedirs("../data/embeddings", exist_ok=True)
            with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
                json.dump(embedded_data, f)
            print(f"💾 Saved at {i}")

        if i % LOG_INTERVAL == 0 and i != 0:
            elapsed = time.time() - start_time
            speed = i / elapsed if elapsed > 0 else 0
            remaining = len(chunks) - i
            eta = remaining / speed if speed > 0 else 0

            print("\n📊 -------- PROGRESS --------")
            print(f"Processed: {i}/{len(chunks)}")
            print(f"Speed: {speed:.2f} chunks/sec")
            print(f"ETA: {eta/60:.2f} min")
            print("----------------------------\n")

        time.sleep(SLEEP_TIME)

    except Exception as e:
        print(f"❌ Error at {i}: {e}")
        time.sleep(2)


os.makedirs("../data/embeddings", exist_ok=True)

with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
    json.dump(embedded_data, f)

print("\n🎉 Done! Embeddings saved.")