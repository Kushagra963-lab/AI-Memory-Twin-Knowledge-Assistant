from __future__ import annotations

from .models import Prediction, RetrievedMemory


def compose_answer(
    query: str,
    retrieved: list[RetrievedMemory],
    predictions: list[Prediction],
    graph_context: list[str],
) -> str:
    if not retrieved:
        return (
            "I do not have a strong matching memory yet. Add more notes, chats, or documents, "
            "then ask again so the Memory Twin can ground the answer in stored context."
        )

    best = retrieved[0].memory
    response_parts = [
        f"Best memory match: {best.title}.",
        f"Stored context: {best.summary}",
    ]

    if best.tasks:
        response_parts.append("Detected task(s): " + "; ".join(best.tasks[:3]) + ".")

    if best.due_date:
        response_parts.append(f"Important date: {best.due_date.isoformat()}.")

    if graph_context:
        response_parts.append("Graph context: " + " ".join(graph_context))

    if predictions:
        query_lower = query.lower()
        intent_tokens = [
            token
            for token in ["interview", "meeting", "deadline", "project"]
            if token in query_lower
        ]
        top_prediction = next(
            (
                prediction
                for prediction in predictions
                if any(token in prediction.title.lower() for token in intent_tokens)
            ),
            next(
                (
                    prediction
                    for prediction in predictions
                    if any(token in prediction.reason.lower() for token in intent_tokens)
                ),
                predictions[0],
            ),
        )
        response_parts.append(
            f"Proactive recommendation: {top_prediction.action} "
            f"Confidence {top_prediction.confidence:.0%}."
        )

    return " ".join(response_parts)
