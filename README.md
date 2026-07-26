# AI 导论期末大作业 RAG — 项目说明

## 项目名称

**《人工智能导论》课程知识问答助手 —— 基于 DeepSeek 官方 API 的 RAG 系统**

## 项目目标

为《人工智能导论》课程的学生提供一个可解释的智能问答系统：
- 围绕课程核心概念（KNN、神经网络、CNN、大模型、Prompt 工程等）做精准答疑
- 答案基于课程教材/讲义/PPT 切片，减少大模型幻觉
- 展示 DeepSeek-R1 的思考链（reasoning_content）推理过程，方便学生理解答案来源
- 知识库本地化（课程材料不出本机），LLM 走 DeepSeek 官方云端 API

## 技术栈

| 组件 | 选型 | 作用 |
|---|---|---|
| 大模型 | DeepSeek-Reasoner（云端 API，国产） | 推理 + 思考链 |
| Embedding | BAAI/bge-small-zh-v1.5（本地 sentence-transformers） | 中文语义向量化 |
| 向量库 | ChromaDB（本地） | 文档检索 |
| 前端 | Gradio 6.x | Web 交互界面 |
| 文档加载 | pypdf + python-docx + markdown | 解析课程材料 |

## 目录结构

```
AI导论期末大作业_RAG/
├── README.md                  # 本文件
├── requirements.txt           # Python 依赖
├── .env.example               # 环境变量模板
├── .gitignore
├── 演示视频脚本.md            # 视频录制脚本
├── 论文大纲.md                # 论文骨架
├── docs/                      # 原始课程材料（PDF/PPT/MD）
├── corpus/                    # 处理后的知识库切片（JSON）
├── vectorstore/               # ChromaDB 持久化目录
├── outputs/                   # 测试结果、截图
├── src/
│   ├── config.py              # 配置加载
│   ├── ingest.py              # 文档加载 + 切分
│   ├── embed_index.py         # 向量化 + 入库
│   ├── retriever.py           # 检索
│   ├── rag.py                 # RAG 主流程
│   ├── prompt.py              # Prompt 模板
│   └── app.py                 # Gradio 界面
└── tests/
    └── test_questions.json    # 测试用例
```

## 快速开始

### 前置条件
- **Python 3.10+**（推荐 3.11）
- **DeepSeek API Key**：到 https://platform.deepseek.com/api_keys 申请（注册送几块钱免费额度）

### 第一步：申请并配置 API Key

```bash
# 1. 复制环境变量模板
cp .env.example .env

# 2. 编辑 .env，把 DEEPSEEK_API_KEY 改成你申请到的 key
# 推荐用 vim / nano / VSCode，别用 echo 防止 shell history 留底
# DeepSeek 的 key 格式是 sk-xxx

# 3. 设置文件权限（关键！防止 key 泄露）
chmod 600 .env
```

> ⚠️ **绝对不要把 key 贴到微信/QQ/聊天里**，被刷额度很快。`.env` 加了 `chmod 600` 之后只有你自己能读。

### macOS / Linux

```bash
# 1. 安装依赖
python3.11 -m venv .venv
source .venv/bin/activate       # bash / zsh
pip install -r requirements.txt

# 2. 准备知识库（把课程材料放进 docs/ 后）
python -m src.ingest           # 文档切片 → corpus/
python -m src.embed_index      # 向量化 → vectorstore/

# 3. 启动问答界面
python -m src.app
# 浏览器打开 http://localhost:7860
```

### Windows（PowerShell）

```powershell
# 1. 安装依赖
python -m venv .venv
.\.venv\Scripts\Activate.ps1   # PowerShell
# 如果上面报"禁止运行脚本"，先执行：
# Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
pip install -r requirements.txt

# 2. 准备知识库
python -m src.ingest
python -m src.embed_index

# 3. 启动问答界面
python -m src.app
# 浏览器打开 http://localhost:7860
```

### Windows（CMD）

```cmd
python -m venv .venv
.venv\Scripts\activate.bat
pip install -r requirements.txt
python -m src.ingest
python -m src.embed_index
python -m src.app
```

### ⚠️ 故障排查

| 报错 | 原因 | 解决 |
|---|---|---|
| `Authentication FAILED` / `401` | API key 错或没填 | 检查 `.env` 里 `DEEPSEEK_API_KEY` 是否正确，注意没多余空格 |
| `未配置 DEEPSEEK_API_KEY` | 启动时检查到 key 为空 | 编辑 `.env` 填好 key；用 `python -m src.config` 看 `API_KEY set = True` |
| `source : 无法将"source"项识别为 cmdlet` | 在 PowerShell 里用了 bash 语法 | PowerShell 用 `.\.venv\Scripts\Activate.ps1`；cmd 用 `.venv\Scripts\activate.bat` |
| `无法加载文件…因为在此系统上禁止运行脚本` | PowerShell 默认禁止运行 .ps1 | 先执行 `Set-ExecutionPolicy RemoteSigned -Scope CurrentUser` |
| `Could not open requirements file` | 当前目录不对，或 venv 没激活 | `cd` 到项目根目录（含 `requirements.txt` 的目录）后重新激活 venv |
| `ModuleNotFoundError: No module named 'openai'` | 没装 openai SDK | `pip install -r requirements.txt` |
| API 调得很慢（30s+） | 网络问题 / DeepSeek 排队 | 检查网络，DeepSeek 偶尔高峰会慢 |

## 演示要点

详见 `演示视频脚本.md`（5-10 分钟逐段讲解稿）。

## 论文骨架

详见 `论文大纲.md`（按"国际校区非计算机·2 人·1250 字"组织）。

## 成员分工（示例）

- 成员 A：需求分析 + RAG 核心代码 + 模型部署
- 成员 B：界面设计 + 文档整理 + 测试评估 + 视频录制

## AI 工具使用声明

- 代码编写：Claude / GPT 辅助
- 报告撰写：Claude / GPT 辅助起草
- 模型：DeepSeek-R1（本地）
- 视频剪辑：iMovie / CapCut