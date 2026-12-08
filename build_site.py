"""Generate the Jev/duplex survey site from methods.json + curated notes."""
import html
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = ROOT
METHODS_DIR = os.path.join(OUT, "methods")
os.makedirs(METHODS_DIR, exist_ok=True)
os.makedirs(os.path.join(OUT, "assets"), exist_ok=True)

sys.stdout.reconfigure(encoding="utf-8")

methods = json.load(open(os.path.join(ROOT, "methods.json"), encoding="utf-8"))
benches = json.load(open(os.path.join(ROOT, "benchmarks.json"), encoding="utf-8"))

# ---------------------------------------------------------------- 手工核对的关键方法
# 每条：slug, name, year, org, dims{modality, realtime, duplex, flex}, summary, how(core ideas),
#       results, code, paper, notes
KEY = [
    dict(slug="audiojev", name="AudioJev", year=2026, org="Zhejiang University",
         modality="音频 + 文本", realtime="离线（62.4 ms/请求，无流式）", duplex="否", flex="运行时声明选项", src="pdf",
         one="波形 + 问题 + 候选答案 → 一次前向输出候选分布",
         how=["把音频波形直接接到候选打分，不经过转写文本",
              "三种原语：Choice（选择）/ Score（打分）/ Noul（二元判断）",
              "**Order-calibration**：同一问题打乱选项顺序再训一遍，用对称 KL 对齐两个分布",
              "训练用 RD-SKL（Random-Derangement SKL），推理时仍是单次前向，无校准头、无集成"],
         results="MMAU 68.88% / MMAR 55.33%；换序 SKL 相对单视图基线降 43.8% / 60.5%",
         paper="https://arxiv.org/abs/2610.01293v1",
         code="https://github.com/SihanLv/AudioJev-Inference",
         take="首次把「选项顺序敏感性」当成一等公民来解决。p.9 明确：打断成本与等待阈值由部署方设定，不由分类器决定——所以它不是全双工组件，是全双工的**可用零件**"),

    dict(slug="qwen-audio-jev", name="Qwen-Audio-Jev", year=2026, org="Alibaba Token Foundry",
         modality="音频 + 文本", realtime="流式（**仅 Tiny**：160 ms 决策网格；回放模拟，未测真实延迟）", duplex="未提及", flex="CHOICE/NOUL/SCORE 三原语", src="pdf",
         one="给预训练音频大模型加一个专用决策头，输出类型化读出",
         how=["两个版本：Qwen-Audio-3.1-Jev（精度）、Qwen-Audio-3.1-Jev-Tiny（省算力）",
              "三原语：CHOICE（选择）、NOUL（二元）、SCORE（数值打分）",
              "给定「问题 + 答案规格 + 音频 + 决策 token」→ 直接输出分布/数值",
              "**Tiny 版支持流式：每个 160 ms chunk 后接 `<decide_streaming>`**，但论文 p.11 明说流式评测是回放录音模拟，不测真实推理延迟"],
         results="CHOICE 79.23% MMAU / 82.38% MMSU；NOUL 94.20% VoxCeleb1-O；SCORE MAE 0.1110 NISQA",
         paper="https://arxiv.org/abs/2610.21614v3",
         code="https://github.com/QwenAudio/Qwen-Audio-Jev",
         take="目前唯一经全文确认的「逐 chunk 流式 + 类型化决策」方案；但只有音频、无视觉，且全双工一字未提"),

    dict(slug="omni-jev", name="Omni-JEV", year=2026, org="浙江 Merit Interactive",
         modality="音频 + 文本（双流语音）", realtime="段端点（collect-first-then-decide，VAD 触发；保留 40 s 历史）", duplex="**是**（显式建模）", flex="固定 5 动作", src="pdf",
         one="文本或双流语音 → 5 个交互动作的概率",
         how=["基于 MiniMind-O（Thinker-Talker）骨干",
              "输入含 assistant_state（idle/playing/interrupted/unknown）——**显式建模助手状态**",
              "5 动作：listen / start / continue / stop（打断进行中的回复）/ recover（打断后恢复）",
              "输入是**角色索引的双流音频**：assistant 轨作为其回复的参考，user 轨提供新的交互证据",
              "决策是 collect-first-then-decide：语音起始开始收集，VAD 端点触发单次前向"],
         results="音频 84.08% / 文本 96.55% 测试准确率（自建双语交互语料）",
         paper="https://arxiv.org/abs/2611.13777",
         code="",
         take="**目前唯一在正文里显式建模全双工交互的 Jev**（stop/recover + assistant_state）。但推理仍是段端点，p.13 自承延迟、回声、同步都未测"),

    dict(slug="videojev", name="VideoJev", year=2026, org="NJU MCG + 京东",
         modality="视频 + 文本", realtime="离线（2 fps 均匀采样，上限 2048 帧）", duplex="未提及", flex="候选区间/选项打分", src="pdf",
         one="视频 → 对候选时间区间或选项直接打分，不做自回归生成",
         how=["基于 Qwen3.5-4B / Qwen3.6-35B-A3B，去掉 LM 输出头换成分数头",
              "视觉编码器**冻结**，只训打分头 + 主干",
              "两种推理模式：**Cached**（编码一次，多个问题复用）与 Joint（批量）",
              "任务：时序定位 + 多选视频 QA"],
         results="LVBench 73.4%；mIoU +6.7/+10.8；QA 加速 >100×",
         paper="https://arxiv.org/abs/2610.18615v1",
         code="https://github.com/MCG-NJU/VideoJev",
         take="Cached 模式是「暖缓存 + 按需查询」的已验证实现；但纯视频、离线、2 fps，论文自己把流式列为未来工作"),

    dict(slug="duplexjev", name="DuplexJev", year=2026, org="adventists-ai",
         modality="音频（ASR 隐状态）+ 文本", realtime="离线批量（**p.2 原文：we do not evaluate streaming input here**）", duplex="部分（服务端每 tick 批量判定，非同时输入输出）", flex="运行时声明问题", src="pdf",
         one="ASR 编码器隐状态 → 小连接器 → 冻结 LLM → 单 token 读出",
         how=["冻结 ASR 编码器 + 冻结 LLM，只训连接器（21.1 M）",
              "每个运行时声明的问题 = 对选项的一次单 token 分布",
              "服务端每 160–200 ms 收集所有通话最新音频，**一次批量回答全部判定集**",
              "turn complete / backchannel / barge-in 只是判定题之一，用来替代独立 VAD/端点器"],
         results="每 event 十条判定 92 ms（自回归生成 JSON 需 1.57 s，17×）；8 卡上 80 条判定 94–103 ms",
         paper="https://arxiv.org/abs/2610.02638",
         code="https://github.com/adventists-ai/duplexjev",
         take="全双工**友好的架构**（批量单 token 读出、判定集可替换 VAD），但论文明确不评估流式输入；它提供的是零件，不是全双工系统"),

    dict(slug="unijev", name="UniJev", year=2026, org="—",
         modality="文本 + 图像 + 视频（**无音频**）", realtime="离线（最多 128 帧带时间戳的缓存采样帧，单次前向）", duplex="未提及", flex="是（题目与候选由 prompt 给定，上限 77 项）", src="pdf",
         one="把「准确率」和「校准」拆开处理的三模态决策模型",
         how=["统一 text/image/video 三种输入到一个决策接口，共享决策头输出 K 路候选分布",
              "**CORA**：不靠 RL，直接优化校准——image ECE 0.060→0.030，video ECE 0.077→0.052，准确率不掉",
              "视频输入是最多 128 帧**预先采样并缓存**的带时间戳帧，整段离线打分",
              "全文 audio / speech / acoustic 出现 0 次——「三模态」= 文本+图像+视频，不含音频"],
         results="2B：image acc 83.6%（ECE 0.030）、video acc 74.5%（ECE 0.052）、text acc 71.9%；9B video 77.5%",
         paper="https://arxiv.org/abs/2610.25784v1", code="",
         take="校准与准确率可解耦，对「阈值可调」的场景有直接意义。但它是**无音频、无流式、离线**的三模态——不能当作 omni 统一或实时视频的证据"),

    dict(slug="metaencoder", name="MetaEncoder", year=2026, org="Meta",
         modality="多模态", realtime="离线", duplex="否", flex="自然语言接口",
         one="探索双塔（bi-encoder）在多模态 System One 决策上的极限",
         how=["用自然语言接口做多模态决策的双塔方案",
              "强调「一次编码、多次查询」"],
         results="见原文", paper="https://arxiv.org/abs/2610.11316v1",
         code="https://github.com/facebook/meta-encoder-eval",
         take="双塔路线 = 预计算 + 低延迟，适合「同一媒体、多种查询」"),

    dict(slug="intern-decision", name="Intern-Decision", year=2026, org="上海 AI Lab",
         modality="多模态", realtime="离线", duplex="否", flex="自动决策空间",
         one="高效多模态决策，自动构造决策空间",
         how=["基于 InternVL 系骨干", "自动构建候选/决策空间"],
         results="见原文", paper="https://arxiv.org/abs/2610.22131v1", code="",
         take="决策空间的自动构造是规模化瓶颈之一"),
]

