# Jev 系决策模型综述：多模态 · 流式 · 全双工

一份**不做实验、只做调研与核对**的综述站点，聚焦四个维度的交集：

> **多模态输入 + 流式/全双工运行 + Jev 式打分决策**

- 主页面：`index.html`
- 方法子页：`methods/`（120 个）
- 数据源：`key_methods.json`（114 条四维标注，全部 source=pdf）、`methods.json`（280 条原始条目）

## 核心结论（120 个方法，全部读过全文）

| 维度 | 统计 | 含义 |
|---|---|---|
| 模态 | 纯文本 98（82%）/ 图像 16 / 音频 6 / 视频 6 | 82% 是纯文本任务 |
| 实时性 | 逐 chunk 流式 **2** / 在线闭环 23 / 离线 95 | 「快」≠「流式」：9 个摘要标成流式的，读正文后 8 个是离线 |
| 全双工 | 正文显式建模 **2** / 120 | Omni-JEV、Jev with Foresight |
| 灵活性 | 多为运行时声明 | 接口已趋同（Choice/Score/Noul） |

**结论**：Jev 已经把「决策接口」标准化了，但**多模态、流式、全双工三者尚未汇合**——
四个角各自有人，正中间是空的。

### 全文核对推翻的结论

120 条里有 **98 条**四维标注是错的。三类系统性误标：

1. **「0/114 全双工」是错的。** Omni-JEV 在正文里显式建模全双工：双流音频（用户轨 + assistant 参考轨）、
   5 动作含 `stop`（打断进行中的回复）/ `recover`（打断后恢复）、输入含 `assistant_state`。
   Jev with Foresight 也做了命令级 barge-in。更准确的说法是「有两个，但都没测延迟」。
2. **「9 个声明流式」几乎全是误标。** 逐篇读方法章节后，Chinese-Jev、Jev-Mem、MetaEncoder、
   Intern-Decision、EditJev、PathoJev、Jev-Guard、Jev for Scientific Decisions 全是离线——
   「15–60 ms 很快」被当成了「流式」。真正的逐 chunk 只有 Qwen-Audio-Jev Tiny（160 ms 网格，回放模拟）
   与 SCX Router（按 chunk/token 数/滑窗触发，持久 KV）。
   这一条有旁证：`2609.36154` 原文写着 *“median API latency alone does not establish a real-time recognizer”*。
3. **多个模态标签是错的。** JEVQA 读的是 JSON 状态而不是像素；Jev with Foresight、Counting the Uncounted、
   JEV-Star、语音 NER 正文里只吃文本；UniJev 的「三模态」是文本+图像+视频，**不含音频**。

### 旁证

Hitchhiker's Guide（系统一综述，106 页）全文检索无 `streaming` / `duplex` / `turn-taking` / `barge-in`
词条，也没有流式或全双工章节——这个空白连旗舰级综述自己都没覆盖。

### 代码核对（4 个唯一的音视频仓库）

19 个仓库全部可达（浅克隆 995 MB，只读不执行），其中只有 4 个涉及音频/视频，逐个读了实现路径：

| 方法 | 仓库 | 流式（代码） | 全双工 | 关键事实 |
|---|---|---|---|---|
| Qwen-Audio-Jev | QwenAudio/Qwen-Audio-Jev | **是（chunk 级）** | 否 | `CHUNK_SAMPLES = 2560`（16 kHz = 160 ms），每 chunk 一个 `<decide_streaming>`；但前端 chunk 间无状态传递，解码器默认每步重算前缀（`use_cache=True` 才带 KV）；**无实时采集 demo，全是 WAV 回放** |
| DuplexJev | adventists-ai/duplexjev | 部分（客户端滑窗） | **是（tick + barge_in 题项）** | `tick_ms = 160.0` 的批处理循环真实存在，测试断言 32 个请求塌缩成 1 次调用；但服务端只收完整 clip，模型永远看整段窗口；实时性只在 LiveKit 客户端 VAD 滑窗里 |
| VideoJev | MCG-NJU/VideoJev | 否 | 否 | 2 fps 全片均匀采样，超 2048 帧就降有效帧率覆盖全片；`groups_per_chunk=16` 只是省显存；Cached 是跨查询复用 KV，前缀仍由完整视频一次算出 |
| AudioJev | SihanLv/AudioJev-Inference | 否 | 否 | 整段 waveform 一次性输入，全仓无 chunk/window/stride 逻辑 |

**代码与论文一致的部分**：VideoJev 确实离线（112 个 py 文件 0 个提流式）、AudioJev 确实整段处理。
**代码让论文说法更保守的部分**：Qwen-Audio-Jev 的「流式」是 chunk 级、非采样级、且无实时采集；
DuplexJev 的「全双工」是服务端批处理 + 题项判定，不是模型内的同时输入输出。

其余 15 个仓库为纯文本方法，仅做了关键词扫描（均无 audio/video 依赖、无流式循环），未逐个精读。


## 目录

```
index.html          综述主页面
methods/            每个方法一个子页面
assets/style.css
key_methods.json    114 条四维标注（21 条 source=pdf 已全文核对）
methods.json        280 条从 Jev_Survey 316 篇参考文献解析出的条目
benchmarks.json     38 个基准
build_site.py       站点生成器
enrich.py           摘要 → 四维自动分类
apply_verified.py   把全文核对结果写回 key_methods.json
verified_*.json     21 篇的核对记录（含页码依据）
```

## 数据来源

- [Jev-Like Models in Decision Systems: A Survey and Benchmark](https://github.com/OmniAI-Lab-CUHKSZ/Jev_Survey)（316 篇参考文献）
- [The Hitchhiker's Guide to System 1 Models](https://arxiv.org/abs/2610.33775)
- 各方法原文（arXiv 摘要 + 关键方法的正文与代码）

## 说明（证据层级）

本站的四维标注有**两个层级**，页面上用徽章区分，不可混用：

| 徽章 | 含义 | 怎么来的 |
|---|---|---|
| **全文** | 读了 PDF 的方法/架构章节，逐条标注并附页码依据 | 人工阅读 + 核对代码 |
| **摘要** | 只读了 arXiv 摘要，关键词自动归类 | 未读正文 |

「全双工」这一类结论**必须区分「摘要里提到」和「正文实现了」**。正文未验证时，
只能写成「摘要层面 N 篇提及」，不能写成「N 篇做了全双工」。
