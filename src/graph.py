import json
from pathlib import Path

import networkx as nx

def build_graph(data: dict) -> nx.MultiDiGraph:
    graph = nx.MultiDiGraph()

    for entity in data["entities"]:
        graph.add_node(
            entity["name"],
            entiy_type=entity["type"],
        )

    for relation in data["relations"]:
        graph.add_edge(
            relation["source"],
            relation["target"],
            relation=relation["relation"],
        )

    return graph

if __name__ == "__main__":
    data = json.loads(
        Path("data/graph.json").read_text(
            encoding="utf-8"
        )
    )

    graph = build_graph(data)

    print("ノード数:", graph.number_of_nodes())
    print("エッジ数:", graph.number_of_edges())

    print("\nノード一覧:")
    for node, attributes in graph.nodes(data=True):
        print(node, attributes)

    print("\n関係一覧")
    for source, target, attributes in graph.edges(data=True):
            print(
                source,
                "→",
                target,
                ":",
                attributes["relation"],
            )
