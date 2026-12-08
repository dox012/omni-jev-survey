"""把代码核对结果写回 key_methods.json。

用法：
    python -I apply_code.py code_check.json [--dry]

code_check.json : [{"arxiv":"...", "repo":"owner/name", "streaming":"是|否|部分",
                    "duplex":"是|否|部分", "note":"...", "evidence":["file.py:12 ..."]}]

写入字段：code（dict），并在 build_site 里显示为「代码」徽章。
"""
import io
import json
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
STORE = os.path.join(ROOT, "key_methods.json")
sys.stdout.reconfigure(encoding="utf-8")


def main():
    batch = json.load(io.open(sys.argv[1], encoding="utf-8"))
    dry = "--dry" in sys.argv
    store = json.load(io.open(STORE, encoding="utf-8"))
    by_id = {x.get("arxiv"): x for x in store if x.get("arxiv")}
    miss = []
    for v in batch:
        rec = by_id.get(v.get("arxiv"))
        if rec is None:
            miss.append(v.get("arxiv"))
            continue
        rec["codecheck"] = v
        print(f"{v['arxiv']} {rec.get('name','')[:34]:<36} streaming={v.get('streaming')} duplex={v.get('duplex')}")
    if miss:
        print("未找到:", miss)
    if not dry:
        json.dump(store, io.open(STORE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("已写回")


if __name__ == "__main__":
    main()
