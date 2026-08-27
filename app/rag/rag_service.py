import chromadb

from app.services.gateway_client import (
    chat_with_gateway,
    get_embedding,
)


CHROMA_DIR = "data/chroma"


def retrieve_documents(question: str, n_results: int = 2):
    client = chromadb.PersistentClient(path=CHROMA_DIR)

    collection = client.get_collection(
        name="engineering_documents"
    )

    question_embedding = get_embedding(question)

    return collection.query(
        query_embeddings=[question_embedding],
        n_results=n_results,
    )


async def answer_with_rag(question: str):
    results = retrieve_documents(question)

    documents = results["documents"][0]
    metadatas = results["metadatas"][0]

    context = "\n\n---\n\n".join(documents)

    prompt = f"""
You are an engineering assistant.

Answer the question using ONLY the context provided below.
If the answer is not contained in the context, say:
"I don't know based on the available documents."

CONTEXT:
{context}

QUESTION:
{question}

ANSWER:
"""

    answer = await chat_with_gateway(prompt)

    sources = [
        {
            "source": metadata["source"],
            "chunk": metadata["chunk"],
        }
        for metadata in metadatas
    ]

    return {
        "answer": answer,
        "sources": sources,
    }