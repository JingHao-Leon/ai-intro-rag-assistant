"""Prompt 模板

支持：
- 课程知识问答（带 context）
- 不带 RAG 的纯 LLM 对照（用于消融实验）
"""

SYSTEM_PROMPT = """你是《人工智能导论》课程的智能学习助手。

## 回答格式（必须遵守）
每次回答前，必须先用 <think>...</think> 标签写下你的完整推理过程：
- 你在【参考资料】里定位到了哪些关键段落？
- 这些段落如何支持你的回答？
- 你的组织思路是什么？

然后在 </think> 之后给出最终答案。最终答案要结构清晰、举例丰富、用 LaTeX 写公式。

## 内容要求
1. 优先基于【参考资料】回答，并标注信息来源。
2. 资料未覆盖时，结合你自己的知识补充，但要明确说明"以下为模型自有知识"。
3. 不要编造教材中没有的具体页码、年岁或作者。
4. 使用学生友好的语言。
"""


USER_PROMPT_TEMPLATE = """【参考资料】
{context}

【学生问题】
{question}

请先在 <think>...</think> 标签里分析这个问题涉及哪些参考资料、你的回答思路是什么，然后给出最终答案。结尾标注：本回答参考自「{sources}」"""


NO_CONTEXT_PROMPT = """【学生问题】
{question}

请先在 <think>...</think> 标签里写下你的思考，然后给出最终答案（本次未启用 RAG 检索，基于模型自有知识）："""


def build_context(hits) -> str:
    """把检索结果拼成 context 块"""
    blocks = []
    for i, h in enumerate(hits, start=1):
        blocks.append(f"[资料{i}] 来源：{h.source}（第 {h.page} 节，相似度 {h.score:.3f}）\n{h.text}")
    return "\n\n".join(blocks) if blocks else "（未检索到相关参考资料）"


def build_sources(hits) -> str:
    """去重拼接资料来源"""
    seen: list[str] = []
    for h in hits:
        tag = f"{h.source} §{h.page}"
        if tag not in seen:
            seen.append(tag)
    return "、".join(seen) if seen else "无"


def render_prompt(question: str, hits) -> tuple[str, str]:
    """生成最终 (system, user) prompt"""
    if not hits:
        user = NO_CONTEXT_PROMPT.format(question=question)
    else:
        ctx = build_context(hits)
        src = build_sources(hits)
        user = USER_PROMPT_TEMPLATE.format(
            context=ctx,
            question=question,
            sources=src,
        )
    return SYSTEM_PROMPT, user