
# experiments/compare.py

import json
import time
from pathlib import Path

from src.graph import build_graph
from src.generation import answer_question
from src.baseline import (
    load_documents,
    build_index,
    answer_with_rag,
)


def main():
    # 通常RAGの検索データを準備
    documents = load_documents()
    vectors = build_index(documents)

    # GraphRAGのグラフを準備
    graph_data = json.loads(
        Path("data/graph.json").read_text(
            encoding="utf-8"
        )
    )

    graph = build_graph(graph_data)

    questions = json.loads(
        Path("data/questions.json").read_text(
            encoding="utf-8"
        )
    )

    results = []

    for item in questions:
        question = item["question"]

        print(f"\n質問ID: {item['id']}")
        print(f"質問: {question}")
        print(f"種類: {item['category']}")

        # 通常RAG
        start = time.perf_counter()

        rag = answer_with_rag(
            question,
            documents,
            vectors,
            top_k=2,
        )

        rag_time = time.perf_counter() - start

        # GraphRAG
        start = time.perf_counter()

        graph_rag = answer_question(
            question,
            graph,
            max_hops=2,
        )

        graph_time = time.perf_counter() - start

        print("\n通常RAG:")
        print(rag["answer"])

        print("\nGraphRAG:")
        print(graph_rag["answer"])

        results.append({
            "id": item["id"],
            "question": question,
            "category": item["category"],
            "required_hops": item["required_hops"],
            "rag": {
                "answer": rag["answer"],
                "context": rag["context"],
                "time": rag_time,
            },
            "graph_rag": {
                "answer": graph_rag["answer"],
                "context": graph_rag["context"],
                "time": graph_time,
            },
        })

    Path("results").mkdir(exist_ok=True)

    Path("results/compare.json").write_text(
        json.dumps(
            results,
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    print("\n比較結果を保存しました")


if __name__ == "__main__":
    main()
