
import json
from pathlib import Path


def main():
    # 実験結果を読み込む
    results = json.loads(
        Path("results/compare.json").read_text(
            encoding="utf-8"
        )
    )

    # 正解データを読み込む
    questions = json.loads(
        Path("data/questions.json").read_text(
            encoding="utf-8"
        )
    )

    # 質問IDをキーとする辞書を作成
    expected_answers = {
        item["id"]: item["expected_answer"]
        for item in questions
    }

    if not results:
        raise ValueError("実験結果が空です")

    for method in ["rag", "graph_rag"]:

        correct = 0
        total = len(results)

        for result in results:

            question_id = result["id"]
            answer = result[method]["answer"]

            expected = expected_answers[question_id]

            if expected in answer:
                correct += 1

        accuracy = correct / total

        print(f"\n{method}")
        print(f"正解数: {correct}/{total}")
        print(f"キーワード一致率: {accuracy:.2%}")


if __name__ == "__main__":
    main()
