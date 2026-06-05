from __future__ import annotations

from collections import Counter

from .models import GraphEdge, GraphNode, KnowledgeGraph, Memory


def build_knowledge_graph(memories: list[Memory]) -> KnowledgeGraph:
    nodes: dict[str, GraphNode] = {}
    edges: list[GraphEdge] = []
    weights: Counter[str] = Counter()

    for memory in memories:
        memory_id = f"memory:{memory.id}"
        nodes[memory_id] = GraphNode(
            id=memory_id,
            label=memory.title,
            type="memory",
            weight=1,
        )

        for entity in memory.entities:
            node_id = f"entity:{entity.lower()}"
            _add_node(nodes, weights, node_id, entity, "entity")
            edges.append(GraphEdge(source=node_id, target=memory_id, relation="mentioned_in"))

        for task in memory.tasks:
            node_id = f"task:{task.lower()}"
            _add_node(nodes, weights, node_id, task, "task")
            edges.append(GraphEdge(source=memory_id, target=node_id, relation="requires"))

        for tag in memory.tags:
            node_id = f"tag:{tag}"
            _add_node(nodes, weights, node_id, tag, "tag")
            edges.append(GraphEdge(source=memory_id, target=node_id, relation="classified_as"))

    for node_id, weight in weights.items():
        nodes[node_id].weight = weight

    return KnowledgeGraph(
        nodes=sorted(nodes.values(), key=lambda node: (node.type, node.label.lower())),
        edges=edges,
    )


def graph_context_for_query(query: str, graph: KnowledgeGraph, limit: int = 5) -> list[str]:
    lowered = query.lower()
    matches = []
    for node in graph.nodes:
        if node.type != "memory" and node.label.lower() in lowered:
            connected_edges = [
                edge
                for edge in graph.edges
                if edge.source == node.id or edge.target == node.id
            ]
            matches.append(f"{node.label} connects to {len(connected_edges)} memory relationship(s).")
    return matches[:limit]


def _add_node(
    nodes: dict[str, GraphNode],
    weights: Counter[str],
    node_id: str,
    label: str,
    node_type: str,
) -> None:
    weights[node_id] += 1
    if node_id not in nodes:
        nodes[node_id] = GraphNode(id=node_id, label=label, type=node_type, weight=1)

