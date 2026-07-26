"""检索模块

从 ChromaDB 里根据 query 检索 top_k 切片。
"""

from __future__ import annotations

from dataclasses import dataclass

from . import config
from .embed_index import get_chroma_client, get_embedding_model


@dataclass
class Hit:
    text: str
    source: str
    page: int
    score: float   # cosine 相似度（越大越相关，0~1）


def retrieve(query: str, top_k: int | None = None, threshold: float | None = None) -> list[Hit]:
    """根据 query 检索相关切片"""
    top_k = top_k or config.TOP_K
    threshold = threshold if threshold is not None else config.SCORE_THRESHOLD

    client = get_chroma_client()
    collection = client.get_or_create_collection(
        name=config.CHROMA_COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"},
    )

    if collection.count() == 0:
        print("[警告] 向量库为空，请先跑 ingest + embed_index")
        return []

    embed_model = get_embedding_model()
    # 处理中文查询时建议加指令前缀（BGE 官方建议）
    query_for_embed = query
    if config.EMBEDDING_MODEL.lower().endswith("zh"):
        query_for_embed = f"为这个句子生成表示以用于检索相关文章：{query}"
    q_emb = embed_model.encode([query_for_embed], normalize_embeddings=True).tolist()

    results = collection.query(
        query_embeddings=q_emb,
        n_results=top_k,
    )

    hits: list[Hit] = []
    if not results["documents"]:
        return hits

    for doc, meta, dist in zip(
        results["documents"][0],
        results["metadatas"][0],
        results["distances"][0],
    ):
        # cosine 距离 → 相似度（1 - distance，因为 normalize 了）
        score = 1.0 - dist
        if score < threshold:
            continue
        hits.append(Hit(
            text=doc,
            source=meta["source"],
            page=meta.get("page", 0),
            score=score,
        ))
    return hits


if __name__ == "__main__":
    # 简单自测
    q = input("请输入问题：").strip()
    if q:
        for h in retrieve(q):
            print(f"\n[{h.score:.3f}] {h.source} (p.{h.page})")
            print(f"  {h.text[:120]}...")