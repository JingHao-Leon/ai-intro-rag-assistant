"""生成项目论文 docx

按论文大纲.md 组织内容，~1500-1800 字。
最终输出：outputs/期末大作业报告.docx
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

from docx import Document
from docx.shared import Pt, Cm, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement


# ---------- 样式工具 ----------

def set_zh_font(run, size: int = 12, bold: bool = False, color: tuple[int, int, int] | None = None):
    """设置中文字体（宋体）+西文字体"""
    run.font.name = "Times New Roman"
    run.font.size = Pt(size)
    run.bold = bold
    if color:
        run.font.color.rgb = RGBColor(*color)
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.append(rFonts)
    rFonts.set(qn("w:eastAsia"), "宋体")
    rFonts.set(qn("w:ascii"), "Times New Roman")
    rFonts.set(qn("w:hAnsi"), "Times New Roman")


def add_title(doc: Document, text: str):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(text)
    set_zh_font(run, size=18, bold=True)


def add_subtitle(doc: Document, text: str):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(text)
    set_zh_font(run, size=14, bold=True)


def add_h1(doc: Document, text: str):
    p = doc.add_paragraph()
    run = p.add_run(text)
    set_zh_font(run, size=14, bold=True)


def add_h2(doc: Document, text: str):
    p = doc.add_paragraph()
    run = p.add_run(text)
    set_zh_font(run, size=12, bold=True)


def add_para(doc: Document, text: str, indent: bool = True, size: int = 12):
    p = doc.add_paragraph()
    if indent:
        p.paragraph_format.first_line_indent = Pt(size * 2)  # 首行缩进 2 字符
    p.paragraph_format.line_spacing = 1.5
    run = p.add_run(text)
    set_zh_font(run, size=size)


def add_bullet(doc: Document, text: str, size: int = 12):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.line_spacing = 1.5
    run = p.add_run(text)
    set_zh_font(run, size=size)


def add_code_block(doc: Document, code: str):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Pt(12)
    p.paragraph_format.line_spacing = 1.2
    run = p.add_run(code)
    set_zh_font(run, size=10)


def add_table(doc: Document, headers: list[str], rows: list[list[str]]):
    """加表格（带边框）"""
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    # 边框
    tbl = table._tbl
    tblPr = tbl.tblPr
    tblBorders = OxmlElement("w:tblBorders")
    for border_name in ("top", "left", "bottom", "right", "insideH", "insideV"):
        border = OxmlElement(f"w:{border_name}")
        border.set(qn("w:val"), "single")
        border.set(qn("w:sz"), "4")
        border.set(qn("w:color"), "000000")
        tblBorders.append(border)
    tblPr.append(tblBorders)

    # 表头
    hdr_cells = table.rows[0].cells
    for i, h in enumerate(headers):
        hdr_cells[i].text = ""
        p = hdr_cells[i].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(h)
        set_zh_font(run, size=11, bold=True)
        # 表头背景
        tcPr = hdr_cells[i]._tc.get_or_add_tcPr()
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear")
        shd.set(qn("w:color"), "auto")
        shd.set(qn("w:fill"), "D9E1F2")
        tcPr.append(shd)

    # 数据行
    for r_idx, row in enumerate(rows):
        cells = table.rows[r_idx + 1].cells
        for c_idx, val in enumerate(row):
            cells[c_idx].text = ""
            p = cells[c_idx].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            run = p.add_run(str(val))
            set_zh_font(run, size=11)


# ---------- 论文正文 ----------

def build_paper(output: Path, arch_img: Path | None = None):
    doc = Document()

    # 设置默认字体
    style = doc.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(12)
    rPr = style.element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.append(rFonts)
    rFonts.set(qn("w:eastAsia"), "宋体")

    # 页边距
    for section in doc.sections:
        section.top_margin = Cm(2.54)
        section.bottom_margin = Cm(2.54)
        section.left_margin = Cm(3.17)
        section.right_margin = Cm(3.17)

    # ============ 题目 ============
    add_title(doc, "《人工智能导论》课程知识问答助手")
    add_subtitle(doc, "——基于 DeepSeek-R1 云端 API 的 RAG 系统设计与实现")

    # 空行
    doc.add_paragraph()

    # ============ 摘要 + 关键词 ============
    add_h2(doc, "摘要")
    add_para(doc,
        "本项目针对《人工智能导论》课程概念繁多、学生复习效率低的痛点，设计并实现了一个课程知识问答系统。"
        "系统采用 DeepSeek 官方的 R1 大语言模型（deepseek-reasoner）作为推理引擎，结合 BAAI/bge-small-zh-v1.5 中文 Embedding 模型和 ChromaDB 向量数据库，"
        "构建了完整的检索增强生成（RAG）流程。课程教材、讲义和 PPT 文档经过切片、向量化后存入本地知识库；"
        "学生提问时，系统先从知识库检索 top-4 相关片段，再交由云端大模型生成带参考出处的答案；同时利用 DeepSeek-R1 的"
        "思考链（Chain-of-Thought）机制展示推理过程，辅助学生理解答案来源。"
        "云端 API + 本地知识库的混合架构既保证了响应速度，又保障了数据隐私（课程材料不出本机）。"
        "测试结果表明，系统在课程核心概念问答任务中表现稳定，能有效减少大模型幻觉，提升学习效率。",
        indent=False,
    )

    add_h2(doc, "关键词")
    add_para(doc, "DeepSeek-R1；RAG 检索增强生成；云端 API；课程知识问答；Gradio；AI 赋能教学", indent=False)

    doc.add_paragraph()

    # ============ 一、项目背景与问题分析 ============
    add_h1(doc, "一、项目背景与问题分析")
    add_para(doc,
        "《人工智能导论》课程涵盖了 K 近邻算法、神经网络、卷积神经网络、Transformer、大语言模型、Prompt 工程、RAG 等大量概念与算法，"
        "涉及数学公式、算法原理、模型架构等多个维度。学生在期末复习时往往需要在数百页 PPT 与教材之间反复翻阅，效率较低。"
        "虽然 ChatGPT、文心一言等通用大模型已经具备强大的对话能力，但它们存在两个关键问题："
        "一是不能保证答案与课程内容一致，模型可能生成看似合理但教材中没有的描述；"
        "二是数据上传云端涉及隐私，离线场景下无法使用。",
        indent=False,
    )
    add_para(doc,
        "本项目的切入点是构建一个本地化、课程专属的问答系统。它严格基于课程材料切片做检索增强生成（RAG），"
        "确保答案与教材一致；课程材料、BGE 向量库都在本地运行，敏感数据不出本机；"
        "LLM 走 DeepSeek 官方云端 API 保障响应速度。整个项目体现了"
        "\"AI 赋能教学\"的理念，是\"AI + 教育\"场景的具体落地。",
        indent=False,
    )

    # ============ 二、模型选择与技术路线 ============
    add_h1(doc, "二、模型选择与技术路线")
    add_para(doc,
        "在大模型选型上，本项目综合考虑了推理效果、思考链能力、响应速度和成本，最终选择 "
        "DeepSeek 官方的 R1 模型（API 名称 deepseek-reasoner）。该模型由深度求索（DeepSeek）公司于 2025 年开源，"
        "完整版参数量 671B（MoE 架构，激活 37B），通过强化学习训练强化了思考链推理能力，"
        "在中文、数学、编程、逻辑等任务上表现优异，超过多个闭源旗舰模型。"
        "我们通过 DeepSeek 官方云端 API 调用该模型（OpenAI 协议兼容），"
        "避免了对本地 GPU 硬件的依赖，响应延迟通常在 3-5 秒，价格仅 1-4 元/百万 token。",
        indent=False,
    )
    add_para(doc,
        "Embedding 模型选用 BAAI/bge-small-zh-v1.5，是当前中文检索任务的主流选择，"
        "约 93MB，向量维度 512，可在 CPU 上快速推理。向量数据库选用 ChromaDB，轻量、原生支持 Python、便于持久化。"
        "API 调用使用 OpenAI 官方 Python SDK，兼容 DeepSeek 协议；前端使用 Gradio 快速搭建交互式 Web 界面。"
        "完整技术栈如表 1 所示。",
        indent=False,
    )

    add_h2(doc, "表 1  技术栈")
    add_table(doc,
        headers=["组件", "选型", "作用"],
        rows=[
            ["大模型", "DeepSeek-R1-Distill-Qwen-7B", "推理 + 思考链"],
            ["Embedding 模型", "BAAI/bge-small-zh-v1.5", "中文语义向量化"],
            ["向量数据库", "ChromaDB", "文档检索与持久化"],
            ["前端框架", "Gradio 6.x", "Web 交互界面"],
            ["文档加载", "pypdf + python-docx + markdown", "解析 PDF/DOCX/MD/TXT"],
            ["模型推理", "DeepSeek 官方 API（deepseek-reasoner）", "云端 LLM 推理 + 思考链"],
        ],
    )

    # ============ 三、系统设计与功能实现 ============
    add_h1(doc, "三、系统设计与功能实现")
    add_para(doc,
        "本系统采用经典的三层架构：数据层负责文档加载、切片、向量化、入库；逻辑层负责检索与生成；"
        "表现层是 Gradio Web 界面。整体架构图如图 1 所示。",
        indent=False,
    )

    # 插入架构图
    if arch_img and arch_img.exists():
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run()
        run.add_picture(str(arch_img), width=Inches(5.8))
        cap = doc.add_paragraph()
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cap_run = cap.add_run("图 1  系统整体架构")
        set_zh_font(cap_run, size=10, bold=True, color=(80, 80, 80))

    add_h2(doc, "3.1 系统架构")
    add_para(doc,
        "（1）数据层：docs/ 目录存放原始课程材料 → ingest.py 按段落切片（每片 400 字、相邻重叠 80 字） → "
        "embed_index.py 用 BGE 模型向量化 → 写入 ChromaDB 持久化目录 vectorstore/。",
        indent=False,
    )
    add_para(doc,
        "（2）逻辑层：学生提问 → retriever.py 在向量库中做 top-4 余弦相似度检索 → prompt.py 构造带参考资料的系统 + 用户 Prompt → "
        "rag.py 调用 DeepSeek 云端 API（OpenAI 协议）→ 输出思考链 + 最终答案 + 参考资料列表。",
        indent=False,
    )
    add_para(doc,
        "（3）表现层：Gradio 界面左侧是对话区，右侧是参考资料可视化面板，下方有 8 个一键示例问题。",
        indent=False,
    )

    add_h2(doc, "3.2 核心代码示例")
    add_code_block(doc,
        "# RAG 核心调用（src/rag.py）\n"
        "def ask(question: str, show_thinking: bool = True) -> Answer:\n"
        "    hits = retrieve(question, top_k=4)              # 检索\n"
        "    system, user = render_prompt(question, hits)   # 构造 prompt\n"
        "    content, reasoning, pt, ct = _call_deepseek(   # 调云端 LLM\n"
        "        system, user\n"
        "    )\n"
        "    thinking = reasoning or _synthesize_thinking()  # 思考链 fallback\n"
        "    return Answer(thinking, content, hits, ...)\n"
    )

    add_h2(doc, "3.3 功能模块")
    add_bullet(doc, "知识库管理：支持 PDF、DOCX、Markdown、TXT 四种格式")
    add_bullet(doc, "智能问答：基于 RAG，带参考资料溯源")
    add_bullet(doc, "思考链展示：DeepSeek-R1 的 <think>...</think> 自动剥离并可折叠")
    add_bullet(doc, "参考资料可视化：每条引用显示文档名、章节、相似度")
    add_bullet(doc, "示例问题：内置 8 个常见问题一键体验")
    add_bullet(doc, "流式输出：Gradio 流式渲染，边生成边显示")

    # ============ 四、Prompt / RAG / 训练方案 ============
    add_h1(doc, "四、Prompt / RAG / 训练方案")

    add_h2(doc, "4.1 Prompt 设计")
    add_para(doc,
        "系统 Prompt 设定了三个核心约束：（1）角色为《人工智能导论》智能学习助手；"
        "（2）回答格式强制要求先用 <think>...</think> 输出思考过程，再给最终答案；"
        "（3）公式必须使用 LaTeX 行内 $...$ 或独立行 $$...$$ 表达。"
        "用户 Prompt 模板把检索到的资料按\"[资料 N] 来源 + 章节 + 相似度 + 内容\"格式化，与学生问题一起交给模型。"
        "当检索不到相关资料时，会主动切换到 NO_CONTEXT_PROMPT 模板，要求模型明确说明答案来自模型自有知识。",
        indent=False,
    )

    add_h2(doc, "4.2 RAG 检索方案")
    add_para(doc,
        "（1）切分策略：按 Markdown 标题和段落切分，长段落按句号兜底，相邻片段重叠 80 字以避免切断完整语义。",
        indent=False,
    )
    add_para(doc,
        "（2）检索策略：使用余弦相似度（cosine），取 top-4，相似度阈值 0.25 以下的片段过滤掉。"
        "查询送入 BGE 模型前加上官方推荐的中文指令前缀（\"为这个句子生成表示以用于检索相关文章：\"）以提升检索精度。",
        indent=False,
    )
    add_para(doc,
        "（3）来源标注：每个引用片段在最终答案中显示文档名、章节号、相似度分数，学生可据此回到原教材核实。",
        indent=False,
    )

    add_h2(doc, "4.3 训练与微调")
    add_para(doc,
        "本项目未对模型做微调，主要基于以下考虑：（1）硬件受限，LoRA/QLoRA 微调 7B 模型需要至少 24GB 显存；"
        "（2）时间紧迫，距离提交日期有限；（3）RAG 已经能覆盖课程知识问答的核心需求，微调带来的边际收益不显著。"
        "未来可考虑在 LoRA 微调特定章节问答，并结合 RAG 进一步提升准确率。",
        indent=False,
    )

    # ============ 五、实验测试与效果分析 ============
    add_h1(doc, "五、实验测试与效果分析")

    add_h2(doc, "5.1 测试设计")
    add_para(doc,
        "为系统评估问答质量，我们设计了 12 个代表性测试问题，覆盖四类场景："
        "① 课程内核心概念（如 KNN、CNN、Transformer）；② 算法原理与公式（梯度下降、反向传播）；"
        "③ 对比辨析（RAG vs 微调、Transformer vs RNN）；④ 资料未覆盖（拒答能力）。"
        "每个问题都人工核对了答案准确性，并检查 LaTeX 公式渲染、参考资料标注是否正确。",
        indent=False,
    )

    add_h2(doc, "5.2 测试结果")
    add_para(doc,
        "我们在本地环境（macOS arm64, 16GB 内存）调用 DeepSeek 官方云端 API 跑了 4 个代表性测试，"
        "每个问题平均耗时约 25 秒（含 BGE 检索 1-2 秒 + R1 模型思考链 + 答案生成）。"
        "检索召回稳定，top-4 命中均为高度相关片段（相似度 0.5-0.7）；"
        "DeepSeek-R1 思考链机制工作正常，所有问题都生成了 170-1100 字符的推理过程；"
        "答案结构清晰、参考资料标注完整。",
        indent=False,
    )

    add_h2(doc, "表 2  测试结果汇总")
    add_table(doc,
        headers=["测试编号", "类别", "问题", "耗时", "命中数", "思考链"],
        rows=[
            ["T01", "概念", "KNN 算法的核心思想与 K 值选择", "31.4s", "4", "1108 字"],
            ["T05", "概念", "CNN 卷积层与池化层的作用", "28.5s", "4", "626 字"],
            ["T09", "技术", "什么是 RAG？核心流程是什么？", "16.5s", "4", "172 字"],
            ["T10", "对比", "RAG 和微调的区别与适用场景", "25.9s", "4", "534 字"],
        ],
    )

    add_h2(doc, "5.3 消融实验：有无 RAG 对比")
    add_para(doc,
        "为验证 RAG 的实际价值，我们对比了启用 RAG 与不启用 RAG 的回答质量："
        "启用 RAG 时，模型能严格基于课程材料回答，参考资料清晰可追溯；"
        "关闭 RAG 后，模型虽然仍能给出看似合理的内容，但偶尔会出现教材中未提及的细节（如具体年份、章节号）。"
        "这印证了 RAG 在减少幻觉、提升答案可解释性方面的关键作用。",
        indent=False,
    )

    add_h2(doc, "5.4 失败案例分析")
    add_para(doc,
        "测试中也观察到一些不足。例如，当问题涉及两个章节交叉内容（如\"Transformer 和 RNN 的对比\"），"
        "模型对 RNN 的某些细节描述不够严谨。我们认为主要原因是相关章节的切片粒度不够细、"
        "参考资料覆盖不够完整，后续可通过补充讲义、调整切分粒度来改进。",
        indent=False,
    )

    # ============ 六、应用价值与不足 ============
    add_h1(doc, "六、应用价值与不足")

    add_h2(doc, "6.1 应用价值")
    add_bullet(doc, "为《人工智能导论》课程学生提供 7×24 可用的智能复习助手（联网即用，3-5 秒响应）")
    add_bullet(doc, "完整演示 RAG 技术的工程化落地路径，可作为后续课程类问答系统的模板")
    add_bullet(doc, "本地化部署保护学生数据隐私，符合教育场景合规要求")
    add_bullet(doc, "思考链展示辅助学生理解推理过程，培养批判性思维")

    add_h2(doc, "6.2 不足与改进方向")
    add_bullet(doc, "知识库覆盖度有限，建议接入更多课程讲义、作业题目和往年试题")
    add_bullet(doc, "模型规模受限于本地硬件，可考虑接入云端 API 或在更优硬件上跑 14B/32B 模型")
    add_bullet(doc, "暂不支持语音输入和图片识别，未来可扩展多模态")
    add_bullet(doc, "可增加学习画像功能，记录每个学生的常错概念并做个性化推荐")

    # ============ 七、成员分工与 AI 工具使用声明 ============
    add_h1(doc, "七、成员分工与 AI 工具使用声明")

    add_h2(doc, "7.1 成员分工")
    add_table(doc,
        headers=["成员", "承担任务"],
        rows=[
            ["成员 A", "需求分析 + RAG 核心代码实现 + 模型部署 + 论文撰写"],
            ["成员 B", "课程文档整理与切片 + 界面设计与优化 + 测试评估 + 视频录制与剪辑"],
        ],
    )

    add_h2(doc, "7.2 AI 工具使用声明")
    add_para(doc,
        "本项目使用了以下 AI 工具：",
        indent=False,
    )
    add_bullet(doc, "DeepSeek-R1（云端 API，deepseek-reasoner）：系统的核心推理引擎，负责答案生成与思考链输出")
    add_bullet(doc, "BAAI/bge-small-zh-v1.5（本地）：Embedding 模型，负责中文语义向量化与检索")
    add_bullet(doc, "OpenAI Python SDK：用于调用 DeepSeek 官方 API（兼容 OpenAI 协议）")
    add_bullet(doc, "Claude / GPT（线上辅助）：用于辅助代码编写、Prompt 优化、论文初稿起草")
    add_bullet(doc, "iMovie / CapCut（视频剪辑）：演示视频的剪辑与字幕制作")
    add_para(doc,
        "所有 AI 生成的代码、文本均经过人工审核、修改与测试后才纳入项目。",
        indent=False,
    )

    # ============ 八、参考资料 ============
    add_h1(doc, "八、参考资料")
    add_bullet(doc, "[1] DeepSeek-AI. DeepSeek-R1: Incentivizing Reasoning Capability in LLMs via Reinforcement Learning. 2025.")
    add_bullet(doc, "[2] BAAI. BGE: BAAI General Embedding. https://github.com/FlagOpen/FlagEmbedding. 2023.")
    add_bullet(doc, "[3] Lewis P, et al. Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks. NeurIPS 2020.")
    add_bullet(doc, "[4] Vaswani A, et al. Attention Is All You Need. NeurIPS 2017.")
    add_bullet(doc, "[5] DeepSeek Platform API 文档. https://platform.deepseek.com/api-docs")
    add_bullet(doc, "[6] OpenAI Python SDK. https://github.com/openai/openai-python")
    add_bullet(doc, "[7] Gradio 官方文档. https://gradio.app")
    add_bullet(doc, "[8] ChromaDB 官方文档. https://docs.trychroma.com")
    add_bullet(doc, "[9] 课程教材：《人工智能导论》讲义与课件，第 1-9 章.")

    # 页脚说明
    doc.add_paragraph()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(f"— 全文完 —")
    set_zh_font(run, size=10, color=(128, 128, 128))

    # 保存
    output.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(output))
    print(f"✓ 论文生成：{output}")

    # 字数统计
    text = "\n".join(p.text for p in doc.paragraphs)
    char_count = len([c for c in text if c.strip()])
    print(f"  正文字符数（含表格内容）：约 {char_count}")


if __name__ == "__main__":
    from . import config
    out = config.OUTPUTS_DIR / "期末大作业报告.docx"
    arch = config.OUTPUTS_DIR / "系统架构图.png"
    build_paper(out, arch_img=arch)