import json
from pathlib import Path

import networkx as nx

from src.graph import build_graph

def retrieve_subgraph(
        graph: nx.MultiDiGraph,
        start_node: str,
        max_hops: int = 2,
) -> nx.MultiDiGraph:

    if start_node not in graph:
        raise ValueError(
            f"ノード '{start_node}' が見つかりません"
        )

    if max_hops < 0:
        raise ValueError("max_hopsは0以上にしてください")

    undirected = graph.to_undirected()

    distances = nx.single_source_shortest_path_length(
        undirected,
        source=start_node,
        cutoff=max_hops,
    )

    subgraph = graph.subgraph(distances.keys()).copy()

    return subgraph

def format_subgraph(graph: nx.MultiGraph) -> str:
    lines = []

    for source, target, data in graph.edges(data=True):
        relation = data.get("relation", "不明")

        lines.append(
            f"{source} --[{relation}]--> {target}"
        )

    if not lines:
        return "関連する関係が見つかりませんでした。"

    return "\n".join(sorted(lines))

if __name__ == "__main__":

    graph_data = json.loads(
        Path("data/graph.json").read_text(
            encoding="utf-8"
        )
    )

    graph = build_graph(graph_data)

    start_node = "アリス"

    subgraph = retrieve_subgraph(
        graph,
        start_node=start_node,
        max_hops=2,
    )

    print(f"検索対象: {start_node}")
    print("最大ホップ数: 2")

    print("\n取得ノード:")
    for node in subgraph.nodes():
        print("-", node)

    print("\n取得した関係:")
    print(format_subgraph(subgraph))