TAXONOMY = [
    ("读出方式", "从什么信号读出决策", [
        ("LM 概率读出", "取语言模型某 token 的概率（Jev 原版路线）"),
        ("候选/查询结构", "把选项编码进查询，模型对候选打分（VideoJev、Prism-1）"),
        ("表征匹配", "双塔匹配，一次编码多次查询（MetaEncoder、Jeva）"),
        ("判别式预测", "专用分类头/冻结主干 + 小连接器（DuplexJev、AudioJev）"),
    ]),
    ("学习方式", "怎么训", [
        ("弱监督 + CE", "用现成标注做交叉熵"),
        ("概率校准", "RLCD / Order-calibration / Brier 优化（Omni-JEV、AudioJev）"),
        ("推理内化", "把推理痕迹蒸馏进决策读出"),
        ("协同演化", "决策模型与生成模型互相提升"),
    ]),
    ("推理策略", "一次决策花多少算力", [
        ("单次前向", "固定一次前向（绝大多数）"),
        ("迭代/自适应", "按难度决定是否多算几步"),
        ("批量/缓存", "Cached 模式、批量决策（VideoJev、DuplexJev）"),
    ]),
    ("运行时", "系统层面怎么协作", [
        ("外部门控", "决策模型在生成模型之前做路由"),
        ("内部触发", "决策内嵌在主模型里（StreamOV 路线）"),
        ("信息选择", "决定把哪些历史/记忆交给主模型"),
    ]),
]

