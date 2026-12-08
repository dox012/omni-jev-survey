"""合并 verified*.json 与 verified/ 目录下的分批核对结果，去重后写 verified_all.json。

用法：python -I collect.py
"""
import glob
import io
import json
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.stdout.reconfigure(encoding="utf-8")


def load(path):
    try:
        d = json.load(io.open(path, encoding="utf-8"))
    except Exception as e:
        print(f"  跳过 {os.path.basename(path)}: {type(e).__name__}")
        return []
    if isinstance(d, dict):
        d = [d]
    return [x for x in d if isinstance(x, dict) and x.get("arxiv")]


def main():
    files = sorted(glob.glob(os.path.join(ROOT, "verified_*.json")))
    files += sorted(glob.glob(os.path.join(ROOT, "verified", "*.json")))
    files = [f for f in files if not f.endswith("verified_all.json")]
    out, seen, dup = [], set(), 0
    for f in files:
        for x in load(f):
            if x["arxiv"] in seen:
                dup += 1
                continue
            seen.add(x["arxiv"])
            out.append(x)
    json.dump(out, io.open(os.path.join(ROOT, "verified_all.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print(f"读入 {len(files)} 个文件，{len(out)} 条唯一记录（重复 {dup}）")


if __name__ == "__main__":
    main()
