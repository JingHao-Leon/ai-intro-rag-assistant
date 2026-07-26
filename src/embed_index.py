"""向量化 + 入库（ChromaDB）

把 corpus/chunks.json 里的切片向量化，写入 ChromaDB。
下次启动时如果 collection 已存在且 force=False，直接跳过。
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from . import config


def get_embedding_model():
    """懒加载 embedding 模型（首次较慢）"""
    # 镜像地址（解决国内出网慢/被墙）
    import os
    if config.HF_ENDPOINT:
        os.environ["HF_ENDPOINT"] = config.HF_ENDPOINT
        os.environ["HF_HUB_ENDPOINT"] = config.HF_ENDPOINT

    from sentence_transformers import SentenceTransformer

    cache_dir = config.PROJECT_ROOT / ".bge_cache"
    cache_dir.mkdir(exist_ok=True)

    print(f"[Embedding] 加载模型 {config.EMBEDDING_MODEL} ({config.EMBEDDING_DEVICE}) ...")
    model = SentenceTransformer(
        config.EMBEDDING_MODEL,
        device=config.EMBEDDING_DEVICE,
        cache_folder=str(cache_dir),
    )
    return model


def get_chroma_client():
    import chromadb

    return chromadb.PersistentClient(path=str(config.VECTORSTORE_DIR))


def build_index(force: bool = False) -> int:
    """构建/重建向量索引

    返回入库的切片数量
    """
    corpus_path = config.CORPUS_DIR / "chunks.json"
    if not corpus_path.exists():
        print(f"[错误] {corpus_path} 不存在，请先跑：python -m src.ingest")
        return 0

    chunks = json.loads(corpus_path.read_text(encoding="utf-8"))
    if not chunks:
        print("[警告] 知识库为空")
        return 0

    print(f"[加载] {len(chunks)} 个切片")

    client = get_chroma_client()
    collection = client.get_or_create_collection(
        name=config.CHROMA_COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"},
    )

    if collection.count() > 0 and not force:
        print(f"[跳过] 向量库已有 {collection.count()} 条；如要重建请加 --force")
        return collection.count()

    if force and collection.count() > 0:
        print(f"[重建] 删除旧索引（{collection.count()} 条）")
        client.delete_collection(config.CHROMA_COLLECTION_NAME)
        collection = client.create_collection(
            name=config.CHROMA_COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"},
        )

    embed_model = get_embedding_model()

    # 批量向量化
    texts = [c["text"] for c in chunks]
    print(f"[Embedding] 向量化 {len(texts)} 条 ...")
    embeddings = embed_model.encode(
        texts,
        batch_size=32,
        show_progress_bar=True,
        normalize_embeddings=True,
    ).tolist()

    # 入库（分批写，避开 Chroma 单次 batch 限制）
    BATCH = 256
    for i in range(0, len(chunks), BATCH):
        batch_chunks = chunks[i:i + BATCH]
        batch_embs = embeddings[i:i + BATCH]
        collection.add(
            ids=[c["chunk_id"] for c in batch_chunks],
            embeddings=batch_embs,
            documents=[c["text"] for c in batch_chunks],
            metadatas=[
                {"source": c["source"], "page": c["page"], "hash": c["hash"]}
                for c in batch_chunks
            ],
        )
    print(f"[完成] 入库 {collection.count()} 条 → {config.VECTORSTORE_DIR}")
    return collection.count()


if __name__ == "__main__":
    force = "--force" in sys.argv
    build_index(force=force)