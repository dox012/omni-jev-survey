"""把全文核对过的四维标注写回 key_methods.json。

用法：
    python -I apply_verified.py verified.json [--dry]

verified.json : [{arxiv, name, modality, realtime, duplex, flex, readout, results,
                  evidence:{...}, pages_read:[...]}, ...]

写入规则：
    · auto 置 False（人工/全文核对过）
    · source 置 "pdf"
    · 覆盖 modality / realtime / duplex / flex
    · readout / results / evidence / pages_read 一并存档，供站点展示
"""
import json
import io
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
STORE = os.path.join(ROOT, "key_methods.json")
sys.stdout.reconfigure(encoding="utf-8")


def main():
    path = sys.argv[1]
    dry = "--dry" in sys.argv
    batch = json.load(io.open(path, encoding="utf-8"))
    store = json.load(io.open(STORE, encoding="utf-8"))
    by_id = {x.get("arxiv"): x for x in store if x.get("arxiv")}

    changed, missing = 0, []
    for v in batch:
        aid = v.get("arxiv")
        rec = by_id.get(aid)
        if rec is None:
            missing.append(aid)
            continue
        before = (rec.get("modality"), rec.get("realtime"), rec.get("duplex"), rec.get("flex"))
        rec["modality"] = v.get("modality", rec.get("modality"))
        rec["realtime"] = v.get("realtime", rec.get("realtime"))
        rec["duplex"] = v.get("duplex", rec.get("duplex"))
        rec["flex"] = v.get("flex", rec.get("flex"))
        rec["auto"] = False
        rec["source"] = "pdf"
        for k in ("readout", "results", "evidence", "pages_read"):
            if v.get(k):
                rec[k] = v[k]
        after = (rec.get("modality"), rec.get("realtime"), rec.get("duplex"), rec.get("flex"))
        flag = "  <<< 改" if before != after else ""
        changed += before != after
        print(f"{aid} {rec.get('name','')[:38]:<40}")
        print(f"   前 {' / '.join(map(str, before))}")
        print(f"   后 {' / '.join(map(str, after))}{flag}")

    if missing:
        print("\n未在库中找到：", missing)
    print(f"\n更新 {len(batch)} 条，其中四维有变化 {changed} 条")

    if not dry:
        json.dump(store, io.open(STORE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("已写回", STORE)


if __name__ == "__main__":
    main()