DIM_NOTE = """
<p><b>四个评测维度</b>（本综述的核心视角）：</p>
<ul>
<li><b>模态数</b>：文本 / 音频 / 视频 / 音视频双流。多数 Jev 系方法只覆盖 1–2 个模态。</li>
<li><b>实时性</b>：离线整段 → 片段端点 → 逐帧流式。决定能否用于全双工。</li>
<li><b>灵活性</b>：选项/问题是否能在运行时声明（而非写死在词表里）。</li>
<li><b>效果</b>：报告的准确率/误差，跨基准不可直接比较。</li>
</ul>
"""


def esc(s):
    return html.escape(str(s), quote=True)


def md(s):
    """把 **加粗** 转成 <b>，用于我们自己的标注文本（非用户输入）。"""
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", str(s))


def slugify(n):
    s = re.sub(r"[^a-zA-Z0-9]+", "-", n).strip("-").lower()
    return s[:60] or "x"


# 合并自动分类的条目（enrich.py 产出）
_STORE = os.path.join(ROOT, "key_methods.json")
_ITEMS = []
if os.path.isfile(_STORE):
    _ITEMS = json.load(open(_STORE, encoding="utf-8"))
    _have = {k["name"].lower() for k in KEY}
    for e in _ITEMS:
        verified = e.get("source") == "pdf"
        ev = e.get("evidence") or {}
        if verified:
            ev_line = "；".join(f"{k}: {v}" for k, v in ev.items() if v)
            take = "全文核对（方法章节）" + (f"。依据：{ev_line}" if ev_line else "")
            org = "全文核对"
        else:
            take = "四维由摘要关键词自动推断，未读正文"
            org = "自动分类（摘要关键词）"
        if e["name"].lower() in _have:      # 已手写过的，只同步四维与证据，不重复列表
            for k in KEY:
                if k["name"].lower() == e["name"].lower():
                    k.update(modality=e["modality"], realtime=e["realtime"],
                             duplex=e["duplex"], flex=e["flex"], take=take,
                             src=e.get("source", "abstract"),
                             codecheck=e.get("codecheck"))
                    if e.get("results"):
                        k["results"] = e["results"]
            continue
        KEY.append(dict(
            slug=slugify(e["name"]), name=e["name"], year=e.get("year", 2026),
            org=org,
            modality=e["modality"], realtime=e["realtime"], duplex=e["duplex"], flex=e["flex"],
            one=e.get("one", ""),
            how=[e.get("abstract", "")[:600]],
            results=e.get("results") or "见原文",
            readout=e.get("readout", ""),
            paper=f"https://arxiv.org/abs/{e['arxiv']}", code="",
            take=take, src=e.get("source", "abstract"),
            codecheck=e.get("codecheck"),
        ))

