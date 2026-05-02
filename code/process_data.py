import os
import re
import json

DATA_PATH = "../data"
OUTPUT_BASE = "../data/processed"
JSON_OUTPUT = "../data/processed/documents.json"

def load_markdown_files():
    md_files = []
    for root, _, files in os.walk(DATA_PATH):
        for file in files:
            if file.endswith(".md"):
                md_files.append(os.path.join(root, file))
    return md_files


def read_file(file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        return f.read()


def get_source(file_path):
    parts = file_path.split(os.sep)
    if "claude" in parts:
        return "Claude"
    elif "hackerrank" in parts:
        return "HackerRank"
    elif "visa" in parts:
        return "Visa"
    return "Unknown"


def extract_title(content):
    match = re.search(r'title:\s*"(.*?)"', content)
    return match.group(1) if match else "No Title"

def extract_related_articles(content):
    matches = re.findall(r"- \[([^\]]+)\]\([^)]+\)", content)
    return matches


def remove_yaml(content):
    return re.sub(r"---.*?---", "", content, flags=re.DOTALL)


def remove_last_updated(content):
    return re.sub(r"_Last updated:.*?\n", "", content)


def remove_links(content):
    return re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", content)


def remove_headers(content):
    return re.sub(r"^#+\s*", "", content, flags=re.MULTILINE)


def remove_related_articles(content):
    return re.split(r"Related Articles", content)[0]


def fix_line_breaks(content):
    content = re.sub(r"\n(?=[a-z])", " ", content)
    return content


def clean_whitespace(content):
    content = re.sub(r"\n\s*\n", "\n\n", content)
    return content.strip()


def is_useful_content(content):
    if "Exported" in content and "articles" in content:
        return False
    if content.count("[") > 20:
        return False
    return True


def clean_content(content):
    content = remove_yaml(content)
    content = remove_last_updated(content)
    content = remove_links(content)
    content = remove_headers(content)
    content = remove_related_articles(content)
    content = fix_line_breaks(content)
    content = clean_whitespace(content)
    return content

def save_clean_file(original_path, cleaned_content):
    rel_path = original_path.split("data" + os.sep)[-1]
    new_path = os.path.join(OUTPUT_BASE, rel_path)

    os.makedirs(os.path.dirname(new_path), exist_ok=True)

    with open(new_path, "w", encoding="utf-8") as f:
        f.write(cleaned_content)


def process_documents():
    files = load_markdown_files()
    documents = []

    for i, file_path in enumerate(files):
        try:
            raw = read_file(file_path)

            if not is_useful_content(raw):
                continue

            related_articles = extract_related_articles(raw)

            cleaned = clean_content(raw)

            if len(cleaned.strip()) < 50:
                continue

            source = get_source(file_path)
            title = extract_title(raw)

            save_clean_file(file_path, cleaned)

            doc = {
                "source": source,
                "title": title,
                "content": cleaned,
                "related_articles": related_articles
            }

            documents.append(doc)

            if i % 50 == 0:
                print(f"Processed {i}/{len(files)} files")

        except Exception as e:
            print(f"Error: {file_path} → {e}")

    return documents


if __name__ == "__main__":
    docs = process_documents()

    os.makedirs(OUTPUT_BASE, exist_ok=True)

    with open(JSON_OUTPUT, "w", encoding="utf-8") as f:
        json.dump(docs, f, indent=2)

    print(f"\n✅ Saved {len(docs)} cleaned documents")
    print(f"📁 Folder output → {OUTPUT_BASE}")
    print(f"📄 JSON output → {JSON_OUTPUT}")