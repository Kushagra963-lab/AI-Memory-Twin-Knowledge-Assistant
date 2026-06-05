from datetime import date
import unittest

from app.graph import build_knowledge_graph
from app.memory_engine import extract_memory
from app.models import MemoryCreate
from app.prediction import predict_next_actions
from app.retrieval import retrieve_memories


class MemoryTwinTests(unittest.TestCase):
    def test_extracts_structured_memory(self):
        memory = extract_memory(
            MemoryCreate(
                text="I have a Microsoft interview next Friday. Need to revise DSA and system design.",
                source="chat",
            ),
            today=date(2026, 6, 2),
        )

        self.assertEqual(memory.priority, "high")
        self.assertIn("Microsoft", memory.entities)
        self.assertIn("interview", memory.tags)
        self.assertTrue(memory.tasks)
        self.assertEqual(memory.due_date.isoformat(), "2026-06-05")

    def test_allows_short_quick_notes(self):
        memory = extract_memory(MemoryCreate(text="hii", source="chat"))

        self.assertEqual(memory.title, "hii")
        self.assertEqual(memory.source, "chat")

    def test_retrieval_finds_relevant_memory(self):
        memories = [
            extract_memory(MemoryCreate(text="Need to finish AI dashboard before Monday.")),
            extract_memory(MemoryCreate(text="Pay electricity bill tomorrow.")),
        ]

        results = retrieve_memories("dashboard project deadline", memories)

        self.assertGreater(results[0].score, 0)
        self.assertIn("dashboard", results[0].memory.text.lower())

    def test_graph_and_predictions_are_generated(self):
        memories = [
            extract_memory(
                MemoryCreate(text="Microsoft interview tomorrow. Need to revise DSA.")
            )
        ]

        graph = build_knowledge_graph(memories)
        predictions = predict_next_actions(memories, today=date.today())

        self.assertGreaterEqual(len(graph.nodes), 3)
        self.assertTrue(any("interview" in prediction.title.lower() for prediction in predictions))


if __name__ == "__main__":
    unittest.main()
