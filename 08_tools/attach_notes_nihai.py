#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""倪海厦《人纪·针灸大成》判语 → L1 篇级挂接（L2 第一层）。

原则：
  - 只做篇级锚（scope=pian）。判语 h2 是经络/主题，不是原书篇题，映射按主题判定，逐条写依据与置信。
  - 不改判语源件（NAS 只读）；只读 entries.jsonl，输出到 50_data/51_notes/nihai/。
  - 不造条号；不做字符区间；穴位级（unit_type=xue）留第二层。

输出：50_data/51_notes/nihai/{01_挂接表.csv, notes_pian.jsonl, manifest.json}
"""
import argparse
import collections
import csv
import hashlib
import json
import os
import sys

# h2 -> (篇号列表, 依据, 置信)
MAP = {
    "手太阴肺经": (["卷六-P04", "卷六-P05", "卷六-P06"], "卷六 手太阴经穴主治/穴歌/考正穴法", "高"),
    "手阳明大肠经": (["卷六-P07", "卷六-P08", "卷六-P09"], "卷六 手阳明三篇", "高"),
    "足阳明胃经": (["卷六-P10", "卷六-P11", "卷六-P12"], "卷六 足阳明三篇", "高"),
    "足太阴脾经": (["卷六-P13", "卷六-P14", "卷六-P15"], "卷六 足太阴三篇", "高"),
    "手少阴心经": (["卷六-P16", "卷六-P17", "卷六-P18"], "卷六 手少阴三篇", "高"),
    "手太阳小肠经": (["卷六-P19", "卷六-P20", "卷六-P21"], "卷六 手太阳三篇", "高"),
    "足太阳膀胱经": (["卷六-P22", "卷六-P23", "卷六-P24"], "卷六 足太阳三篇", "高"),
    "足少阴肾经": (["卷六-P25", "卷六-P26", "卷六-P27"], "卷六 足少阴三篇", "高"),
    "手厥阴心包经": (["卷七-P01", "卷七-P02", "卷七-P03"], "卷七 手厥阴三篇", "高"),
    "手少阳三焦经": (["卷七-P04", "卷七-P05", "卷七-P06"], "卷七 手少阳三篇", "高"),
    "足少阳胆经": (["卷七-P07", "卷七-P08", "卷七-P09"], "卷七 足少阳三篇", "高"),
    "足厥阴肝经": (["卷七-P10", "卷七-P11", "卷七-P12"], "卷七 足厥阴三篇", "高"),
    "任脉": (["卷七-P13", "卷七-P14"], "卷七 任脉经穴歌/考正穴法", "高"),
    "督脉": (["卷七-P15", "卷七-P16"], "卷七 督脉经穴歌/考正穴法", "高"),
    "十五络与奇经余论": (["卷七-P17", "卷七-P18", "卷七-P19", "卷七-P20", "卷七-P21", "卷七-P22", "卷七-P23"], "卷七 督任要穴、奇经八脉、十五络、经筋", "中"),
    "针法手法": (
        ["卷四-P04", "卷四-P05", "卷四-P06", "卷四-P07", "卷四-P08", "卷四-P09", "卷四-P10", "卷四-P11",
         "卷四-P12", "卷四-P13", "卷四-P14", "卷四-P15", "卷四-P16", "卷四-P17", "卷四-P18", "卷四-P20",
         "卷三-P16", "卷三-P17", "卷三-P18", "卷三-P19", "卷三-P20"],
        "卷四 九针/针法/补泻 + 卷三 行针歌诀",
        "中",
    ),
    "治症各论": ([f"卷八-P{i:02d}" for i in range(14, 42)] + [f"卷九-P{i:02d}" for i in range(1, 8)], "卷八 各症门/中风/伤寒/杂病 + 卷九 治症总要等", "高"),
    "子午灵龟与理论收束": ([f"卷五-P{i:02d}" for i in range(4, 30)], "卷五 子午流注、八法八脉", "高"),
    "临床实操": (["卷九-P39"], "卷九 医案（主题相近，非篇题直指）", "低"),
    "易筋与收官": (["卷十-P15", "卷十-P16"], "卷十 内/外八段锦（导引）", "低"),
    "总论": (["卷一-P01", "卷一-P21"], "卷一 针道源流、手足阴阳流注论", "低"),
}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def secs(t):
    h, m, s = (int(x) for x in t.split(":"))
    return h * 3600 + m * 60 + s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--entries", required=True)
    ap.add_argument("--catalog", required=True, help="01_篇目表.csv")
    ap.add_argument("--xue", required=True, help="04_穴表.csv")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)

    cat = {r["篇号"]: r for r in csv.DictReader(open(a.catalog, encoding="utf-8-sig"))}
    # 穴表：写法 -> [(标准名, 经, 篇号)]；单字残体不作锚；多候选 = 歧义
    xue_map = {}
    for r in csv.DictReader(open(a.xue, encoding="utf-8-sig")):
        trip = (r["穴名"], r["经"], r["篇号"])
        for key in [r["穴名"]] + ([r["正文写法"]] if len(r["正文写法"]) >= 2 and not r["正文写法"].startswith("（") else []):
            lst = xue_map.setdefault(key, [])
            if trip not in lst:
                lst.append(trip)
    xue_names = sorted(xue_map, key=len, reverse=True)
    titles = {k: v["篇题"] for k, v in cat.items()}
    juan = {k: v["卷"] for k, v in cat.items()}

    rows = [json.loads(l) for l in open(a.entries, encoding="utf-8") if '"06-zhenjiu"' in l]
    notes, counts, unmapped = [], {}, set()
    for i, r in enumerate(rows, 1):
        h2 = r["h2"]
        if h2 not in MAP:
            unmapped.add(h2)
            continue
        pids = [p for p in MAP[h2][0] if p in cat]
        if not pids:
            unmapped.add(h2)
            continue
        counts[h2] = counts.get(h2, 0) + 1
        url = f"https://www.bilibili.com/video/{r['bvid']}?t={secs(r['t_hms'])}"
        q = r["quote"]
        hits, consumed = [], []
        for nm in xue_names:  # 先长后短；短名不得落在已命中的长名跨度内
            start = 0
            while True:
                i = q.find(nm, start)
                if i < 0:
                    break
                if any(not (i + len(nm) <= a or i >= b) for a, b in consumed):
                    start = i + 1
                    continue
                consumed.append((i, i + len(nm)))
                cands = xue_map[nm]
                entry = {"name": cands[0][0], "jing": cands[0][1], "pian_id": cands[0][2]}
                if len({c[0] for c in cands}) > 1:
                    entry["ambiguous"] = sorted({c[0] for c in cands})
                hits.append(entry)
                break
        notes.append(
            {
                "note_id": f"nh-{i:05d}",
                "scope": "pian",
                "pian_ids": pids,
                "anchor_confidence": MAP[h2][2],
                "book": r["book"],
                "h2": h2,
                "quote": r["quote"],
                "src": {
                    "bvid": r["bvid"],
                    "ep": r["ep"],
                    "section": r["section"],
                    "t_hms": r["t_hms"],
                    "url": url,
                    "source_file": r.get("source_file", ""),
                },
                "xue": hits,
                "license": "CC BY-NC-SA 4.0（倪海厦人纪语料库）",
            }
        )

    with open(os.path.join(a.out, "notes_pian.jsonl"), "w", encoding="utf-8") as f:
        for n in notes:
            f.write(json.dumps(n, ensure_ascii=False) + "\n")

    with open(os.path.join(a.out, "01_挂接表.csv"), "w", encoding="utf-8-sig", newline="") as f:
        f.write("h2,判语数,篇号,卷,篇题,依据,置信\n")
        for h2, (pids, why, conf) in MAP.items():
            for p in pids:
                if p not in cat:
                    continue
                f.write(",".join('"' + str(x).replace('"', '""') + '"' for x in [h2, counts.get(h2, 0), p, juan[p], titles[p], why, conf]) + "\n")

    xue_hits = [n for n in notes if n["xue"]]
    xue_count = collections.Counter(x["name"] for n in xue_hits for x in n["xue"])
    with open(os.path.join(a.out, "02_穴锚统计.csv"), "w", encoding="utf-8-sig", newline="") as f:
        f.write("穴名,经,篇号,判语数\n")
        for nm, c in xue_count.most_common():
            cands = xue_map[nm]
            label = nm
            if len({c[0] for c in cands}) > 1:
                label = nm + "（歧义：" + "/".join(sorted({c[0] for c in cands})) + "）"
            std, jing, pid = cands[0]
            f.write(",".join('"' + str(x).replace('"', '""') + '"' for x in [label, jing, pid, c]) + "\n")

    src_sha = sha256(a.entries)
    manifest = {
        "layer": "L2",
        "source": {
            "name": "nihai-renji-corpus / data/entries.jsonl",
            "book_filter": "06-zhenjiu",
            "sha256": src_sha,
            "license": "CC BY-NC-SA 4.0",
            "path": "10_material/19_nas/04_配套语料/nihai-renji-corpus/data/entries.jsonl",
        },
        "anchor": {"scope": "pian", "method": "h2 主题映射", "xue_layer": "字面命中（置信=中，未核语义；水分/命门/气海等常见词穴名可能误挂）"},
        "xue": {"notes_with_xue": len(xue_hits), "distinct_xue": len(xue_count)},
        "counts": {"source_entries": len(rows), "attached": len(notes), "unmapped": len(rows) - len(notes)},
        "per_h2": counts,
        "unmapped_h2": sorted(unmapped),
        "caveat": "篇级为粗锚：倪师按经络讲，不按原书篇题讲；穴位级锚需第二层。",
    }
    json.dump(manifest, open(os.path.join(a.out, "manifest.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"挂接 {len(notes)}/{len(rows)}；未映射 h2 {sorted(unmapped)}")


if __name__ == "__main__":
    sys.exit(main())
