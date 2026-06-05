from __future__ import annotations

import math
import re
from collections import Counter

from .models import Memory, RetrievedMemory


TOKEN_RE = re.compile(r"[a-zA-Z0-9+#.]{2,}")
STOP_WORDS = {
    "and",
    "are",
    "for",
    "from",
    "have",
    "into",
    "next",
    "that",
    "the",
    "this",
    "with",
}


def retrieve_memories(query: str, memories: list[Memory], top_k: int = 4) -> list[RetrievedMemory]:
    query_terms = _tokens(query)
    if not query_terms:
        return []

    documents = [_memory_text(memory) for memory in memories]
    document_tokens = [_tokens(document) for document in documents]
    idf = _idf(document_tokens)
    query_vector = _tfidf(query_terms, idf)

    results = []
    for memory, tokens in zip(memories, document_tokens):
        memory_vector = _tfidf(tokens, idf)
        score = _cosine(query_vector, memory_vector)
        matched_terms = sorted(set(query_terms).intersection(tokens))
        if score > 0 or matched_terms:
            results.append(
                RetrievedMemory(
                    memory=memory,
                    score=round(score, 4),
                    matched_terms=matched_terms[:8],
                )
            )

    results.sort(key=lambda item: item.score, reverse=True)
    return results[:top_k]


def _memory_text(memory: Memory) -> str:
    return " ".join(
        [
            memory.title,
            memory.summary,
            " ".join(memory.entities),
            " ".join(memory.tasks),
            " ".join(memory.tags),
        ]
    )


def _tokens(text: str) -> list[str]:
    return [
        token.lower()
        for token in TOKEN_RE.findall(text)
        if token.lower() not in STOP_WORDS
    ]


def _idf(documents: list[list[str]]) -> dict[str, float]:
    total = max(len(documents), 1)
    document_frequency = Counter()
    for tokens in documents:
        document_frequency.update(set(tokens))
    return {
        token: math.log((1 + total) / (1 + frequency)) + 1
        for token, frequency in document_frequency.items()
    }


def _tfidf(tokens: list[str], idf: dict[str, float]) -> dict[str, float]:
    counts = Counter(tokens)
    total = max(sum(counts.values()), 1)
    return {
        token: (count / total) * idf.get(token, 1.0)
        for token, count in counts.items()
    }


def _cosine(left: dict[str, float], right: dict[str, float]) -> float:
    shared = set(left).intersection(right)
    numerator = sum(left[token] * right[token] for token in shared)
    left_norm = math.sqrt(sum(value * value for value in left.values()))
    right_norm = math.sqrt(sum(value * value for value in right.values()))
    if left_norm == 0 or right_norm == 0:
        return 0
    return numerator / (left_norm * right_norm)

