import os
import json
import re


INPUT_PATH = "../data/processed/documents.json"
OUTPUT_PATH = "../data/chunks/chunks.json"

MAX_CHARS = 1800     # safe size
OVERLAP_CHARS = 200  # context continuity

def clean_text(text):
    text = re.sub(r"\r\n", "\n", text)
    text = re.sub(r"\n+", "\n", text)
    text = re.sub(r"[ \t]+", " ", text)
    return text.strip()

def split_paragraphs(text):
    return [p.strip() for p in text.split("\n") if p.strip()]

def create_chunks(title, content):
    paragraphs = split_paragraphs(content)

    chunks = []
    current_chunk = title + "\n\n"
    
    for para in paragraphs:
        if len(current_chunk) + len(para) > MAX_CHARS:
            chunks.append(current_chunk.strip())

            overlap_text = current_chunk[-OVERLAP_CHARS:]
            current_chunk = title + "\n\n" + overlap_text + "\n" + para
        else:
            current_chunk += para + "\n"

    if current_chunk.strip():
        chunks.append(current_chunk.strip())

    return chunks


with open(INPUT_PATH, "r", encoding="utf-8") as f:
    documents = json.load(f)

print(f"Loaded {len(documents)} documents")


all_chunks = []

for doc in documents:
    title = doc.get("title", "No Title")
    content = clean_text(doc.get("content", ""))

    if not content:
        continue

    chunks = create_chunks(title, content)

    for chunk in chunks:
        all_chunks.append({
            "text": chunk,
            "source": doc["source"],
            "title": title,
            "related_articles": doc.get("related_articles", [])
        })

print(f"✂️ Created {len(all_chunks)} chunks")

os.makedirs("../data/chunks", exist_ok=True)

with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
    json.dump(all_chunks, f)

print(f"✅ Saved to {OUTPUT_PATH}")