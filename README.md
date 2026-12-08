# Jev 系决策模型综述：多模态 · 流式 · 全双工

一份**不做实验、只做调研与核对**的综述站点，聚焦四个维度的交集：

> **多模态输入 + 流式/全双工运行 + Jev 式打分决策**

- 主页面：`index.html`
- 方法子页：`methods/`（122 个）
- 数据源：`key_methods.json`（114 条四维标注）、`methods.json`（280 条原始条目）

## 核心结论

| 维度 | 统计 | 含义 |
|---|---|---|
| 模态 | 纯文本 99 / 图像 10 / 视频 4 / 音频 1 | 87% 是纯文本任务 |
| 实时性 | 离线 103 / 声明流式 9 | 真流式只有 Qwen-Audio-Jev Tiny |
| 全双工 | **0 / 114** | 没有方法在论文层面声称处理全双工 |
| 灵活性 | 多为运行时声明 | 接口已趋同（Choice/Score/Noul） |

**结论**：Jev 已经把「决策接口」标准化了，但**多模态、流式、全双工三者尚未汇合**。

## 目录

```
index.html          综述主页面
methods/            每个方法一个子页面
assets/style.css
key_methods.json    114 条四维标注（人工校正过）
methods.json        280 条从 Jev_Survey 316 篇参考文献解析出的条目
benchmarks.json     38 个基准
build_site.py       站点生成器
enrich.py           摘要 → 四维自动分类
```

## 数据来源

- [Jev-Like Models in Decision Systems: A Survey and Benchmark](https://github.com/OmniAI-Lab-CUHKSZ/Jev_Survey)（316 篇参考文献）
- [The Hitchhiker's Guide to System 1 Models](https://arxiv.org/abs/2610.33775)
- 各方法原文（arXiv 摘要 + 关键方法的正文与代码）

## 说明

四维标注由摘要自动抽取后人工校正，**未逐条通读全文**。用于正式引用前建议抽查。
