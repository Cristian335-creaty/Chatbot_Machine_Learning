from __future__ import annotations

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.rag_service import RAGService, SUGGESTED_QUESTIONS
from app.schemas import ChatRequest, ChatResponse, HealthResponse

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description=(
        "Backend básico para un chatbot RAG de Colombia Comparte. "
        "Recupera chunks semánticamente similares y devuelve una respuesta basada en el mejor resultado."
    ),
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

rag_service = RAGService()


@app.on_event("startup")
def startup_event() -> None:
    rag_service.ensure_ready()


@app.get("/", tags=["general"])
def root() -> dict[str, str]:
    return {
        "message": "Backend del chatbot RAG de Colombia Comparte en ejecución.",
        "docs": "/docs",
    }


@app.get("/health", response_model=HealthResponse, tags=["general"])
def health() -> dict:
    return rag_service.status()


@app.get("/api/suggestions", tags=["chat"])
def suggestions() -> dict[str, list[str]]:
    return {"questions": SUGGESTED_QUESTIONS}


@app.post("/api/chat", response_model=ChatResponse, tags=["chat"])
def chat(payload: ChatRequest) -> dict:
    question = payload.message.strip()
    if not question:
        raise HTTPException(status_code=400, detail="La pregunta no puede estar vacía.")
    return rag_service.answer(question, top_k=payload.top_k)
