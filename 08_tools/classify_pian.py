#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""(针灸大成) 篇型分类：292 篇 → 篇型 + 锚单位。

篇型只决定「将来篇内最小单位怎么切」，不影响本轮篇级挂接（scope=pian）。
两级判定：关键词规则 → 人工覆盖表（逐条写依据）；仍判不了的留「待判」，不猜。

输出：50_data/52_l1_assembly/zhenjiu/03_篇型表.csv
"""
import argparse
import collections
import csv
import os
import sys

# 人工覆盖：(卷, 篇题) -> (篇型, 锚单位, 依据)
OVERRIDE = {
    ("卷一", "针道源流"): ("论说", "duan", "书目源流，非韵文"),
    ("卷一", "针灸直指"): ("门", "—", "门头，0 字，不是篇"),
    ("卷一", "针灸方宜始论"): ("论说", "duan", "《素问》异法方宜，非灸法"),
    ("卷四", "中指取寸"): ("经穴", "xue", "取穴度量法"),
    ("卷六", "五脏六腑"): ("图", "fig", "脏腑图说"),
    ("卷七", "头部"): ("经穴", "xue", "部位取穴表"),
    ("卷七", "腹部"): ("经穴", "xue", "部位取穴表"),
    ("卷七", "背部"): ("经穴", "xue", "部位取穴表"),
    ("卷七", "手部"): ("经穴", "xue", "部位取穴表"),
    ("卷七", "足部"): ("经穴", "xue", "部位取穴表"),
    ("卷九", "艾叶"): ("灸法", "duan", "灸材"),
    ("卷九", "艾炷大小"): ("灸法", "duan", "灸法条目"),
    ("卷九", "点艾火"): ("灸法", "duan", "灸法条目"),
    ("卷九", "壮数多少"): ("灸法", "duan", "灸法条目"),
    ("卷九", "炷火先后"): ("灸法", "duan", "灸法条目"),
    ("卷九", "灸寒热"): ("灸法", "duan", "灸法条目"),
    ("卷十", "小儿"): ("论说", "duan", "总说"),
    ("卷十", "补遗"): ("论说", "duan", "补遗条目"),
    ("卷十", "益"): ("论说", "duan", "增补条目"),
    ("卷五", "十二经病井荥俞经合补虚泻实"): ("经穴", "xue", "井荥俞经合补泻"),
    ("卷五", "十二经治症主客原经（杨氏）"): ("经穴", "xue", "原经主客"),
    ("卷七", "奇经八脉（《节要》）"): ("经穴", "xue", "奇经八脉"),
    ("卷七", "十五络脉（《节要》）"): ("经穴", "xue", "十五络"),
    ("卷七", "十二经筋（《节要》）"): ("经穴", "xue", "十二经筋"),
    ("卷九", "相天时"): ("灸法", "duan", "灸忌时"),
    ("卷十", "保婴神术"): ("论说", "duan", "儿科总说"),
    ("卷十", "戒逆针灸"): ("论说", "duan", "禁忌论"),
    ("卷十", "内八段锦"): ("论说", "duan", "导引法"),
    ("卷十", "外八段锦"): ("论说", "duan", "导引法"),
    ("卷十", "三关"): ("论说", "duan", "儿科诊法"),
    ("卷十", "六筋"): ("论说", "duan", "儿科诊法"),
}
# 卷八十二经条目（寅、手太阴肺经 … 丑、足厥阴肝经）统一按经穴
ZHI = list("寅卯辰巳午未申酉戌亥子丑")

# (篇型, 锚单位, 关键词, 依据模板)
RULES = [
    ("医案", "duan", ["医案"], "病例体"),
    ("经穴", "xue", ["考正穴法", "经穴", "主治", "井穴", "募穴", "要穴", "奇穴", "穴同名异类", "看部取穴", "治病要穴", "穴起止歌", "穴歌"], "以穴立目"),
    ("歌赋", "ju", ["赋", "歌", "诀", "赞", "诗"], "韵文体，按句"),
    ("策论", "duan", ["策"], "问答体"),
    ("治症", "duan", ["门", "治症", "杂病", "伤寒", "中风", "疮毒", "喉痹", "淋闭", "眼目", "损伤", "婴童杂症", "诸症治法", "诸穴治法"], "按症立目"),
    ("灸法", "duan", ["灸", "艾", "炷", "壮数"], "灸法条目"),
    ("针法", "duan", ["针", "九针"], "针具与针法"),
    ("论说", "duan", ["论", "问答", "辩", "辨", "说", "法", "禁", "调护", "补泻", "源流", "难经", "尺寸", "生成数", "八会", "开阖", "时日"], "议论体"),
]


def classify(juan: str, title: str, chars: int):
    if chars == 0:
        return "门", "—", "0 字，门头"
    if juan == "卷八" and title[:1] in ZHI:
        return "经穴", "xue", "十二经条目（时辰＋经名）"
    if (juan, title) in OVERRIDE:
        k, u, why = OVERRIDE[(juan, title)]
        return k, u, why
    body = title.replace("针灸", "").replace("鍼灸", "")
    if "图" in body and "图歌" not in body:
        return "图", "fig", "题含「图」"
    # 韵文题尾优先：xxx赋/歌/诀/赞/诗（经穴歌、穴起止歌 除外）
    if body[-1:] in "赋歌诀赞诗" and not any(k in body for k in ("穴歌", "穴起止歌")):
        return "歌赋", "ju", "题末为韵文体裁"
    for kind, unit, kws, why in RULES:
        for kw in kws:
            if kw in body:
                return kind, unit, f"题含「{kw}」，{why}"
    return "待判", "duan", "无关键词命中"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--catalog", required=True, help="01_篇目表.csv")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    rows = list(csv.DictReader(open(a.catalog, encoding="utf-8-sig")))
    out = []
    for r in rows:
        chars = int(r["字数"] or 0)
        kind, unit, why = classify(r["卷"], r["篇题"], chars)
        out.append([r["篇号"], r["卷"], r["篇题"], chars, kind, unit, why, "人工" if (r["卷"], r["篇题"]) in OVERRIDE else ("规则" if kind not in ("待判",) else "待判")])

    with open(a.out, "w", encoding="utf-8-sig", newline="") as f:
        f.write("篇号,卷,篇题,字数,篇型,锚单位,判定依据,置信\n")
        for row in out:
            f.write(",".join('"' + str(x).replace('"', '""') + '"' for x in row) + "\n")

    c = collections.Counter(r[4] for r in out)
    u = collections.Counter(r[5] for r in out)
    print("篇型:", dict(c))
    print("锚单位:", dict(u))
    print("待判:", [r[0] + " " + r[2] for r in out if r[7] == "待判"])


if __name__ == "__main__":
    sys.exit(main())
