import os
import re

DATA_PATH = "../data"


def load_markdown_files():
    md_files = []

    for root, dirs, files in os.walk(DATA_PATH):
        for file in files:
            if file.endswith(".md"):
                full_path = os.path.join(root, file)
                md_files.append(full_path)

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
    else:
        return "Unknown"


def extract_title(content):
    match = re.search(r'title:\s*"(.*?)"', content)
    if match:
        return match.group(1)
    return "No Title"


def load_documents():
    files = load_markdown_files()
    documents = []

    for file_path in files:
        try:
            content = read_file(file_path)

            document = {
                "path": file_path,
                "source": get_source(file_path),
                "title": extract_title(content),
                "content": content
            }

            documents.append(document)

        except Exception as e:
            print(f"Error reading {file_path}: {e}")

    return documents


if __name__ == "__main__":
    docs = load_documents()

    print(f"Loaded {len(docs)} documents\n")

    if docs:
        print("Sample Document:\n")
        print("Source:", docs[0]["source"])
        print("Title:", docs[0]["title"])
        print("Content Preview:\n")
        print(docs[0]["content"][:500])