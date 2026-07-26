# 大语言模型（LLM）

## 什么是 LLM
大语言模型（Large Language Model, LLM）是在海量文本数据上预训练的深度学习模型，参数量通常从数十亿到数千亿不等，具备强大的自然语言理解和生成能力。代表性模型包括 GPT、Claude、Llama、Qwen、DeepSeek 等。

## 预训练
预训练（Pretraining）指在大规模无标注文本上通过自监督学习训练模型。常见任务：
- 因果语言建模（Causal LM）：预测下一个 token，GPT 系列采用
- 掩码语言建模（Masked LM）：预测被遮盖的 token，BERT 采用

## 微调
微调（Fine-tuning）是在预训练模型基础上用特定任务的小规模数据继续训练，使模型适配下游任务。常见方法：
- 全参数微调：更新所有参数，效果好但成本高
- LoRA：低秩适配，只训练少量参数
- QLoRA：4-bit 量化 + LoRA，进一步降低成本

## 涌现能力
当模型规模超过某个阈值后，会"涌现"出小模型没有的能力，如：
- 上下文学习（In-context Learning）
- 思维链推理（Chain-of-Thought）
- 指令遵循（Instruction Following）

## 主流 LLM 简介
- GPT-4（OpenAI）：闭源、能力强
- Claude（Anthropic）：长文本处理优秀
- Llama（Meta）：开源代表
- Qwen（阿里）：中文支持好
- DeepSeek（深度求索）：推理能力强，开源
- 文心一言（百度）：中文场景

## 局限性
- 幻觉（Hallucination）：可能生成看似合理但错误的内容
- 知识截止：训练数据有截止日期，不知道之后的事
- 上下文长度限制：无法处理超长文本
- 推理能力有限：复杂数学/逻辑仍可能出错