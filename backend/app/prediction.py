from __future__ import annotations

from datetime import date

from .models import Memory, Prediction


def predict_next_actions(memories: list[Memory], today: date | None = None) -> list[Prediction]:
    current_day = today or date.today()
    predictions: list[Prediction] = []

    for memory in memories:
        urgency = _urgency_score(memory, current_day)
        if "interview" in memory.tags:
            predictions.append(
                Prediction(
                    title="Generate interview preparation plan",
                    reason=f"{memory.title} is linked to interview preparation and prior DSA/system design habits.",
                    action="Create a focused revision plan with DSA, system design, resume review, and one mock interview.",
                    confidence=min(0.94, 0.72 + urgency),
                    memory_ids=[memory.id],
                )
            )

        if "meeting" in memory.tags:
            predictions.append(
                Prediction(
                    title="Prepare meeting summary and follow-ups",
                    reason=f"{memory.title} has meeting context that may need action items.",
                    action="Draft a concise summary, identify owners, and schedule follow-up reminders.",
                    confidence=min(0.9, 0.62 + urgency),
                    memory_ids=[memory.id],
                )
            )

        if memory.due_date and 0 <= (memory.due_date - current_day).days <= 5:
            predictions.append(
                Prediction(
                    title="Deadline risk detected",
                    reason=f"{memory.title} is due on {memory.due_date.isoformat()}.",
                    action="Break the pending work into today, tomorrow, and final-review steps.",
                    confidence=min(0.96, 0.76 + urgency),
                    memory_ids=[memory.id],
                )
            )

        if memory.priority == "high" and not memory.due_date:
            predictions.append(
                Prediction(
                    title="High-priority memory needs scheduling",
                    reason=f"{memory.title} is high priority but has no explicit deadline.",
                    action="Ask the user for a due date and create a reminder once confirmed.",
                    confidence=0.78,
                    memory_ids=[memory.id],
                )
            )

    return _dedupe_predictions(predictions)[:8]


def _urgency_score(memory: Memory, today: date) -> float:
    priority_bonus = {"low": 0.02, "medium": 0.08, "high": 0.16}[memory.priority]
    if not memory.due_date:
        return priority_bonus

    days_until_due = (memory.due_date - today).days
    if days_until_due < 0:
        return priority_bonus + 0.06
    if days_until_due == 0:
        return priority_bonus + 0.2
    return priority_bonus + max(0, 0.18 - days_until_due * 0.025)


def _dedupe_predictions(predictions: list[Prediction]) -> list[Prediction]:
    deduped: dict[str, Prediction] = {}
    for prediction in predictions:
        key = prediction.title
        if key not in deduped or prediction.confidence > deduped[key].confidence:
            deduped[key] = prediction
        else:
            deduped[key].memory_ids.extend(prediction.memory_ids)
    return sorted(deduped.values(), key=lambda item: item.confidence, reverse=True)