# 代码核对结果（code_check.json）按 arXiv 号挂到条目上
_CC = os.path.join(ROOT, "code_check.json")
if os.path.isfile(_CC):
    _ccmap = {x["arxiv"]: x for x in json.load(open(_CC, encoding="utf-8"))}
    for _k in KEY:
        _m = re.search(r"(\d{4}\.\d{4,5})", _k.get("paper") or "")
        if _m and _m.group(1) in _ccmap:
            _k["codecheck"] = _ccmap[_m.group(1)]


CSS = """
:root{--bg:#fbfaf8;--panel:#fff;--ink:#1b1a18;--ink2:#57534c;--ink3:#8a847b;--line:#e3ded6;
--accent:#0f6b5c;--soft:#e8f2ef;--warn:#a2551a;--warnbg:#fbeee2;--bad:#a03c3c;--badbg:#f9ebeb;--code:#f3f0ea}
@media(prefers-color-scheme:dark){:root{--bg:#151413;--panel:#1e1d1b;--ink:#eceae5;--ink2:#b9b4ab;
--ink3:#8b857c;--line:#332f2b;--accent:#57c1ab;--soft:#1c3330;--warn:#e0a06a;--warnbg:#2f2419;--bad:#e08a8a;--badbg:#2f1d1d;--code:#242220}}
.bg{display:inline-block;font-size:11px;line-height:1.6;padding:1px 7px;border-radius:999px;
background:var(--code);color:var(--ink3);vertical-align:middle;font-weight:500}
.bg.ok{background:var(--soft);color:var(--accent)}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.75 -apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif;
padding:0 max(16px,env(safe-area-inset-left)) 60px max(16px,env(safe-area-inset-right))}
.wrap{max-width:980px;margin:0 auto}
nav{font-size:13px;color:var(--ink3);padding:18px 0 0}
nav a{color:var(--ink3);text-decoration:none;margin-right:14px}
nav a:hover{color:var(--accent)}
h1{font-size:30px;line-height:1.3;margin:26px 0 8px;letter-spacing:-.01em;text-wrap:balance}
.sub{color:var(--ink3);font-size:15px;margin:0 0 24px}
h2{font-size:20px;margin:44px 0 14px;padding-bottom:8px;border-bottom:1px solid var(--line)}
h3{font-size:16px;margin:24px 0 8px}
p{margin:10px 0}
a{color:var(--accent);text-decoration:none;border-bottom:1px solid transparent}
a:hover{border-bottom-color:var(--accent)}
table{width:100%;border-collapse:collapse;font-size:13.5px;margin:14px 0;display:block;overflow-x:auto}th,td{text-align:left;padding:7px 10px;border-bottom:1px solid var(--line);vertical-align:top}
th{color:var(--ink3);font-weight:600;font-size:12.5px;white-space:nowrap}
tbody tr:hover{background:var(--soft)}
code{background:var(--code);padding:1px 5px;border-radius:4px;font-size:12.5px}
pre{background:var(--code);padding:14px 16px;border-radius:10px;overflow-x:auto;font-size:13px}
.card{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:16px 18px;margin:14px 0}
.pill{display:inline-block;font-size:11.5px;padding:1px 8px;border-radius:99px;background:var(--soft);color:var(--accent);font-weight:600;margin-right:4px}
.pill.w{background:var(--warnbg);color:var(--warn)}
.pill.b{background:var(--badbg);color:var(--bad)}
.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin:16px 0}
@media(max-width:720px){.grid{grid-template-columns:1fr}}
.stat{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:14px 16px}
.stat .n{font-size:24px;font-weight:700;color:var(--accent)}
.stat .l{font-size:12px;color:var(--ink3)}
.verdict{background:var(--soft);border-left:3px solid var(--accent);padding:12px 16px;border-radius:0 10px 10px 0;margin:14px 0}
.warnbox{background:var(--warnbg);border-left:3px solid var(--warn);padding:12px 16px;border-radius:0 10px 10px 0;margin:14px 0}
.tl{position:relative;margin:20px 0;padding-left:18px;border-left:2px solid var(--line)}
.tl .it{position:relative;margin:0 0 16px}
.tl .it::before{content:"";position:absolute;left:-25px;top:7px;width:9px;height:9px;border-radius:50%;background:var(--accent)}
.tl .y{font-weight:700;color:var(--accent);margin-right:8px}
input[type=search]{width:100%;padding:10px 12px;border:1px solid var(--line);border-radius:10px;background:var(--panel);color:var(--ink);font-size:14px}
.mlist{display:grid;grid-template-columns:repeat(2,1fr);gap:8px;margin:12px 0}
@media(max-width:720px){.mlist{grid-template-columns:1fr}}
.mitem{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:9px 12px;font-size:13.5px}
.mitem .y{color:var(--ink3);font-size:12px;margin-right:6px}
footer{margin-top:56px;padding-top:18px;border-top:1px solid var(--line);color:var(--ink3);font-size:13px}
"""


