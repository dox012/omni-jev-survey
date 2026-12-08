"""从 arXiv 摘要自动补齐四维（模态/实时性/全双工/灵活性），写入 key_methods.json。

用法：
    python -I enrich.py <abstracts.json> [--append]
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
STORE = os.path.join(ROOT, "key_methods.json")
sys.stdout.reconfigure(encoding="utf-8")

MOD = {
    "音频": r"\b(audio|speech|acoustic|waveform|voice)\b",
    "视频": r"\b(video|temporal grounding|frames)\b",
    "图像": r"\b(image|visual|pixel|scene)\b",
    "文本": r"\b(text|language model|token)\b",
}
RT = r"\b(streaming|stream|online|real-time|realtime|low-latency|latency|incremental|causal)\b"
DUP = r"\b(duplex|full-duplex|turn-taking|barge-in|interrupt|backchannel)\b"
FLEX = r"\b(open-vocabulary|arbitrary|runtime|user-supplied|typed|choice|noul|score|candidate)\b"
CODE = r"github\.com|huggingface\.co"


def classify(ab):
    mods = [k for k, pat in MOD.items() if re.search(pat, ab, re.I)]
    rt = "流式/在线" if re.search(RT, ab, re.I) else "离线"
    dup = "是" if re.search(DUP, ab, re.I) else "否"
    flex = "运行时声明" if re.search(FLEX, ab, re.I) else "固定"
    return mods, rt, dup, flex


def first_sentence(ab, n=150):
    s = re.split(r"(?<=[.!?])\s+", ab)
    return (s[0] if s else ab)[:n]


def main():
    path = sys.argv[1]
    batch = json.load(open(path, encoding="utf-8"))
    store = json.load(open(STORE, encoding="utf-8")) if os.path.exists(STORE) else []
    have = {x["arxiv"] for x in store if x.get("arxiv")}
    added = 0
    for aid, v in batch.items():
        if aid in have:
            continue
        mods, rt, dup, flex = classify(v["abstract"])
        store.append(dict(
            arxiv=aid, name=v["title"].split(":")[0][:70], title=v["title"],
            year=2026, modality="+".join(mods) or "文本",
            realtime=rt, duplex=dup, flex=flex,
            one=first_sentence(v["abstract"]),
            abstract=v["abstract"], auto=True,
        ))
        added += 1
    json.dump(store, open(STORE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"新增 {added} 条，库中共 {len(store)} 条")
    for x in store[-added:]:
        print(f"  {x['arxiv']} {x['name'][:40]:<42} {x['modality']:<10} {x['realtime']:<8} {x['duplex']} {x['flex']}")


if __name__ == "__main__":
    main()
