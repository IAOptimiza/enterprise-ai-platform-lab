from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from app.services.gateway_client import chat_with_gateway

from app.rag.rag_service import answer_with_rag

app = FastAPI(
    title="Enterprise AI Platform Lab",
    version="0.1.0",
)



class ChatRequest(BaseModel):
    message: str
class RagRequest(BaseModel):
    question: str

@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post("/chat")
async def chat(request: ChatRequest):
    try:
        answer = await chat_with_gateway(request.message)

        return {
        "model": "local-llama",
        "response": answer,
        }

    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail=f"LLM service unavailable: {exc}",
        )

@app.post("/rag")
async def rag(request: RagRequest):
    try:
        result = await answer_with_rag(request.question)

        return result

    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail=f"RAG service unavailable: {exc}",
        )    