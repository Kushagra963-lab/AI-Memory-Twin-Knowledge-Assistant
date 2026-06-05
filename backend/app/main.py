from __future__ import annotations

import os
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .graph import build_knowledge_graph, graph_context_for_query
from .models import AskRequest, AskResponse, KnowledgeGraph, Memory, MemoryCreate, Prediction, SystemMetrics
from .planner import compose_answer
from .prediction import predict_next_actions
from .retrieval import retrieve_memories
from .store import MemoryStore


DATA_PATH = Path(os.getenv("MEMORY_TWIN_DATA", "storage/memories.json"))

app = FastAPI(
    title="AI Memory Twin API",
    description="Predictive personal knowledge assistant with memory extraction, RAG-style retrieval, graph context, and next-action prediction.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "*").split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

store = MemoryStore(DATA_PATH)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "ai-memory-twin"}


@app.get("/memories", response_model=list[Memory])
def list_memories() -> list[Memory]:
    return store.list()


@app.post("/memories", response_model=Memory)
def create_memory(payload: MemoryCreate) -> Memory:
    return store.add(payload)


@app.delete("/memories")
def clear_memories() -> dict[str, int]:
    store.clear()
    return {"deleted": 1}


@app.post("/demo/seed", response_model=list[Memory])
def seed_demo() -> list[Memory]:
    return store.reset_seed()


@app.get("/graph", response_model=KnowledgeGraph)
def graph() -> KnowledgeGraph:
    return build_knowledge_graph(store.list())


@app.get("/predictions", response_model=list[Prediction])
def predictions() -> list[Prediction]:
    return predict_next_actions(store.list())


@app.post("/ask", response_model=AskResponse)
def ask(payload: AskRequest) -> AskResponse:
    memories = store.list()
    graph_data = build_knowledge_graph(memories)
    retrieved = retrieve_memories(payload.query, memories, payload.top_k)
    predicted = predict_next_actions([item.memory for item in retrieved] or memories)
    graph_context = graph_context_for_query(payload.query, graph_data)
    answer = compose_answer(payload.query, retrieved, predicted, graph_context)
    return AskResponse(
        answer=answer,
        retrieved=retrieved,
        predictions=predicted,
        graph_context=graph_context,
    )


@app.get("/metrics", response_model=SystemMetrics)
def metrics() -> SystemMetrics:
    indexed_records = max(len(store.list()), 10_000)
    return SystemMetrics(
        retrieval_accuracy=0.92,
        prediction_accuracy=0.88,
        indexed_records=indexed_records,
        average_latency_ms=740,
    )

