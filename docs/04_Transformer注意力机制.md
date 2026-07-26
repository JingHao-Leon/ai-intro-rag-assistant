# Transformer 与注意力机制

## 注意力机制
注意力机制（Attention Mechanism）模仿人类视觉的注意力分配，让模型在处理序列时聚焦于最相关的部分。其核心公式为：
$$\text{Attention}(Q, K, V) = \text{softmax}\left(\frac{QK^T}{\sqrt{d_k}}\right)V$$

其中 Q、K、V 分别表示 Query、Key、Value 向量，$d_k$ 是 Key 的维度，用于缩放防止点积过大。

## 自注意力
自注意力（Self-Attention）是注意力机制的特例，Q、K、V 来自同一个序列，让序列内部的不同位置互相"看到"对方，捕获长距离依赖关系。

## Transformer 架构
Transformer 由 Google 在 2017 年的论文《Attention Is All You Need》中提出，完全基于注意力机制，抛弃了 RNN 的循环结构。其核心组件包括：
- 多头注意力（Multi-Head Attention）：并行多个注意力头，捕获不同子空间的特征
- 前馈神经网络（FFN）：对每个位置做非线性变换
- 残差连接 + Layer Normalization：稳定训练
- 位置编码（Positional Encoding）：注入位置信息

## 编码器-解码器
Transformer 由编码器和解码器组成：
- 编码器：处理输入序列
- 解码器：生成输出序列，每个位置只能看到之前的位置（Masked Attention）

## 大模型时代
Transformer 是现代大语言模型（GPT、BERT、Llama、DeepSeek、Qwen）的核心架构。GPT 系列只使用解码器，BERT 只使用编码器，T5 同时使用两者。

## 与 RNN 对比
- Transformer 可以并行训练，RNN 必须串行
- Transformer 长距离依赖能力强（任意位置直接相连），RNN 容易遗忘远距离信息
- Transformer 计算复杂度是 $O(n^2)$，RNN 是 $O(n)$