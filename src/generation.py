import json

from pathlib import Path

import networkx as nx

from src.graph import build_graph
from src.retrieval import (
    retrieve_subgraph,
    format_subgraph,
)
from src.llm import generate_text

def find_entity(
    question: str,
    graph: nx.MultiDiGraph,
) -> str | None:

    nodes = sorted(graph.nodes, key=len, reverse=True)

    for node in nodes:
        if node in question:
            return node

    return None

def answer_question(
    question: str,
    graph: nx.MultiDiGraph,
    max_hops: int = 2,
) -> dict:

    start_node = find_entity(question, graph)

    if start_node is None:
        return {
            "answer": "質問に対応するエンティティが見つかりません。",
            "start_node": None,
            "context": "",
        }

    subgraph = retrieve_subgraph(
        graph,
        start_node=start_node,
        max_hops=max_hops,
    )

    context = format_subgraph(subgraph)

    prompt = f"""
あなたは知識グラフを参照して回答するAIです。

以下の知識グラフの情報だけを根拠に、
質問に日本語で回答してください。

ルール:
- グラフにない情報を推測しない
- 関係の向きに注意する
- 回答できない場合は「不明です」と答える
- 簡潔に回答する

知識グラフ:
{context}

質問:
{question}
"""

    answer = generate_text(prompt)

    return {
        "answer": answer,
        "start_node": start_node,
        "context": context,
    }


if __name__ == "__main__":

    graph_data = json.loads(
        Path("data/graph.json").read_text(
            encoding="utf-8"
        )
    )

    graph = build_graph(graph_data)

    print("GraphRAG 質問システム")
    print("終了する場合は exit と入力")

    while True:
        question = input("\n質問: ").strip()

        if question.lower() == "exit":
            break

        if not question:
            continue

        try:
            result = answer_question(
                question,
                graph,
                max_hops=2,
            )

            print("\n検索開始ノード:")
            print(result["start_node"])

            print("\n検索された情報:")
            print(result["context"])

            print("\nAIの回答:")
            print(result["answer"])

        except Exception as error:
            print("エラー:", error)

