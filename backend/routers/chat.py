from typing import List

from fastapi import APIRouter, Depends, HTTPException, Request

from ..models.types import ChatRequest, ChatResponse, SchemeCreate, SchemePublic
from ..services.llm import generate_answer
from ..services.rag import RAGService


router = APIRouter()


def get_rag(req: Request) -> RAGService:
    return req.app.state.rag


@router.post("/chat", response_model=ChatResponse)
def chat(body: ChatRequest, rag: RAGService = Depends(get_rag)) -> ChatResponse:
    retrieved = rag.search(body.message, top_k=5)
    answer = generate_answer(query=body.message, retrieved_schemes=retrieved, history=body.history)
    sources = [{"id": s["id"], "title": s["title"]} for s in retrieved]
    followups = rag.suggest_followups(body.message, retrieved)
    return ChatResponse(reply=answer, sources=sources, followups=followups)


@router.get("/schemes", response_model=List[SchemePublic])
def list_schemes(rag: RAGService = Depends(get_rag)) -> List[SchemePublic]:
    return [SchemePublic(**s) for s in rag.all_schemes()]


@router.post("/schemes", response_model=SchemePublic)
def create_scheme(
    body: SchemeCreate,
    req: Request,
    rag: RAGService = Depends(get_rag),
) -> SchemePublic:
    admin_key = req.headers.get("X-Admin-Key")
    expected = rag.admin_key
    if not expected or admin_key != expected:
        raise HTTPException(status_code=401, detail="Unauthorized")
    created = rag.add_scheme(body.dict())
    return SchemePublic(**created)

