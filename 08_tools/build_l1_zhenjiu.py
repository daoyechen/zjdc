#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从电子文本构建《针灸大成》L1 v0 结构（卷/篇/段）。

输入（NAS，只读）：
  03_电子文本/299-针灸大成.txt      结构主源：<篇名> 标记，292 篇，含卷标记
  03_电子文本/针灸大成-明-杨继洲.txt 文本/分段源：段为原电子本断行
  02_现代排印与讲义/针灸大成  [明]杨继洲（高清文字版）.pdf  页锚源（可选，需 pypdf）

输出：
  50_data/52_l1_assembly/zhenjiu/01_篇目表.csv
  50_data/52_l1_assembly/zhenjiu/02_正文.json
  50_data/52_l1_assembly/zhenjiu/00_构建报告.md

纪律：
  - 篇号 J{卷}-P{序} 是人为坐标，据电子本目次，不是原书自报。
  - 段 = 电子本断行，不是校勘条界；条界待裁定。
  - 不改输入，不改 NAS。
"""
import argparse
import hashlib
import json
import os
import re
import sys

CN = "一二三四五六七八九十"
JUAN_RE = re.compile(r"^卷([" + CN + r"]+)$")


def sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read_gb(path: str) -> str:
    return open(path, "rb").read().decode("gb18030")


def clean_lines(text: str):
    out = []
    for raw in text.splitlines():
        s = raw.strip().replace("\u3000", " ").strip()
        if s:
            out.append(s)
    return out


def parse_registry(txt2: str):
    """返回 [(卷, 门, 篇题)]，顺序即正文顺序。<目录> 行带「卷一\\门名」路径。"""
    juan, men, items = None, None, []
    for line in txt2.splitlines():
        s = line.strip()
        if s.startswith("<目录>"):
            v = s[4:].strip()
            if not v:
                continue
            if JUAN_RE.match(v):
                juan, men = v, None
            elif "\\" in v:
                parts = v.split("\\")
                if JUAN_RE.match(parts[0]):
                    juan, men = parts[0], parts[1]
            continue
        if s.startswith("<篇名>"):
            v = s[4:].strip()
            if not v or v == "针灸大成":
                continue
            if JUAN_RE.match(v):
                juan, men = v, None
                continue
            items.append((juan, men, v))
    return items


def find_title_indices(lines, items):
    """按篇题在 txt1 行序列中单调定位，返回每篇的题行下标（未中为 None）。"""
    pos, out = 0, []
    for _, _, title in items:
        idx = None
        for i in range(pos, len(lines)):
            if lines[i] == title:
                idx = i
                break
        out.append(idx)
        if idx is not None:
            pos = idx + 1
    return out


def slice_text(lines, items, indices):
    """按定位下标切分正文。段 = 电子本断行；卷头与「卷N 门」页眉行剔除。"""
    HEADER = re.compile(r"^卷[" + CN + r"]+(\s|$)")
    out = []
    for k, (juan, men, title) in enumerate(items):
        idx = indices[k]
        if idx is None:
            out.append(dict(juan=juan, men=men, title=title, note="", paras=[], line_start=None, found=False))
            continue
        end = indices[k + 1] if k + 1 < len(items) and indices[k + 1] is not None else len(lines)
        kk = idx + 1
        note = ""
        if kk < end and lines[kk].startswith("（") and lines[kk].endswith("）") and len(lines[kk]) <= 20:
            note = lines[kk]
            kk += 1
        paras = []
        while kk < end:
            if lines[kk] != title and not HEADER.match(lines[kk]):
                paras.append(lines[kk])
            kk += 1
        out.append(dict(juan=juan, men=men, title=title, note=note, paras=paras, line_start=idx, found=True))
    return out


def pdf_pages(pdf_path: str):
    """返回每页文本（GBK 解码）；无 pypdf 时返回 None。"""
    try:
        import warnings

        warnings.filterwarnings("ignore")
        import pypdf
    except Exception:
        return None
    if not os.path.exists(pdf_path):
        return None
    reader = pypdf.PdfReader(pdf_path)
    pages = []
    for p in reader.pages:
        try:
            raw = p.extract_text() or ""
        except Exception:
            raw = ""
        try:
            txt = raw.encode("latin-1", "ignore").decode("gb18030", "ignore")
        except Exception:
            txt = raw
        pages.append(re.sub(r"\s+", "", txt))
    return pages


def locate_pages(items, pages):
    """按篇题首次出现定位 PDF 页（单调前进）；跳过目次页（单页含大量篇题）。"""
    if pages is None:
        return [None] * len(items)
    joined = [re.sub(r"\s+", "", p) for p in pages]
    norm = [re.sub(r"[（《》）()]", "", re.sub(r"\s+", "", t)) for _, t in items]
    # 目次页判定：只在前 10 页内，一页出现 >=5 个篇题
    toc = set()
    for pi, page in enumerate(joined[:10]):
        cnt = sum(1 for t in norm if t and t in page)
        if cnt >= 5:
            toc.add(pi)
    res, cur = [], 0
    for t in norm:
        hit = None
        for pi in range(cur, min(len(joined), cur + 40)):
            if pi in toc:
                continue
            if t and t in joined[pi]:
                hit = pi + 1
                cur = pi
                break
        res.append(hit)
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--nas", required=True, help="NAS 根目录（19_nas）")
    ap.add_argument("--out", required=True, help="输出目录 50_data/52_l1_assembly/zhenjiu")
    args = ap.parse_args()

    p_txt1 = os.path.join(args.nas, "03_电子文本", "针灸大成-明-杨继洲.txt")
    p_txt2 = os.path.join(args.nas, "03_电子文本", "299-针灸大成.txt")
    p_pdf = os.path.join(args.nas, "02_现代排印与讲义", "针灸大成  [明]杨继洲（高清文字版）.pdf")
    os.makedirs(args.out, exist_ok=True)

    t1_raw, t2_raw = read_gb(p_txt1), read_gb(p_txt2)
    lines1 = clean_lines(t1_raw)
    items = parse_registry(t2_raw)
    indices = find_title_indices(lines1, items)
    sliced = slice_text(lines1, items, indices)
    # 页锚：本 PDF 文字层无篇题页眉（标题不入文字流），标题匹配不可靠；
    # 字位比例映射因图页（整页无文字）漂移，同样不可用。页锚待建，从 B1/R03 目验页补。
    anchors = [None] * len(items)

    # 卷内序号
    seq = {}
    rows = []
    data = []
    for rec, anchor in zip(sliced, anchors):
        j = rec["juan"] or "卷?"
        seq[j] = seq.get(j, 0) + 1
        pid = f"{j}-P{seq[j]:02d}"
        body = "".join(rec["paras"])
        data.append(
            dict(
                pid=pid,
                juan=rec["juan"],
                men=rec["men"],
                seq=seq[j],
                title=rec["title"],
                note=rec["note"],
                pdf_page=anchor,
                para_count=len(rec["paras"]),
                char_count=len(body),
                paras=rec["paras"],
            )
        )
        rows.append(
            [
                pid,
                rec["juan"] or "",
                rec["men"] or "",
                seq[j],
                rec["title"],
                rec["note"],
                len(rec["paras"]),
                len(body),
                anchor if anchor else "",
                (rec["paras"][0][:24] if rec["paras"] else ""),
            ]
        )

    with open(os.path.join(args.out, "01_篇目表.csv"), "w", encoding="utf-8-sig", newline="") as f:
        f.write("篇号,卷,目录路径末段,卷内序,篇题,篇注,段数,字数,PDF页,首句\n")
        for r in rows:
            f.write(",".join('"' + str(x).replace('"', '""') + '"' for x in r) + "\n")

    with open(os.path.join(args.out, "02_正文.json"), "w", encoding="utf-8") as f:
        json.dump(
            dict(
                source=dict(
                    txt_struct=os.path.basename(p_txt2),
                    txt_text=os.path.basename(p_txt1),
                    txt_struct_sha256=sha256(p_txt2),
                    txt_text_sha256=sha256(p_txt1),
                    pdf=os.path.basename(p_pdf) if os.path.exists(p_pdf) else None,
                    pdf_sha256=sha256(p_pdf) if os.path.exists(p_pdf) else None,
                ),
                note="篇号据电子本目次人为编号；段=电子本断行，非校勘条界",
                pian=data,
            ),
            f,
            ensure_ascii=False,
            indent=1,
        )

    total_char = sum(d["char_count"] for d in data)
    total_para = sum(d["para_count"] for d in data)
    empty = [d["title"] for d in data if d["char_count"] == 0]
    no_anchor = [d["title"] for d in data if not d["pdf_page"]]
    with open(os.path.join(args.out, "00_构建报告.md"), "w", encoding="utf-8") as f:
        f.write("# L1 v0 构建报告（自动生成）\n\n")
        f.write(f"- 结构主源：`{os.path.basename(p_txt2)}`（sha256 `{sha256(p_txt2)[:16]}…`）\n")
        f.write(f"- 文本/分段源：`{os.path.basename(p_txt1)}`（sha256 `{sha256(p_txt1)[:16]}…`）\n")
        f.write(f"- 篇数：**{len(data)}**；段数：**{total_para}**；正文字数：**{total_char}**\n")
        f.write(f"- 空正文档：{len(empty)} {empty[:5]}\n")
        f.write("- 页锚：**待建**。569 页 PDF 文字层不含篇题页眉（标题未入文字流），标题匹配不可靠；"
                "字位比例映射因图页漂移同样不可用。页锚须从 B1/R03 目验页补。\n")
        f.write("\n> 篇号是人为坐标；段是电子本断行，不是校勘条界。\n")
    print(f"篇 {len(data)} 段 {total_para} 字 {total_char} 空 {len(empty)} 无锚 {len(no_anchor)}")


if __name__ == "__main__":
    sys.exit(main())