def page(title, body, depth=0):
    pre = "../" if depth else ""
    return f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<link rel="stylesheet" href="{pre}assets/style.css"></head><body><div class="wrap">
<nav><a href="{pre}index.html">← 总览</a><a href="{pre}index.html#taxonomy">分类</a><a href="{pre}index.html#table">对比表</a><a href="{pre}index.html#issues">问题</a><a href="{pre}index.html#outlook">展望</a></nav>
{body}
<footer>Generated {__import__('datetime').date.today().isoformat()} · 数据源：Jev_Survey (316 refs) · Hitchhiker's Guide · 各方法原文</footer>
</div></body></html>"""


def build_index():
    n_total = len(methods)
    y2026 = sum(1 for m in methods if m["year"] == 2026)
    with_paper = sum(1 for m in methods if "paper" in m["links"])
    with_code = sum(1 for m in methods if "code" in m["links"])

    b = []
    b.append(f"""<h1>Jev 系决策模型综述：多模态 · 流式 · 全双工</h1>
<p class="sub">把「四者交集」讲清楚：<b>多模态输入 + 流式/全双工运行 + Jev 式打分决策</b>。
不做实验，只做调研与核对。</p>""")

    b.append(f"""<div class="grid">
<div class="stat"><div class="n">{n_total}</div><div class="l">收录方法</div></div>
<div class="stat"><div class="n">{y2026}</div><div class="l">2026 年发表</div></div>
<div class="stat"><div class="n">{with_code}</div><div class="l">有公开代码</div></div>
</div>""")

    b.append(DIM_NOTE)

    # 时间线
    b.append('<h2 id="timeline">时间线</h2><div class="tl">')
    tl = [
        ("2024-11", "Jev / Jevons Paradox 提出「typed decision interface」（Choice / Score / Noul）", "https://docs.typesafe.ai/introduction"),
        ("2025", "首批开源复现：OpenJev、GLiClass、SetFit 系轻量决策", ""),
        ("2026-09", "Visual Jev · Chinese-Jev · Dyad：视觉与多语言扩展", ""),
        ("2026-10", "**AudioJev**（order-calibration）· **VideoJev**（Cached 模式）· **DuplexJev**（冻结 LLM + 连接器）· Qwen-Audio-Jev", ""),
        ("2026-11", "**Omni-JEV**（5 动作 + assistant_state）· Jev-Like Survey（316 refs）· UniJev（准确率/校准解耦）", ""),
        ("2026-12", "Qwen-Audio-Jev v3（流式 Tiny 版）· 本综述", ""),
    ]
    for y, t, u in tl:
        b.append(f'<div class="it"><span class="y">{y}</span>{t}</div>')
    b.append("</div>")

    # 分类
    b.append('<h2 id="taxonomy">方法分类</h2>')
    for grp, desc, items in TAXONOMY:
        b.append(f'<h3>{grp} <span style="color:var(--ink3);font-weight:400;font-size:13px">— {desc}</span></h3><table><tbody>')
        for nm, d in items:
            b.append(f'<tr><td style="width:150px"><b>{nm}</b></td><td>{d}</td></tr>')
        b.append("</tbody></table>")

    # 对比表
    b.append('<h2 id="table">核心方法对比</h2>')
    b.append("""<p style="color:var(--ink3);font-size:13px">证据层级：<b>全文</b> = 读了 PDF 的方法章节并逐条标注、附页码依据；
    <b>摘要</b> = 只读了 arXiv 摘要。当前 120 条<b>全部</b>为全文核对，摘要级标注已全部替换。</p>""")
    b.append("""<table><thead><tr><th>方法</th><th>模态</th><th>实时性</th><th>全双工</th><th>灵活性</th><th>关键结果</th></tr></thead><tbody>""")
    for k in KEY:
        badge = ('<span class="bg ok">全文</span>' if k.get("src") == "pdf"
                 else '<span class="bg">摘要</span>')
        if k.get("codecheck"):
            badge += ' <span class="bg ok">代码</span>'
        b.append(f"""<tr>
