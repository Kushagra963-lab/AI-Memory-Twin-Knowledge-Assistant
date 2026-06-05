from __future__ import annotations

from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, Field


SourceType = Literal["note", "chat", "email", "pdf", "voice", "calendar"]
Priority = Literal["low", "medium", "high"]


class MemoryCreate(BaseModel):
    text: str = Field(..., min_length=2, max_length=4000)
    source: SourceType = "note"
    user_id: str = "demo-user"


class Memory(BaseModel):
    id: str
    user_id: str
    source: SourceType
    text: str
    title: str
    summary: str
    priority: Priority
    due_date: date | None = None
    entities: list[str] = Field(default_factory=list)
    tasks: list[str] = Field(default_factory=list)
    tags: list[str] = Field(default_factory=list)
    created_at: datetime


class RetrievedMemory(BaseModel):
    memory: Memory
    score: float
    matched_terms: list[str] = Field(default_factory=list)


class AskRequest(BaseModel):
    query: str = Field(..., min_length=2, max_length=1000)
    top_k: int = Field(default=4, ge=1, le=8)


class AskResponse(BaseModel):
    answer: str
    retrieved: list[RetrievedMemory]
    predictions: list["Prediction"]
    graph_context: list[str]


class GraphNode(BaseModel):
    id: str
    label: str
    type: Literal["memory", "entity", "task", "tag"]
    weight: int = 1


class GraphEdge(BaseModel):
    source: str
    target: str
    relation: str


class KnowledgeGraph(BaseModel):
    nodes: list[GraphNode]
    edges: list[GraphEdge]


class Prediction(BaseModel):
    title: str
    reason: str
    action: str
    confidence: float = Field(ge=0, le=1)
    memory_ids: list[str] = Field(default_factory=list)


class SystemMetrics(BaseModel):
    retrieval_accuracy: float
    prediction_accuracy: float
    indexed_records: int
    average_latency_ms: int


AskResponse.update_forward_refs()
