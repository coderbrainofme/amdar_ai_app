import os
from typing import Optional

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from .routers.chat import router as chat_router
from .services.rag import RAGService


def repo_path(*parts: str) -> str:
    base = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    return os.path.normpath(os.path.join(base, *parts))


def create_app() -> FastAPI:
    app = FastAPI(title="Prashant Bumb Schemes Chatbot", version="0.1.0")

    # CORS for local dev and simple deployments
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Services
    data_path = repo_path("backend", "data", "schemes.json")
    app.state.rag = RAGService(data_path=data_path)

    # Routers
    app.include_router(chat_router, prefix="/api")

    # Static UI (frontend)
    frontend_dir = repo_path("frontend")
    if os.path.isdir(frontend_dir):
        app.mount("/", StaticFiles(directory=frontend_dir, html=True), name="frontend")

    return app


app = create_app()


@app.get("/api/health")
def health():
    return {"ok": True}

