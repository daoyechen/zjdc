#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把逐条判语聚合成「篇 → 集 → 时间区间」，供阅读页的衍生资料栏使用。

聚合规则：
  同一篇 + 同一集，按时间排序，间隔 > 900 秒切段；每段输出 [t0, t1] 与条数。
  区间不是原视频的章节标记，只是「这一篇的讲解落在这些时段」的实测范围。

输出：50_data/51_notes/nihai/03_章节视频索引.csv
"""
import argparse
import csv
import json
import os
import sys
from collections import defaultdict

GAP = 900  # 15 分钟


def secs(t):
    h, m, s = (int(x) for x in t.split(":"))
    return h * 3600 + m * 60 + s


def hms(s):
    return f"{s // 3600:02d}:{s % 3600 // 60:02d}:{s % 60:02d}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--notes", required=True)
    ap.add_argument("--catalog", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    cat = {r["篇号"]: r for r in csv.DictReader(open(a.catalog, encoding="utf-8-sig"))}
    notes = [json.loads(l) for l in open(a.notes, encoding="utf-8")]

    buckets = defaultdict(list)  # (pian, ep) -> [(sec, note)]
    for n in notes:
        for pid in n["pian_ids"]:
            buckets[(pid, n["src"]["ep"])].append((secs(n["src"]["t_hms"]), n))

    rows, stats = [], defaultdict(int)
    for (pid, ep), items in sorted(buckets.items(), key=lambda kv: (kv[0][0], kv[0][1])):
        items.sort(key=lambda x: x[0])
        seg = [items[0]]
        for cur, nxt in zip(items, items[1:]):
            if nxt[0] - cur[0] > GAP:
                rows.append((pid, ep, seg))
                seg = []
            seg.append(nxt)
        rows.append((pid, ep, seg))

    with open(a.out, "w", encoding="utf-8-sig", newline="") as f:
        f.write("篇号,卷,篇题,集,时间起,时间止,分钟,判语数,BVID,时间起秒\n")
        for pid, ep, seg in rows:
            t0, t1 = seg[0][0], seg[-1][0]
            bvid = seg[0][1]["src"]["bvid"]
            f.write(
                ",".join(
                    '"' + str(x).replace('"', '""') + '"'
                    for x in [pid, cat[pid]["卷"], cat[pid]["篇题"], ep, hms(t0), hms(t1), round((t1 - t0) / 60, 1), len(seg), bvid, t0]
                )
                + "\n"
            )
            stats[pid] += len(seg)

    print(f"区间 {len(rows)} 段，覆盖 {len(stats)} 篇；平均每篇 {len(rows)/max(1,len(stats)):.1f} 段")
    multi = [(p, c) for p, c in stats.items() if c > 2]
    print("区间数 >2 的篇:", len(multi), multi[:10])
    no = [p for p in cat if p not in stats]
    print("无衍生资料的篇:", len(no))


if __name__ == "__main__":
    sys.exit(main())
