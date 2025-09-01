from typing import List, Optional

from pydantic import BaseModel, Field


class SchemeBase(BaseModel):
    title: str
    description: str
    eligibility: str
    benefits: str
    documents: str
    how_to_apply: str = Field(alias="how_to_apply")
    category: str
    state: str = "Maharashtra"
    tags: List[str] = Field(default_factory=list)


class SchemeCreate(SchemeBase):
    pass


class SchemePublic(SchemeBase):
    id: str


class Source(BaseModel):
    id: str
    title: str


class ChatRequest(BaseModel):
    message: str
    user_id: Optional[str] = None
    location: Optional[str] = None
    language: Optional[str] = Field(default="en", description="en|mr|hi")
    history: List[dict] = Field(default_factory=list)  # [{role, content}] (optional)


class ChatResponse(BaseModel):
    reply: str
    sources: List[Source] = []
    followups: List[str] = []
