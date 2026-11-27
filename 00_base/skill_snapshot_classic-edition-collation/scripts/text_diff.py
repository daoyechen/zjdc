#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""字符级差异块提取：把两版文本切成「差异块」，并区分标点差异与文字差异。

用法：
    python3 scripts/text_diff.py a.txt b.txt                 # 人读摘要
    python3 scripts/text_diff.py a.txt b.txt --csv out.csv   # 逐块 CSV
    python3 scripts/text_diff.py a.txt b.txt --json out.json # 供网页内嵌

为什么要区分两类：
    一个本子有录点、另一个没有，纯标点差异常占 60–70%。
    全画出来会把正文糊满，真差异反而看不见。
    所以标点差异只计数，文字差异才进差异表。

可选：
    --min-len N     忽略总长小于 N 的对（默认 0）
    --no-strip      关闭「去标点后相同即判标点差异」（注意：会产生大量噪声）

输出 CSV 字段：
    idx,a_start,a_end,b_start,b_end,type,a_text,b_text,context_a

退出码：0 成功 / 2 用法错误
"""
import sys, os, csv, json, difflib, argparse

PUNCT = set("，。、；：？！「」『』（）《》〈〉·…—－﹣–,. ;:?!\"'()[]<>【】〔〕“”‘’\n\r\t　")

def strip_punct(s):
    return "".join(ch for ch in s if ch not in PUNCT)

def diff_blocks(a, b, no_strip=False):
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    blocks = []
    n_pct = 0
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            continue
        sa, sb = a[i1:i2], b[j1:j2]
        if not no_strip and strip_punct(sa) == strip_punct(sb):
            n_pct += 1
            continue
        blocks.append({"a0": i1, "a1": i2, "b0": j1, "b1": j2,
                       "type": "txt", "a": sa, "b": sb})
    # 合并相邻块（两块之间在两侧都紧邻）
    merged = []
    for blk in blocks:
        if merged and merged[-1]["a1"] == blk["a0"] and merged[-1]["b1"] == blk["b0"]:
            merged[-1]["a1"] = blk["a1"]
            merged[-1]["b1"] = blk["b1"]
            merged[-1]["a"] = a[merged[-1]["a0"]:merged[-1]["a1"]]
            merged[-1]["b"] = b[merged[-1]["b0"]:merged[-1]["b1"]]
        else:
            merged.append(blk)
    for i, blk in enumerate(merged):
        blk["idx"] = i
    return merged, n_pct

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("a"); ap.add_argument("b")
    ap.add_argument("--csv"); ap.add_argument("--json")
    ap.add_argument("--min-len", type=int, default=0)
    ap.add_argument("--no-strip", action="store_true")
    a = ap.parse_args()

    if not os.path.exists(a.a) or not os.path.exists(a.b):
        print("文件不存在"); return 2
    ta = open(a.a, encoding="utf-8", errors="replace").read()
    tb = open(a.b, encoding="utf-8", errors="replace").read()
    if a.min_len and (len(ta) < a.min_len or len(tb) < a.min_len):
        print(f"跳过：长度 {len(ta)}/{len(tb)} < {a.min_len}"); return 0

    blocks, n_pct = diff_blocks(ta, tb, a.no_strip)
    sa, sb = strip_punct(ta), strip_punct(tb)
    ratio = difflib.SequenceMatcher(None, sa, sb, autojunk=False).ratio() if (sa or sb) else 1.0

    print(f"A: {a.a}  {len(ta)} 字")
    print(f"B: {a.b}  {len(tb)} 字")
    print(f"去标点相似度: {ratio*100:.1f}%")
    print(f"文字差异块: {len(blocks)}")
    print(f"标点差异块: {n_pct}（只计数，不进差异表）")
    print(f"文字差异字数: A {sum(x['a1']-x['a0'] for x in blocks)} / B {sum(x['b1']-x['b0'] for x in blocks)}")
    if ratio < 0.70 and min(len(sa), len(sb)) >= 8:
        print("⚠ 对齐可疑（<70%）：先查页序/切分是否错位，再当版本差异看")

    if a.csv:
        with open(a.csv, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            w.writerow(["idx", "a_start", "a_end", "b_start", "b_end",
                        "type", "a_text", "b_text", "context_a"])
            for x in blocks:
                s = max(0, x["a0"] - 12); e = min(len(ta), x["a1"] + 12)
                ctx = ta[s:x["a0"]] + "[" + ta[x["a0"]:x["a1"]] + "]" + ta[x["a1"]:e]
                w.writerow([x["idx"], x["a0"], x["a1"], x["b0"], x["b1"],
                            x["type"], x["a"], x["b"], ctx.replace("\n", "⏎")])
        print("CSV ->", a.csv)

    if a.json:
        out = {"a_file": os.path.basename(a.a), "b_file": os.path.basename(a.b),
               "a_len": len(ta), "b_len": len(tb),
               "strip_ratio": round(ratio, 4),
               "text_blocks": len(blocks), "punct_blocks": n_pct,
               "blocks": blocks}
        with open(a.json, "w", encoding="utf-8") as f:
            json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
        print("JSON ->", a.json)

    # 摘要：前 10 块
    if blocks:
        print("\n前 10 块：")
        for x in blocks[:10]:
            print(f"  [{x['idx']:>3}] 「{x['a'][:24]}」 → 「{x['b'][:24]}」")
    return 0

if __name__ == "__main__":
    sys.exit(main())
