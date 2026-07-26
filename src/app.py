"""Gradio 界面（Gradio 6.x 兼容版 · 极简实现）

用 gr.ChatInterface（最简 API） + gr.HTML 显示参考资料。
避免手动管 history 类型，减少出错点。
"""

from __future__ import annotations

import time

import gradio as gr

from . import config
from .rag import Answer, ask


# ---------- 样式 ----------
CUSTOM_CSS = """
.thinking-box {
    background: #f5f5f7;
    border-left: 4px solid #8e8e93;
    padding: 12px 16px;
    border-radius: 6px;
    font-size: 13px;
    color: #6e6e73;
    white-space: pre-wrap;
    margin-bottom: 12px;
}
.hit-item {
    background: #fff;
    border: 1px solid #e5e5ea;
    border-radius: 6px;
    padding: 8px 12px;
    margin-bottom: 6px;
    font-size: 13px;
}
.hit-score {
    color: #34c759;
    font-weight: 600;
}
footer {display: none !important;}
"""


EXAMPLE_QUESTIONS = [
    "KNN 算法的核心思想是什么？K 值怎么选？",
    "请解释一下梯度下降法的原理",
    "CNN 的卷积层和池化层各自起什么作用？",
    "什么是过拟合？常用的解决方法有哪些？",
    "请介绍 Transformer 的自注意力机制",
    "Prompt 工程有哪些常用技巧？",
    "RAG 是什么？它和微调有什么区别？",
    "DeepSeek-R1 模型的'思考链'是怎么实现的？",
]


def _render_hits(hits) -> str:
    if not hits:
        return "<i>未检索到相关参考资料</i>"
    rows = []
    for i, h in enumerate(hits, start=1):
        snippet = h.text[:200].replace("\n", " ")
        if len(h.text) > 200:
            snippet += "..."
        rows.append(
            f'<div class="hit-item">'
            f'<div class="hit-score">[{i}] 相似度 {h.score:.3f}</div>'
            f'<div><b>{h.source}</b> · 第 {h.page} 节</div>'
            f'<div style="color:#6e6e73;margin-top:4px;">{snippet}</div>'
            f'</div>'
        )
    return "\n".join(rows)


def _format_answer(a: Answer, elapsed: float) -> str:
    parts = []
    if a.thinking:
        parts.append(
            "<details><summary>🧠 <b>思考过程</b>（点击展开）</summary>"
            f'<div class="thinking-box">{a.thinking}</div></details>'
        )
    parts.append(a.answer)
    meta = (
        f"\n\n---\n"
        f"<sub>⏱ 耗时 {elapsed:.1f}s · "
        f"📚 参考资料 {len(a.hits)} 条 · "
        f"🤖 模型 {config.DEEPSEEK_MODEL} · "
        f"💰 prompt {a.prompt_tokens}+completion {a.completion_tokens} tokens</sub>"
    )
    return "\n\n".join(parts) + meta


def _do_query(question: str) -> tuple[str, str]:
    """同步跑一次 RAG，返回 (display_text, hits_html)

    不抛异常，错误信息直接展示给用户。
    """
    question = str(question or "").strip()
    if not question:
        return "（请输入问题）", "<i>（请输入问题）</i>"

    try:
        t0 = time.time()
        a = ask(question, show_thinking=True)
        elapsed = time.time() - t0
        return _format_answer(a, elapsed), _render_hits(a.hits)
    except Exception as e:
        msg = (
            f"⚠️ **出错了**：{type(e).__name__}: {e}\n\n"
            "排查清单：\n"
            "- `.env` 里 `DEEPSEEK_API_KEY` 是否填好？（填完后 `chmod 600 .env`）\n"
            "- 网络能否访问 `api.deepseek.com`？\n"
            "- DeepSeek 账户余额是否充足？到 https://platform.deepseek.com 充值\n"
            "- 向量库是否已构建？跑 `ls vectorstore/` 看 chroma.sqlite3\n"
            "- 详细堆栈见终端"
        )
        return msg, f"<i>检索失败：{e}</i>"


def build_ui() -> gr.Blocks:
    """构造 UI（不用 ChatInterface，自己管流式更新）"""
    with gr.Blocks(title="《人工智能导论》知识问答助手") as demo:
        gr.Markdown(
            f"""
# 📚 《人工智能导论》知识问答助手

> 基于 **DeepSeek-R1** 云端 API + 本地 RAG 知识库构建 · 课程专属智能学习助手

**模型**： `{config.DEEPSEEK_MODEL}`（DeepSeek 官方 API）
**知识库**： {config.CHROMA_COLLECTION_NAME}
**检索参数**： top_k={config.TOP_K} · 阈值={config.SCORE_THRESHOLD}
"""
        )

        with gr.Row():
            with gr.Column(scale=3):
                chatbot = gr.Chatbot(
                    label="对话",
                    height=500,
                    show_label=False,
                    avatar_images=("🧑‍🎓", "🤖"),
                )
                with gr.Row():
                    msg = gr.Textbox(
                        label="",
                        placeholder="请输入你的问题（Enter 发送，Shift+Enter 换行）",
                        scale=5,
                        show_label=False,
                    )
                    send = gr.Button("发送", variant="primary", scale=1)
                gr.Examples(
                    examples=[[q] for q in EXAMPLE_QUESTIONS],
                    inputs=msg,
                    label="💡 试试这些问题",
                )

            with gr.Column(scale=2):
                gr.Markdown("### 📖 参考资料")
                hits_panel = gr.HTML(value="<i>提问后这里会展示检索到的相关课程材料</i>")
                gr.Markdown(
                    """
---
### 🛠 系统说明
- **云端 LLM**：DeepSeek 官方 API（深度求索，国产，速度快、价格低）
- **本地知识库**：课程材料、BGE 向量、ChromaDB 全部在本地，数据不出本机
- **思考链**：DeepSeek-R1 的推理过程可展开查看
- **RAG 流程**：课程材料 → 切片 → 向量化 → 检索 → 构造 prompt → 云端 LLM → 回答
"""
                )

        # ---------- 事件（手动管 history，用 messages 格式） ----------
        def _on_submit(message: str, history: list):
            message = str(message or "").strip()
            if not message:
                return "", history or []
            history = list(history or []) + [{"role": "user", "content": message}]
            return "", history

        def _on_respond(history: list):
            history = list(history or [])
            if not history or history[-1].get("role") != "user":
                yield history, "<i>等待提问...</i>"
                return
            user_msg = history[-1]["content"]
            display_text, hits_html = _do_query(user_msg)
            new_history = history + [{"role": "assistant", "content": display_text}]
            yield new_history, hits_html

        msg.submit(
            _on_submit,
            inputs=[msg, chatbot],
            outputs=[msg, chatbot],
            queue=False,
        ).then(
            _on_respond,
            inputs=[chatbot],
            outputs=[chatbot, hits_panel],
        )
        send.click(
            _on_submit,
            inputs=[msg, chatbot],
            outputs=[msg, chatbot],
            queue=False,
        ).then(
            _on_respond,
            inputs=[chatbot],
            outputs=[chatbot, hits_panel],
        )

    return demo


def main():
    config.ensure_dirs()
    demo = build_ui()
    demo.launch(
        server_name="127.0.0.1",
        server_port=config.GRADIO_PORT,
        share=False,
        inbrowser=True,
        theme=gr.themes.Soft(),
        css=CUSTOM_CSS,
    )


if __name__ == "__main__":
    main()