from pathlib import Path

import chromadb
import httpx


OLLAMA_URL = "http://localhost:11434"
EMBEDDING_MODEL = "nomic-embed-text"

DOCUMENTS_DIR = Path("data/documents")
CHROMA_DIR = "data/chroma"


def chunk_text(text: str, chunk_size: int = 500) -> list[str]:
    return [
        text[i:i + chunk_size]
        for i in range(0, len(text), chunk_size)
    ]


def get_embedding(text: str) -> list[float]:
    response = httpx.post(
        f"{OLLAMA_URL}/api/embeddings",
        json={
            "model": EMBEDDING_MODEL,
            "prompt": text,
        },
        timeout=120.0,
    )

    response.raise_for_status()
    return response.json()["embedding"]


def ingest_documents():
    client = chromadb.PersistentClient(path=CHROMA_DIR)

    collection = client.get_or_create_collection(
        name="engineering_documents"
    )

    for document_path in DOCUMENTS_DIR.glob("*.md"):
        text = document_path.read_text(encoding="utf-8")

        chunks = chunk_text(text)

        for index, chunk in enumerate(chunks):
            embedding = get_embedding(chunk)

            collection.upsert(
                ids=[f"{document_path.stem}-{index}"],
                documents=[chunk],
                embeddings=[embedding],
                metadatas=[
                    {
                        "source": document_path.name,
                        "chunk": index,
                    }
                ],
            )

        print(
            f"Ingested {document_path.name}: "
            f"{len(chunks)} chunks"
        )


if __name__ == "__main__":
    ingest_documents()

    