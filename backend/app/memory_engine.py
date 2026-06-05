from __future__ import annotations

import re
from datetime import UTC, date, datetime, timedelta
from uuid import uuid4

from .models import Memory, MemoryCreate, Priority


TASK_PATTERNS = [
    r"(?:need to|needs to|must|should)\s+([^.!?]+)",
    r"(?:finish|prepare|submit|schedule|revise|complete|build|deploy|review)\s+([^.!?]+)",
]

TAG_KEYWORDS = {
    "interview": ["interview", "dsa", "system design", "resume", "leetcode", "mock"],
    "meeting": ["meeting", "standup", "sync", "discussion", "client"],
    "project": ["project", "dashboard", "prototype", "deployment", "repository", "github"],
    "learning": ["study", "revise", "course", "exam", "paper", "research"],
    "deadline": ["deadline", "submit", "due", "finish", "complete"],
    "personal": ["doctor", "family", "travel", "bill", "appointment"],
}

KNOWN_ENTITIES = {
    "AWS",
    "ChromaDB",
    "DSA",
    "FastAPI",
    "GitHub",
    "GPT",
    "LangChain",
    "LlamaIndex",
    "Microsoft",
    "Neo4j",
    "Oracle",
    "PostgreSQL",
    "React",
    "VIT",
    "XGBoost",
}

STOP_ENTITIES = {
    "AI",
    "I",
    "Need",
    "Project",
    "The",
    "Tomorrow",
    "User",
}

WEEKDAY_INDEX = {
    "monday": 0,
    "tuesday": 1,
    "wednesday": 2,
    "thursday": 3,
    "friday": 4,
    "saturday": 5,
    "sunday": 6,
}


def extract_memory(payload: MemoryCreate, today: date | None = None) -> Memory:
    current_day = today or date.today()
    text = " ".join(payload.text.strip().split())

    return Memory(
        id=str(uuid4()),
        user_id=payload.user_id,
        source=payload.source,
        text=text,
        title=_make_title(text),
        summary=_summarize(text),
        priority=_detect_priority(text),
        due_date=_extract_due_date(text, current_day),
        entities=_extract_entities(text),
        tasks=_extract_tasks(text),
        tags=_extract_tags(text),
        created_at=datetime.now(UTC),
    )


def _make_title(text: str) -> str:
    first_sentence = re.split(r"[.!?]", text, maxsplit=1)[0].strip()
    if not first_sentence:
        first_sentence = text
    return _clip(first_sentence, 74)


def _summarize(text: str) -> str:
    return _clip(text, 190)


def _detect_priority(text: str) -> Priority:
    lowered = text.lower()
    if any(word in lowered for word in ["urgent", "high priority", "deadline", "interview", "tomorrow"]):
        return "high"
    if any(word in lowered for word in ["low priority", "later", "optional"]):
        return "low"
    return "medium"


def _extract_due_date(text: str, today: date) -> date | None:
    lowered = text.lower()
    if "tomorrow" in lowered:
        return today + timedelta(days=1)
    if "next week" in lowered:
        return today + timedelta(days=7)

    iso_match = re.search(r"\b(20\d{2})-(\d{2})-(\d{2})\b", text)
    if iso_match:
        try:
            return date.fromisoformat(iso_match.group(0))
        except ValueError:
            return None

    for weekday, index in WEEKDAY_INDEX.items():
        if re.search(rf"\b(next\s+)?{weekday}\b", lowered):
            days_ahead = (index - today.weekday()) % 7
            if days_ahead == 0:
                days_ahead += 7
            return today + timedelta(days=days_ahead)

    return None


def _extract_entities(text: str) -> list[str]:
    found = set()
    lowered = text.lower()
    for entity in KNOWN_ENTITIES:
        if entity.lower() in lowered:
            found.add(entity)

    for match in re.findall(r"\b[A-Z][A-Za-z0-9+#.]+(?:\s+[A-Z][A-Za-z0-9+#.]+){0,2}\b", text):
        cleaned = match.strip()
        if cleaned not in STOP_ENTITIES and len(cleaned) > 1:
            found.add(cleaned)

    return sorted(found)


def _extract_tasks(text: str) -> list[str]:
    tasks = []
    for pattern in TASK_PATTERNS:
        for match in re.findall(pattern, text, flags=re.IGNORECASE):
            cleaned = _clip(match.strip(" ,;:-"), 110)
            cleaned_lower = cleaned.lower()
            existing = {task.lower() for task in tasks}
            is_duplicate = cleaned_lower in existing or any(
                cleaned_lower in task or task in cleaned_lower for task in existing
            )
            if cleaned and not is_duplicate:
                tasks.append(cleaned)
    return tasks


def _extract_tags(text: str) -> list[str]:
    lowered = text.lower()
    tags = [
        tag
        for tag, keywords in TAG_KEYWORDS.items()
        if any(keyword in lowered for keyword in keywords)
    ]
    return tags or ["general"]


def _clip(value: str, limit: int) -> str:
    if len(value) <= limit:
        return value
    return value[: limit - 1].rstrip() + "..."