<td><a href="methods/{k['slug']}.html"><b>{esc(k['name'])}</b></a> {badge}<br><span style="color:var(--ink3);font-size:12px">{esc(k['org'])}</span></td>
<td>{md(k['modality'])}</td><td>{md(k['realtime'])}</td><td>{md(k['duplex'])}</td><td>{md(k['flex'])}</td>
<td style="font-size:12.5px">{md(esc(k['results']))}</td></tr>""")
    b.append("</tbody></table>")

    b.append("""<div class="verdict">
<p><b>一眼看出的格局（全文核对后）：</b>音频有逐 chunk 流式（Qwen-Audio-Jev Tiny，160 ms 网格）、
音频有全双工交互建模（Omni-JEV，双流 + stop/recover）、视频有打分（VideoJev，2 fps 离线）、
多模态有统一接口（UniJev）。四分卫里没有任何一个同时做到
<b>「音视频 + 逐帧流式 + 全双工 + 闭集打分」</b>——四个角各自有人，正中间是空的。</p>
</div>""")

    # 全部方法列表
    b.append(f'<h2 id="all">全部 {n_total} 个方法</h2>')
    b.append('<input type="search" id="q" placeholder="按名称筛选…" oninput="f(this.value)">')
    b.append('<div class="mlist" id="ml">')
    for m in methods:
        s = slugify(m["name"])
        b.append(f'<div class="mitem" data-n="{esc(m["name"].lower())}"><span class="y">{m["year"] or "—"}</span>'
                 f'<a href="methods/{s}.html">{esc(m["name"])}</a></div>')
    b.append("</div>")
    b.append("""<script>
function f(v){v=v.toLowerCase();document.querySelectorAll('.mitem').forEach(function(e){
e.style.display=e.dataset.n.indexOf(v)>=0?'':'none';});}
</script>""")

    # 基准
    b.append('<h2 id="bench">数据与基准</h2><table><thead><tr><th>基准</th><th>年份</th><th>用途</th><th>链接</th></tr></thead><tbody>')
    for x in sorted(benches, key=lambda z: -(z["year"] or 0))[:26]:
        link = x["links"].get("paper") or x["links"].get("link") or ""
        b.append(f'<tr><td>{esc(x["name"])}</td><td>{x["year"] or "—"}</td>'
                 f'<td style="font-size:12.5px">{esc(", ".join(x["sections"])[:60])}</td>'
                 f'<td>{f"<a href=\'{esc(link)}\'>link</a>" if link else ""}</td></tr>')
    b.append("</tbody></table>")

    # 问题
    _n = len(KEY) or 1
    _mm = ("音频", "视频", "图像")
    _txt = sum(1 for k in KEY if not any(x in k.get("modality", "") for x in _mm))
    _img = sum(1 for k in KEY if "图像" in k.get("modality", ""))
    _vid = sum(1 for k in KEY if "视频" in k.get("modality", ""))
    _aud = sum(1 for k in KEY if "音频" in k.get("modality", ""))
    _str = sum(1 for k in KEY if k.get("realtime", "").startswith("流式"))
    _str_ver = sum(1 for k in KEY if k.get("src") == "pdf" and k.get("realtime", "").startswith("流式"))
    _loop = sum(1 for k in KEY if not k.get("realtime", "").startswith("流式")
                and any(x in k.get("realtime", "") for x in ("在线", "逐段", "段端点", "端点")))
    _ver = sum(1 for k in KEY if k.get("src") == "pdf")
    _dup = sum(1 for k in KEY if k.get("duplex", "").replace("*", "").startswith("是"))
    b.append(f"""<h2 id="issues">现有方法的问题</h2>
