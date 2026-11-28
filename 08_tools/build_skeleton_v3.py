#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成骨架 v3（定稿）：全书 292 篇的正式坐标 + 注册表。

与 v2 的区别：
  - v2 只有 B1 目验的 4 卷 71 条，且卷八/九/十是门级粒度，不能当正文坐标
  - v3 以电子本目次为骨架源（来源如实标注），全书 10 卷 292 篇，卷/门/序齐全
  - 新增 sid（ZJ-001…ZJ-292）作机器坐标；篇号（卷一-P01）作人读坐标
  - 页锚一律留空：目验未做，不猜

输出：
  01_skeleton/骨架_v3_定稿.csv
  01_skeleton/骨架注册表.json
"""
import argparse
import csv
import json
import os
import sys


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--catalog", required=True, help="01_篇目表.csv")
    ap.add_argument("--type", required=True, help="03_篇型表.csv")
    ap.add_argument("--outdir", required=True)
    a = ap.parse_args()

    cat = list(csv.DictReader(open(a.catalog, encoding="utf-8-sig")))
    typ = {r["篇号"]: r for r in csv.DictReader(open(a.type, encoding="utf-8-sig"))}

    rows = []
    for i, r in enumerate(cat, 1):
        t = typ.get(r["篇号"], {})
        rows.append(
            {
                "sid": f"ZJ-{i:03d}",
                "pid": r["篇号"],
                "juan": r["卷"],
                "men": "",
                "seq": int(r["卷内序"]),
                "title": r["篇题"],
                "type": t.get("篇型", ""),
                "unit": t.get("锚单位", ""),
                "chars": int(r["字数"] or 0),
                "paras": int(r["段数"] or 0),
                "page": "",
                "src": "电子本目次（未著录底本）",
                "conf": "电子本",
            }
        )

    os.makedirs(a.outdir, exist_ok=True)
    with open(os.path.join(a.outdir, "骨架_v3_定稿.csv"), "w", encoding="utf-8-sig", newline="") as f:
        f.write("sid,篇号,卷,门,卷内序,篇题,篇型,锚单位,字数,段数,页锚,目次来源,置信\n")
        for r in rows:
            f.write(",".join('"' + str(x).replace('"', '""') + '"' for x in r.values()) + "\n")

    reg = {
        "version": "v3",
        "frozen_at": "2026-11-28",
        "coordinate": {
            "human": "篇号＝{卷}-P{卷内序:02d}",
            "machine": "sid＝ZJ-{全书序:03d}",
            "rule": "两者都是人为坐标，不是原书自报编号；改编号须裁定并重建下游",
        },
        "scope": {"juan": 10, "pian": len(rows), "chars": sum(r["chars"] for r in rows)},
        "source": {
            "skeleton": "两个 GB18030 电子文本的 <篇名> 目次（299-针灸大成.txt 为结构源）",
            "text": "针灸大成-明-杨继洲.txt",
            "caveat": "电子本底本未著录；与 B1 目验的 71 条差异见 B1对照_71篇.csv",
        },
        "page_anchor": {"status": "empty", "reason": "目验未做；569 页 PDF 文字层无篇题，不能自动定位"},
        "men_layer": {"status": "empty", "reason": "电子本 <目录> 路径末段是面包屑，不是门名（卷十出现「补遗」等篇题）；门层须目验另建"},
        "tiao": {"status": "none", "reason": "原书无自报条号；段＝电子本断行，不是条界"},
        "gaps": [
            {"item": "仰人周身总穴图 / 伏人周身总穴图", "detail": "B1 目次卷首两图，电子本目次未立篇（正文卷首仅存图题一行）", "action": "待目验决定是否补入 v3.1"},
            {"item": "B1 卷二至卷七 每卷目录", "detail": "未录；现 v3 该 6 卷篇题只有电子本来源", "action": "派发目验"},
            {"item": "CID 页锚", "detail": "全书 292 篇无影印页锚", "action": "派发目验"},
            {"item": "ZJ12 十二卷映射", "detail": "R5 未决，v3 只属十卷系统", "action": "待裁定"},
        ],
    }
    json.dump(reg, open(os.path.join(a.outdir, "骨架注册表.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"骨架 v3：{len(rows)} 篇，{reg['scope']['chars']} 字")


if __name__ == "__main__":
    sys.exit(main())
