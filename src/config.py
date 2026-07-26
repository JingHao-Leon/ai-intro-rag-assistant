"""AI 导论期末大作业 RAG — 配置模块

所有路径常量、模型名、检索参数都从 .env 加载，集中在这一处。
"""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

# 项目根目录：src/config.py -> ../../
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# 加载 .env
load_dotenv(PROJECT_ROOT / ".env")


# ---------- 模型（DeepSeek 官方 API） ----------
DEEPSEEK_API_KEY: str = os.getenv("DEEPSEEK_API_KEY", "").strip()
DEEPSEEK_BASE_URL: str = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
DEEPSEEK_MODEL: str = os.getenv("DEEPSEEK_MODEL", "deepseek-reasoner")
# 兼容旧字段名（Ollama 时期的）
OLLAMA_MODEL: str = DEEPSEEK_MODEL  # 别名兼容旧引用

EMBEDDING_MODEL: str = os.getenv("EMBEDDING_MODEL", "BAAI/bge-small-zh-v1.5")
EMBEDDING_DEVICE: str = os.getenv("EMBEDDING_DEVICE", "cpu")  # macOS mps / cpu

# HuggingFace 镜像（出网慢时用）
HF_ENDPOINT: str = os.getenv("HF_ENDPOINT", "https://hf-mirror.com")
os.environ.setdefault("HF_ENDPOINT", HF_ENDPOINT)


# ---------- 路径 ----------
DOCS_DIR: Path = PROJECT_ROOT / "docs"
CORPUS_DIR: Path = PROJECT_ROOT / "corpus"
VECTORSTORE_DIR: Path = PROJECT_ROOT / "vectorstore"
OUTPUTS_DIR: Path = PROJECT_ROOT / "outputs"
TESTS_DIR: Path = PROJECT_ROOT / "tests"


# ---------- 切分 ----------
CHUNK_SIZE: int = int(os.getenv("CHUNK_SIZE", "400"))
CHUNK_OVERLAP: int = int(os.getenv("CHUNK_OVERLAP", "80"))


# ---------- 检索 ----------
TOP_K: int = int(os.getenv("TOP_K", "4"))
SCORE_THRESHOLD: float = float(os.getenv("SCORE_THRESHOLD", "0.25"))


# ---------- 生成 ----------
TEMPERATURE: float = float(os.getenv("TEMPERATURE", "0.3"))
MAX_TOKENS: int = int(os.getenv("MAX_TOKENS", "4096"))

GRADIO_PORT: int = int(os.getenv("GRADIO_PORT", "7860"))


# ---------- Chroma ----------
CHROMA_COLLECTION_NAME: str = "ai_intro_corpus"


def ensure_dirs() -> None:
    """确保所有目录存在"""
    for d in (DOCS_DIR, CORPUS_DIR, VECTORSTORE_DIR, OUTPUTS_DIR, TESTS_DIR):
        d.mkdir(parents=True, exist_ok=True)


if __name__ == "__main__":
    ensure_dirs()
    print(f"PROJECT_ROOT  = {PROJECT_ROOT}")
    print(f"DEEPSEEK_MODEL = {DEEPSEEK_MODEL}")
    print(f"DEEPSEEK_BASE  = {DEEPSEEK_BASE_URL}")
    print(f"API_KEY set    = {bool(DEEPSEEK_API_KEY)}")
    print(f"EMBEDDING_MODEL = {EMBEDDING_MODEL}")
    print(f"CHUNK_SIZE    = {CHUNK_SIZE} (overlap={CHUNK_OVERLAP})")
    print(f"TOP_K         = {TOP_K} (threshold={SCORE_THRESHOLD})")