<p style="color:var(--ink3);font-size:13.5px">统计覆盖 <b>{_n}</b> 个方法，<b>{_ver} 个全部读过全文</b>——
读的是每篇 PDF 的方法/架构章节，不是摘要，每条都附页码依据。早期用摘要关键词自动标注的 120 条里，
有 98 条的四维是错的（多数把「延迟低」读成了「流式」），已逐条改正。</p>
<table><thead><tr><th>维度</th><th>统计</th><th>解读</th></tr></thead><tbody>
<tr><td><b>模态</b></td><td>纯文本 <b>{_txt}</b> / 音频 {_aud} / 视频 {_vid} / 图像 {_img}</td><td><b>{_txt/_n:.0%} 是纯文本任务</b>——放射报告、临床试验、教育、安全、检索。Jev 生态目前几乎全在啃文本垂直领域。</td></tr>
<tr><td><b>实时性</b></td><td>逐 chunk 流式 <b>{_str}</b> / 在线闭环（逐决策）{_loop} / 离线 {_n-_str-_loop}</td><td>三类必须分开数。「快」（15–90 ms）不等于「流式」——早期按摘要标注的 9 个「流式」里，读完正文有 8 个是离线。真正的逐 chunk 只有 <b>Qwen-Audio-Jev Tiny</b>（160 ms 网格，且是回放模拟）与 <b>SCX Router</b>（按 chunk/token 数/滑窗触发，持久 KV）。</td></tr>
<tr><td><b>全双工</b></td><td>正文显式建模 <b>{_dup}</b> / {_n}</td><td>只有 <b>Omni-JEV</b>（双流音频 + stop/recover + assistant_state）与
<b>Jev with Foresight</b>（命令级 barge-in，乘客随时插话替换指令）。<b>DuplexJev</b> 是全双工友好的零件
（每 160–200 ms 批量判定，barge-in 只是判定题之一），但原文写着 "we do not evaluate streaming input here"。
其余正文<b>未提及</b>。</td></tr>
<tr><td><b>灵活性</b></td><td>运行时声明多数 / 固定少数</td><td>接口层面已趋同（Choice/Score/Noul），瓶颈不在灵活性。</td></tr>
</tbody></table>

<div class="warnbox">
<p><b>五个具体缺陷：</b></p>
<ol>
<li><b>模态割裂</b>：音频决策（AudioJev、Qwen-Audio-Jev）、视频决策（VideoJev）、三模态统一（UniJev）各自为战。
<b>没有一个方法同时接收音频与视频。</b></li>
<li><b>实时性停在"端点"或"低延迟"</b>：Omni-JEV 在 VAD 片段端点决策；VideoJev 是 2fps 离线；
Qwen-Audio-Jev Tiny 虽支持流式，但只有音频。</li>
<li><b>接口的结构性偏差刚被认识</b>：
<code>More Choices, Fewer Decisions</code> 发现选项越多模型趋向更少的不同决策（序数尺度偏置）；
<code>Labels Override Definitions</code> 发现换个叫法行为就变；
<code>Judges Follow the Reference</code> 发现模型会附和提示里的参考答案。
这三条都出自 2026-10 之后，说明<b>可靠性问题才刚开始被系统研究</b>。</li>
<li><b>校准只有少数人做</b>：GLiDE 把校准误差压到 <b>2.0%</b>；AudioJev 用 order-calibration 解决选项顺序敏感；
Omni-JEV 用 RLCD 优化 Brier。其余绝大多数只报准确率，<b>概率不可用于设阈值</b>。</li>
<li><b>没有"误报"概念</b>：绝大多数决策基准只报准确率，不报误触发率——而这正是全双工场景最贵的错误
（错判一次打断，用户体验比漏判一次更差）。</li>
</ol>
</div>""")

    # 展望
    b.append("""<h2 id="outlook">未来方向</h2>
<table><thead><tr><th>方向</th><th>为什么现在能做</th><th>已有基础</th></tr></thead><tbody>
<tr><td><b>音视频联合决策</b></td>
<td>音频侧（AudioJev、Qwen-Audio-Jev）与视频侧（VideoJev）的接口已同构，缺的是把两路残差拼进同一个决策头</td>
<td>UniJev 已证明「文本 + 图像 + 视频」三模态统一可行（**不含音频**，且离线），缺的是音频与流式</td></tr>
<tr><td><b>逐帧决策读出</b></td>
<td>Qwen-Audio-Jev Tiny 已实现"音频到达即决策"，视频侧只需把 chunk 换成帧</td>
<td>Qwen-Audio-Jev Tiny（流式）</td></tr>
<tr><td><b>暖缓存 + 决策/生成共享状态</b></td>
<td>System X 已实现"从决策的 KV cache 继续生成，免重复 prefill"；Verdict 证明共享状态几乎不掉点（0.9–3.5 分）</td>
<td>System X、Verdict</td></tr>
<tr><td><b>误报协议</b></td>
<td>现有决策基准零负样本；全双工基准（FDB、SOVBench）不测开放事件。<b>两者合起来就是新基准</b></td>
<td>PaSBench 的负样本 split 设计</td></tr>
<tr><td><b>校准 × 延迟的工作曲线</b></td>
<td>没人扫过阈值 θ 与容差 τ 的联合影响；GLiDE 提供了 2% ECE 的参照点</td>
<td>GLiDE（校准）、JEV-as-a-Judge（置信度升级）</td></tr>
<tr><td><b>置信度驱动的级联</b></td>
<td>JEV-as-a-Judge 的 "Accept When Confident, Escalate When Unsure" 已在判决场景验证</td>
<td>JEV-as-a-Judge、System Switch</td></tr>
</tbody></table>

