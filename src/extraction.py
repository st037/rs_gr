import json
from pathlib import Path

from google.genai import types

from src.llm import client

def extract_graph(text: str) -> dict:
    prompt = f"""
次の文章から知識グラフを構築するための
エンティティと関係を抽出してください。

ルール:
- エンティティは人物、組織、場所など
- 関係は文章に明記されているものだけ
- 関係の向きに注意する
- 推測で情報を追加しない

文章:
{text}
"""

    response = client.models.generate_content(
        model="gemini-3.6-flash",
        contents=prompt,
        
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_json_schema={
                "type": "object",
                "properties": {
                    "entities": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "name": {"type": "string"},
                                "type": {"type": "string"},
                            },
                            "required": ["name", "type"],
                        },
                    },
                    "relations": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "source": {"type": "string"},
                                "target": {"type": "string"},
                                "relation": {"type": "string"},
                            },
                            "required": [
                                "source",
                                "target",
                                "relation",
                            ],
                        },
                    },
                },
                "required": ["entities", "relations"],
            },
        ),

    )

    if not response.text:
        raise RuntimeError("抽出結果が空でした")

    return json.loads(response.text)

if __name__ == "__main__":
    document = Path(
        "data/documents/sample.txt"
    ).read_text(encoding="utf-8")

    graph_data = extract_graph(document)

    output_path = Path("data/graph.json")

    output_path.write_text(
        json.dumps(
            graph_data,
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    print(
        json.dumps(
            graph_data,
            ensure_ascii=False,
            indent=2,  
        )
    )
