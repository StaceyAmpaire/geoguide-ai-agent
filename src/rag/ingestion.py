
from pathlib import Path
from pypdf import PdfReader


DOCUMENTS_DIR = Path("data/documents")


def load_documents():
    documents = []

    for file_path in DOCUMENTS_DIR.rglob("*"):

        if not file_path.is_file():
            continue

        if file_path.suffix.lower() == ".txt":
            content = file_path.read_text(
                encoding="utf-8"
            )

        elif file_path.suffix.lower() == ".pdf":
            reader = PdfReader(str(file_path))

            content = "\n".join(
                page.extract_text() or ""
                for page in reader.pages
            )

        else:
            continue

        if not content.strip():
            continue

        documents.append({
            "content": content,
            "source": str(file_path),
            "category": file_path.parent.name
        })

    return documents


def split_documents(documents, chunk_size=500, overlap=80):
    chunks = []

    for document in documents:
        words = document["content"].split()

        start = 0
        chunk_number = 0

        while start < len(words):
            end = start + chunk_size

            chunk_text = " ".join(words[start:end])

            chunks.append({
                "content": chunk_text,
                "source": document["source"],
                "category": document["category"],
                "chunk_id": chunk_number
            })

            chunk_number += 1
            start += chunk_size - overlap

    return chunks


if __name__ == "__main__":
    documents = load_documents()
    chunks = split_documents(documents)

    print("Documents loaded:", len(documents))
    print("Chunks created:", len(chunks))

    for chunk in chunks:
        print("\nSource:", chunk["source"])
        print("Category:", chunk["category"])
        print("Content:", chunk["content"][:150])