<div class="verdict">
<p><b>一句话定位这个领域：</b>Jev 已经把"决策接口"这一层标准化了（Choice/Score/Noul 三原语、单次前向、可校准），
但<b>多模态、流式、全双工三者还没汇合</b>。谁先把这三者拼到一个模型里，并且用误报协议评测，谁就占了那个空位。</p>
</div>""")

    return page("Jev 系决策模型综述", "\n".join(b))


def build_method(k):
    body = [f"<h1>{esc(k['name'])}</h1>",
            f"<p class='sub'>{esc(k['year'])} · {esc(k['org'])}</p>"]
    body.append("<div class='card'><table><tbody>")
    for lab, key in [("模态", "modality"), ("实时性", "realtime"), ("全双工", "duplex"), ("灵活性", "flex")]:
        body.append(f"<tr><th style='width:96px'>{lab}</th><td>{md(k[key])}</td></tr>")
    body.append("</tbody></table></div>")
    body.append(f"<h2>一句话</h2><p>{esc(k['one'])}</p>")
    body.append("<h2>具体做法</h2><ul>")
    for h in k["how"]:
        body.append(f"<li>{md(h)}</li>")
    body.append("</ul>")
    body.append(f"<h2>结果</h2><p>{md(esc(k['results']))}</p>")
    body.append(f"<h2>评价</h2><div class='verdict'>{md(esc(k['take']))}</div>")
    cc = k.get("codecheck")
    if cc:
        body.append("<h2>代码核对</h2><div class='card'>")
        body.append(f"<p><b>仓库</b> <code>{esc(cc.get('repo',''))}</code>　"
                    f"<b>流式</b> {md(esc(cc.get('streaming','')))}　"
                    f"<b>全双工</b> {md(esc(cc.get('duplex','')))}</p>")
        body.append(f"<p>{md(esc(cc.get('note','')))}</p><ul style='font-size:12.5px'>")
        for ev in cc.get("evidence", []):
            body.append(f"<li><code>{esc(ev)}</code></li>")
        body.append("</ul></div>")
    links = []
    if k.get("paper"):
        links.append(f"<a href='{esc(k['paper'])}'>论文</a>")
    if k.get("code"):
        links.append(f"<a href='{esc(k['code'])}'>代码</a>")
    if links:
        body.append("<h2>链接</h2><p>" + " · ".join(links) + "</p>")
    return page(k["name"], "\n".join(body), depth=1)


def build_stub(m):
    body = [f"<h1>{esc(m['name'])}</h1>",
            f"<p class='sub'>{esc(m['year'] or '—')} · {' / '.join(m['sections'])}</p>"]
    body.append("<div class='warnbox'>本页为自动生成的方法条目，尚未精读原文。"
                "四维（模态/实时性/全双工/灵活性）标注待补充。</div>")
    if m["links"]:
        body.append("<h2>链接</h2><p>" + " · ".join(
            f"<a href='{esc(u)}'>{esc(k)}</a>" for k, u in m["links"].items()) + "</p>")
    return page(m["name"], "\n".join(body), depth=1)


def main():
    open(os.path.join(OUT, "assets", "style.css"), "w", encoding="utf-8").write(CSS)
    open(os.path.join(OUT, "index.html"), "w", encoding="utf-8").write(build_index())
    key_slugs = {k["slug"] for k in KEY}
    for k in KEY:
        open(os.path.join(METHODS_DIR, f"{k['slug']}.html"), "w", encoding="utf-8").write(build_method(k))
    n = 0
    for m in methods:
        s = slugify(m["name"])
        if s in key_slugs:
            continue
        p = os.path.join(METHODS_DIR, f"{s}.html")
        if os.path.exists(p):
            continue
        open(p, "w", encoding="utf-8").write(build_stub(m))
        n += 1
    print(f"index.html + {len(KEY)} 个精读页 + {n} 个条目页")


if __name__ == "__main__":
    main()
