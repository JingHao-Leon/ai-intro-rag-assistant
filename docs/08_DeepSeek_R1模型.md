# DeepSeek-R1 模型介绍

## 模型背景
DeepSeek-R1 是深度求索（DeepSeek）公司于 2025 年 1 月发布的大语言模型，专门针对推理任务进行了强化学习（RL）训练。模型完全开源，包括技术报告、模型权重和训练数据。

## 模型特点
DeepSeek-R1 的最大特色是"思考链"（Chain-of-Thought, CoT）推理能力。模型在生成最终答案前，会先在 `<think>...</think>` 标签内写出一段完整的推理过程，包括：
- 问题分析
- 思路拆解
- 多角度验证
- 自我纠错

这种"先想后答"的模式让模型在数学、编程、逻辑等任务上表现优异。

## 模型规格
DeepSeek-R1 提供多种规模：
- **DeepSeek-R1**：完整版本，671B 参数（MoE 架构，激活 37B），需要大量 GPU
- **DeepSeek-R1-Distill-Qwen-1.5B**：蒸馏自完整版，基于 Qwen-2.5-1.5B
- **DeepSeek-R1-Distill-Qwen-7B**：基于 Qwen-2.5-7B（推荐，本项目采用）
- **DeepSeek-R1-Distill-Llama-8B**：基于 Llama-3.1-8B
- **DeepSeek-R1-Distill-Qwen-14B / 32B / Llama-70B**：更大规模

## 蒸馏（Distillation）原理
蒸馏是用大模型（教师）的输出来训练小模型（学生），让学生模型学习教师的推理模式。DeepSeek-R1 的蒸馏版本虽然参数小，但继承了思考链能力，在多个基准测试上接近甚至超过 GPT-4o 等闭源模型。

## 本地部署
通过 Ollama 一键运行：
```bash
ollama pull deepseek-r1:7b
ollama run deepseek-r1:7b
```

硬件需求（M 系列 Mac）：
- 1.5B：8GB 内存即可
- 7B：16GB 内存（约 5GB 显存）
- 14B：32GB 内存
- 32B：64GB 内存

## 应用场景
- 数学推理、代码生成
- 复杂问题分析
- 多步推理任务
- 教学场景（展示思考过程）

## 思考链输出示例
```
用户：9.11 和 9.9 哪个大？
<think>
让我比较 9.11 和 9.9。
9.11 = 9 + 0.11
9.9 = 9 + 0.9
0.11 < 0.9
所以 9.11 < 9.9
</think>
9.11 < 9.9。
```