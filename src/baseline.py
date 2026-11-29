from pathlib import Path
import numpy as np

from src.llm import client, generate_text

EMBEDDING_MODEL = "gemini-embedding-001"

def embed_text(text: str) -> np.ndarray:
    result = client.models.embed_content(
        model=EMBEDDING_MODEL,
        contents=text,
    )

    if not result.embeddings:
        raise RuntimeError("Embeddingを取得できませんでした")

    values = result.embeddings[0].values
    if values is None:
        raise RuntimeError("Embeddingが空でした")

    return np.asarray(values, dtype=float)

def load_documents() -> list[str]:
    text = Path(
        "data/documents/sample.txt"
    ).read_text(encoding="utf-8")

    return [
        line.strip()
        for line in text.splitlines()
        if line.strip()
    ]

def build_index(documents: list[str]):
    vectors = [
        embed_text(doc)
        for doc in documents
    ]

    return np.vstack(vectors)

def retrieve(
        question: str,
        documents: list[str],
        vectors: np.ndarray,
        top_k: int = 2,
) -> list[str]:

    query_vector = embed_text(question)

    dot = vectors @ query_vector

    norms = (
        np.linalg.norm(vectors, axis=1)
        * np.linalg.norm(query_vector)
    )

    scores = dot / np.maximum(norms, 1e-12)

    indices = np.argsort(scores)[::-1][:top_k]

    return [
        documents[i]
        for i in indices
    ]

def answer_with_rag(
        question: str,
        documents: list[str],
        vectors: np.ndarray,
        top_k: int = 2,
) -> dict:

    retrieved = retrieve(
        question,
        documents,
        vectors,
        top_k,
    )

    context = "\n".join(retrieved)

    prompt = f"""
あなたは与えられた情報のみを使って
質問に回答するAIです。

ルール:
- 情報にないことは推測しない
- 回答できないことは「不明です」と答える
- 日本語で簡潔に回答する

参考情報:
{context}

質問:
{question}
"""
    answer = generate_text(prompt)

    return {
        "answer": answer,
        "context": context,
    }

if __name__ == "__main__":
    documents = load_documents()
    vectors = build_index(documents)

    question = "アリスの所属する組織の拠点はどこ？"

    result = answer_with_rag(
        question,
        documents,
        vectors,
        top_k=4,
    )

    print("検索された文章:")
    print(result["context"])

    print("\n回答:")
    print(result["answer"])
