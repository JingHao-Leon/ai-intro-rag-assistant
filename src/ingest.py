"""文档加载 + 切分

支持：
- PDF（pypdf）
- DOCX（python-docx）
- Markdown（markdown + bs4）
- TXT（纯文本）

输出：corpus/chunks.json
[
  {
    "chunk_id": "filename::chunk_0001",
    "source": "filename.pdf",
    "page": 3,                  # 可选
    "text": "..."
  },
  ...
]
"""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Iterable

from . import config


# ---------- 文档加载 ----------

def load_pdf(path: Path) -> Iterable[dict]:
    from pypdf import PdfReader

    reader = PdfReader(str(path))
    for page_idx, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        text = _clean_text(text)
        if text:
            yield {"text": text, "page": page_idx}


def load_docx(path: Path) -> Iterable[dict]:
    from docx import Document

    doc = Document(str(path))
    for i, para in enumerate(doc.paragraphs, start=1):
        text = _clean_text(para.text)
        if text:
            yield {"text": text, "page": i}


def load_md(path: Path) -> Iterable[dict]:
    import markdown
    from bs4 import BeautifulSoup

    md_text = path.read_text(encoding="utf-8")
    html = markdown.markdown(md_text, extensions=["extra", "tables"])
    soup = BeautifulSoup(html, "html.parser")
    # 按 h1/h2/h3 切片
    sections: list[str] = []
    current: list[str] = []
    for tag in soup.find_all(["h1", "h2", "h3", "p", "li"]):
        if tag.name in ("h1", "h2", "h3") and current:
            sections.append("\n".join(current))
            current = [tag.get_text(strip=True)]
        else:
            txt = tag.get_text(strip=True)
            if txt:
                current.append(txt)
    if current:
        sections.append("\n".join(current))

    for i, sec in enumerate(sections, start=1):
        sec = _clean_text(sec)
        if sec:
            yield {"text": sec, "page": i}


def load_txt(path: Path) -> Iterable[dict]:
    text = path.read_text(encoding="utf-8", errors="ignore")
    text = _clean_text(text)
    if text:
        yield {"text": text, "page": 1}


_LOADERS = {
    ".pdf": load_pdf,
    ".docx": load_docx,
    ".md": load_md,
    ".txt": load_txt,
}


def _clean_text(s) -> str:
    """清掉空白行、特殊字符；防御 None / 非 str"""
    if not s:
        return ""
    if not isinstance(s, str):
        s = str(s)
    s = re.sub(r"\u00a0", " ", s)  # 不间断空格
    s = re.sub(r"[ \t]+", " ", s)
    s = re.sub(r"\n{3,}", "\n\n", s)
    return s.strip()


def load_document(path: Path) -> list[dict]:
    """加载单个文档，返回 [{text, page}, ...]"""
    ext = path.suffix.lower()
    loader = _LOADERS.get(ext)
    if loader is None:
        print(f"  [跳过] 不支持的文件类型：{ext} ({path.name})")
        return []
    return list(loader(path))


# ---------- 切分 ----------

def split_text(text: str, chunk_size: int, overlap: int) -> list[str]:
    """简单的字符级切分（中文友好，按段落优先）

    策略：先按段落切；段落太长则按句号切；句号之间用 chunk_size 兜底。
    """
    if len(text) <= chunk_size:
        return [text]

    chunks: list[str] = []
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]

    buf = ""
    for para in paragraphs:
        if len(buf) + len(para) + 1 <= chunk_size:
            buf = (buf + "\n" + para).strip()
        else:
            if buf:
                chunks.append(buf)
            # 单段超长：按句子切
            if len(para) > chunk_size:
                sentences = re.split(r"(?<=[。！？!?；;])", para)
                sub_buf = ""
                for s in sentences:
                    if len(sub_buf) + len(s) <= chunk_size:
                        sub_buf += s
                    else:
                        if sub_buf:
                            chunks.append(sub_buf.strip())
                        sub_buf = s
                if sub_buf:
                    chunks.append(sub_buf.strip())
                buf = ""
            else:
                buf = para

    if buf:
        chunks.append(buf)

    # 加 overlap：把每片前 overlap 字拼到下一片开头
    if overlap > 0 and len(chunks) > 1:
        overlapped: list[str] = []
        for i, c in enumerate(chunks):
            if i == 0:
                overlapped.append(c)
            else:
                prev_tail = chunks[i - 1][-overlap:] if len(chunks[i - 1]) > overlap else chunks[i - 1]
                overlapped.append(prev_tail + "\n" + c)
        chunks = overlapped

    return chunks


def build_corpus() -> list[dict]:
    """扫描 docs/ 下所有支持的文件，构建 chunks 列表"""
    config.ensure_dirs()

    if not config.DOCS_DIR.exists():
        print(f"[错误] 文档目录不存在：{config.DOCS_DIR}")
        print("        请把你的课程材料（PDF/DOCX/MD/TXT）放进 docs/")
        return []

    files = sorted(
        p for p in config.DOCS_DIR.iterdir()
        if p.is_file() and p.suffix.lower() in _LOADERS
    )

    if not files:
        print(f"[警告] {config.DOCS_DIR} 下没找到可处理的文档")
        print("        支持格式：.pdf  .docx  .md  .txt")
        return []

    print(f"[加载] 发现 {len(files)} 个文档：")
    for p in files:
        print(f"   - {p.name}")

    all_chunks: list[dict] = []

    for path in files:
        print(f"[处理] {path.name}")
        sections = load_document(path)
        n_section = 0
        n_chunk = 0
        for sec in sections:
            n_section += 1
            for j, ck in enumerate(split_text(sec["text"], config.CHUNK_SIZE, config.CHUNK_OVERLAP)):
                ck_id = f"{path.stem}::sec{n_section:04d}::chunk{j:03d}"
                ck_hash = hashlib.md5(ck.encode("utf-8")).hexdigest()[:8]
                all_chunks.append({
                    "chunk_id": ck_id,
                    "source": path.name,
                    "page": sec["page"],
                    "text": ck,
                    "hash": ck_hash,
                })
                n_chunk += 1
        print(f"       {n_section} 节 → {n_chunk} 片")

    # 持久化
    out_path = config.CORPUS_DIR / "chunks.json"
    out_path.write_text(
        json.dumps(all_chunks, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"\n[完成] 共 {len(all_chunks)} 个切片，写入 {out_path}")
    return all_chunks


if __name__ == "__main__":
    build_corpus()