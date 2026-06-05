from __future__ import annotations

import json
from pathlib import Path

from .memory_engine import extract_memory
from .models import Memory, MemoryCreate


SEED_INPUTS = [
    MemoryCreate(
        source="chat",
        text=(
            "I have a Microsoft interview next Friday. Need to revise DSA, system design, "
            "and prepare two strong project explanations."
        ),
    ),
    MemoryCreate(
        source="note",
        text=(
            "Project meeting on Monday for AI dashboard. Need to finish vector search metrics "
            "and deploy the prototype before the review."
        ),
    ),
    MemoryCreate(
        source="email",
        text=(
            "Oracle internship sync tomorrow is high priority. Prepare MR automation summary, "
            "productivity numbers, and Redwood UI workflow notes."
        ),
    ),
    MemoryCreate(
        source="pdf",
        text=(
            "Research paper notes: Q-learning energy harvesting clustering for WSN improved "
            "network lifetime and reduced energy consumption versus LEACH and HEED."
        ),
    ),
]


class MemoryStore:
    def __init__(self, path: Path | None = None):
        self.path = path
        self._memories: list[Memory] = []
        self.load()

    def list(self) -> list[Memory]:
        return sorted(self._memories, key=lambda memory: memory.created_at, reverse=True)

    def add(self, payload: MemoryCreate) -> Memory:
        memory = extract_memory(payload)
        self._memories.append(memory)
        self.save()
        return memory

    def reset_seed(self) -> list[Memory]:
        self._memories = [extract_memory(payload) for payload in SEED_INPUTS]
        self.save()
        return self.list()

    def clear(self) -> None:
        self._memories = []
        self.save()

    def load(self) -> None:
        if self.path and self.path.exists():
            raw = json.loads(self.path.read_text(encoding="utf-8"))
            self._memories = [Memory.parse_obj(item) for item in raw]
        else:
            self.reset_seed()

    def save(self) -> None:
        if not self.path:
            return
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(
            json.dumps([memory.dict() for memory in self._memories], default=str, indent=2),
            encoding="utf-8",
        )

