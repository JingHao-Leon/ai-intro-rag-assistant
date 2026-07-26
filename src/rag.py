"""RAG 主流程：检索 → 构造 prompt → 调 DeepSeek 官方 API

DeepSeek 官方 API（api.deepseek.com）兼容 OpenAI 协议。
- R1 模型（deepseek-reasoner）返回的 `reasoning_content` 字段是思考链
- `content` 字段是最终答案
"""

from __future__ import annotations

import re
import time
from dataclasses import dataclass

from openai import OpenAI

from . import config
from .prompt import render_prompt
from .retriever import Hit, retrieve


_THINK_RE = re.compile(r"<think>(.*?)</think>", re.DOTALL)


@dataclass
class Answer:
    thinking: str        # 思考链（不含 <think> 标签）
    answer: str          # 最终答案
    hits: list[Hit]      # 检索到的资料
    raw: str             # 模型原始输出
    elapsed_sec: float = 0.0
    prompt_tokens: int = 0
    completion_tokens: int = 0


def _get_client() -> OpenAI:
    if not config.DEEPSEEK_API_KEY:
        raise RuntimeError(
            "未配置 DEEPSEEK_API_KEY！\n"
            "请在 .env 里填：\n"
            "  DEEPSEEK_API_KEY=sk-xxxxxxxx\n"
            "然后 chmod 600 .env 防止泄露\n\n"
            "申请地址：https://platform.deepseek.com/api_keys"
        )
    return OpenAI(
        api_key=config.DEEPSEEK_API_KEY,
        base_url=config.DEEPSEEK_BASE_URL,
    )


def _split_thinking(raw: str) -> tuple[str, str]:
    """从 raw 里拆出 <think>...</think> 和正文"""
    if not isinstance(raw, str):
        raw = str(raw) if raw is not None else ""
    m = _THINK_RE.search(raw)
    if not m:
        return "", raw.strip()
    thinking = m.group(1).strip()
    answer = _THINK_RE.sub("", raw).strip()
    return thinking, answer


def _synthesize_thinking(question: str, hits: list[Hit]) -> str:
    """当 R1 关闭或没返回思考链时，合成一段"思考过程"展示

    对学生教学场景更有价值——让他们看见"AI 是怎么一步步找到答案的"。
    """
    if not hits:
        return (
            "💭 思考过程（自动生成）\n\n"
            f"问题：{question}\n\n"
            "在知识库里没有检索到高度相关的资料。\n"
            "将主要依赖模型自有知识回答，请注意：未启用 RAG 时答案可能存在幻觉。"
        )
    lines = [
        "💭 思考过程（自动生成 · 基于检索流程）",
        "",
        f"问题：{question}",
        "",
        "我按照以下步骤在知识库里搜索相关资料：",
        "",
    ]
    for i, h in enumerate(hits, start=1):
        snippet = h.text.replace("\n", " ")[:120]
        lines.append(
            f"{i}. [{h.score:.3f}] 来自《{h.source}》第 {h.page} 节\n"
            f"   \"{snippet}{'...' if len(h.text) > 120 else ''}\""
        )
    lines.append("")
    lines.append("基于以上检索到的参考资料，我将组织一个结构清晰的回答。")
    return "\n".join(lines)


def _call_deepseek(system: str, user: str) -> tuple[str, str | None, int, int]:
    """调用 DeepSeek 官方 API

    返回 (content, reasoning_content, prompt_tokens, completion_tokens)
    - content: 最终答案
    - reasoning_content: 思考链（R1 模型才有，V3 是 None）
    """
    client = _get_client()
    resp = client.chat.completions.create(
        model=config.DEEPSEEK_MODEL,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        temperature=config.TEMPERATURE,
        max_tokens=config.MAX_TOKENS,
        stream=False,
    )
    msg = resp.choices[0].message
    content = msg.content or ""

    # R1 模型：思考链在 reasoning_content 字段
    # 兼容属性访问和 dict 访问
    reasoning = getattr(msg, "reasoning_content", None)
    if reasoning is None and isinstance(msg, dict):
        reasoning = msg.get("reasoning_content")

    usage = getattr(resp, "usage", None)
    pt = getattr(usage, "prompt_tokens", 0) if usage else 0
    ct = getattr(usage, "completion_tokens", 0) if usage else 0

    return content, reasoning, pt, ct


def ask(question: str, top_k: int | None = None, threshold: float | None = None,
        show_thinking: bool = True) -> Answer:
    """对外接口：问一个问题，返回 Answer"""
    if not question.strip():
        return Answer(thinking="", answer="（请输入问题）", hits=[], raw="")

    t0 = time.time()
    hits = retrieve(question, top_k=top_k, threshold=threshold)
    system, user = render_prompt(question, hits)

    content, reasoning, pt, ct = _call_deepseek(system, user)
    elapsed = time.time() - t0

    # 思考链处理
    thinking = ""
    if reasoning:
        # R1 模型：直接用 reasoning_content
        thinking = reasoning.strip()
    elif "<think>" in content:
        # 兜底：如果 content 里也有 <think> 标签（罕见）
        thinking, content = _split_thinking(content)
    else:
        # 没有思考链 → 用检索过程合成
        thinking = _synthesize_thinking(question, hits) if show_thinking else ""

    if not show_thinking:
        thinking = ""

    # 把命中信息 + 用量塞到 raw 后面（调试用）
    raw = content
    if reasoning:
        raw = f"<think>{reasoning}</think>\n{content}"

    return Answer(
        thinking=thinking,
        answer=content,
        hits=hits,
        raw=raw,
        elapsed_sec=elapsed,
        prompt_tokens=pt,
        completion_tokens=ct,
    )


if __name__ == "__main__":
    q = input("问：").strip()
    if q:
        try:
            a = ask(q, show_thinking=True)
            print(f"\n===== 思考链 (前 600 字) =====")
            print(a.thinking[:600] + ("..." if len(a.thinking) > 600 else ""))
            print(f"\n===== 答案 =====")
            print(a.answer)
            print(f"\n===== 参考资料 =====")
            for h in a.hits:
                print(f"  [{h.score:.3f}] {h.source} §{h.page}")
            print(f"\n===== 用量 =====")
            print(f"  耗时 {a.elapsed_sec:.1f}s · prompt {a.prompt_tokens} tokens · completion {a.completion_tokens} tokens")
        except Exception as e:
            print(f"\n[错误] {type(e).__name__}: {e}")