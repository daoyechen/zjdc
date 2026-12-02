#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""单栏对照阅读页：主文本固定为电子本，对照对象整体替换（夏校本 / 版本 / 倪师）。

差异直接内联在正文里：主文有而对照无 → <del>；对照有而主文无 → <ins>。
只算差异标记，不生成第二份全文，页面体积接近单版。

输入：02_正文.json、03_篇型表.csv、m01 节数据、03_章节视频索引.csv、
      R03页锚表.csv、大类对照.csv
输出：90_out/gujia/index.html（单文件，响应式，手机可读）
"""
import argparse
import csv
import difflib
import json
import os
import re
import sys
from collections import defaultdict

from opencc import OpenCC

CC = OpenCC("t2s")
PUNCT = set("，。、；：？！“”‘’（）《》〈〉「」『』…—·　 \n\t,. ;:?!\"'()[]{}<>-—/\\|~`@#$%^&*_+=")
BLOCK_INS = 60  # 超过此字数的插入折叠显示


def esc(s):
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def disp(s):
    """电子本占位符在显示层替换：KTKT/KT 是原书图像字占位，不臆补，只标成 □。"""
    s = esc(s)
    s = s.replace("KTKT", "□□").replace("KT", "□")
    s = s.replace("──图", "〔图〕").replace("──HT", "〔图〕").replace("──", "—")
    return s


def esc_attr(s):
    return esc(str(s)).replace('"', "&quot;").replace("\n", " ")


KT_TIP = "电子本原有图像字占位符（KT），未臆补"


def disp2(s):
    """disp 之后给 □ 挂上说明。"""
    return disp(s).replace("□", '<span class="kt" data-tip="' + KT_TIP + '">□</span>')


def nt(s):
    s = CC.convert(s or "")
    s = re.sub(r"（[^）]*）|\([^)]*\)|《[^》]*》|〈[^〉]*〉", "", s)
    return re.sub(r"[\s　]", "", s)


def nchar(c):
    return "" if c in PUNCT else CC.convert(c)


def is_formal(a, b):
    """去标点、繁简归一后相同 → 形式差异（异体/标点），不算实质异文。"""
    return "".join(nchar(c) for c in a) == "".join(nchar(c) for c in b)


def ratio(a, b):
    return difflib.SequenceMatcher(None, nt(a), nt(b)).ratio()


# ---------- 夏校本（1997 中国中医药·夏魁周校注）映射 ----------
def load_m01_secs(path):
    return json.load(open(path, encoding="utf-8"))


def map_m01(pian, secs):
    cand = defaultdict(list)
    for s in secs:
        cand[s["juan"]].append(dict(title=s["title"], paras=s["paras"],
                                    chars=sum(len(x) for x in s["paras"]), lv=s["level"]))
    out = {}
    for j in [f"卷{x}" for x in "一二三四五六七八九十"]:
        C = [c for c in cand.get(j, []) if c["chars"] > 0]
        V = [p for p in pian if p["juan"] == j]
        if not C or not V:
            continue
        n, m = len(C), len(V)
        NEG = -0.3
        S = [[0.0] * (m + 1) for _ in range(n + 1)]
        P = [[0] * (m + 1) for _ in range(n + 1)]
        for i in range(1, n + 1):
            S[i][0] = S[i - 1][0] + NEG
            P[i][0] = 1
        for k in range(1, m + 1):
            S[0][k] = S[0][k - 1] + NEG
            P[0][k] = 2
        for i in range(1, n + 1):
            for k in range(1, m + 1):
                r = ratio(C[i - 1]["title"], V[k - 1]["title"])
                la, lb = C[i - 1]["chars"], V[k - 1]["char_count"]
                lr = min(la, lb) / max(1, max(la, lb))
                sc = 0.7 * r + 0.3 * lr
                ok = (r >= 0.6) or (r >= 0.4 and lr >= 0.6)
                val = S[i - 1][k - 1] + (sc if ok else -1.0)
                up, le = S[i - 1][k] + NEG, S[i][k - 1] + NEG
                if val >= up and val >= le:
                    S[i][k], P[i][k] = val, 0
                elif up >= le:
                    S[i][k], P[i][k] = up, 1
                else:
                    S[i][k], P[i][k] = le, 2
        i, k = n, m
        while i > 0 or k > 0:
            if i > 0 and k > 0 and P[i][k] == 0:
                r = ratio(C[i - 1]["title"], V[k - 1]["title"])
                la, lb = C[i - 1]["chars"], V[k - 1]["char_count"]
                lr = min(la, lb) / max(1, max(la, lb))
                if (r >= 0.6) or (r >= 0.4 and lr >= 0.6):
                    out[V[k - 1]["pid"]] = dict(title=C[i - 1]["title"], paras=C[i - 1]["paras"],
                                                r=round(r, 2), lr=round(lr, 2))
                i -= 1
                k -= 1
            elif i > 0 and (P[i][k] == 1 or k == 0):
                i -= 1
            else:
                k -= 1
    # 跨卷补：题名高度相似（夏校本与本版分卷不同）
    used = {v["title"] for v in out.values()}
    for p in pian:
        if p["pid"] in out or p["char_count"] == 0:
            continue
        best = None
        for s in secs:
            if s["title"] in used or not s["paras"]:
                continue
            r = ratio(s["title"], p["title"])
            if r < 0.78:
                continue
            la, lb = sum(len(x) for x in s["paras"]), p["char_count"]
            lr = min(la, lb) / max(1, max(la, lb))
            if lr < 0.45:
                continue
            sc = 0.75 * r + 0.25 * lr
            if best is None or sc > best[0]:
                best = (sc, s, r, lr)
        if best:
            out[p["pid"]] = dict(title=best[1]["title"], paras=best[1]["paras"],
                                 r=round(best[2], 2), lr=round(best[3], 2), cross=True)
            used.add(best[1]["title"])
    return out


# ---------- 差异渲染 ----------
def build_segs(a, b):
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    segs, tips = [], []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            segs.append((i1, i2, "eq", a[i1:i2], "")); tips.append("")
        elif tag == "delete":
            segs.append((i1, i2, "del", a[i1:i2], "")); tips.append("")
        elif tag == "insert":
            segs.append((i1, i1, "ins", b[j1:j2], "ins")); tips.append("")
        else:
            x, y = a[i1:i2], b[j1:j2]
            form = is_formal(x, y)
            kind = "del" if form else "alt"
            t = ("标点异体：电子本「" + x + "」→ 夏校本「" + y + "」" if form
                 else "电子本「" + x + "」→ 夏校本「" + y + "」")
            segs.append((i1, i2, kind, x, "del")); tips.append(t)
            segs.append((i1, i1, "ins", y, "ins")); tips.append(t)
    for si, (s_, e_, kind, txt, cls) in enumerate(segs):
        if tips[si] or kind not in ("del", "ins"):
            continue
        if kind == "del" and si + 1 < len(segs) and segs[si + 1][2] == "ins" and not tips[si + 1]:
            t = "电子本「" + txt + "」→ 夏校本「" + segs[si + 1][3] + "」"
            tips[si] = tips[si + 1] = t
        elif kind == "del":
            tips[si] = "电子本「" + txt + "」，夏校本无此"
        else:
            tips[si] = "夏校本多出「" + txt + "」"
    return segs, tips


def render(p, m01):
    """按段落切差异段，输出 HTML 段落。返回 (段落html, 实质处数, 形式处数)。"""
    a = re.sub(r"\s+", "", "".join(p["paras"]))
    plain = [f"<p>{disp2(x)}</p>" for x in p["paras"]]
    if not m01:
        return plain, 0, 0, 0
    b = re.sub(r"\s+", "", "".join(m01["paras"]))
    if not b:
        return plain, 0, 0, 0
    segs, tips = build_segs(a, b)
    # 段落偏移
    offs, cur = [], 0
    for x in p["paras"]:
        t = re.sub(r"\s+", "", x)
        offs.append((cur, cur + len(t)))
        cur += len(t)
    out, n_sub, n_add, n_formal = [], 0, 0, 0
    used = set()
    for pi, (ps, pe) in enumerate(offs):
        buf = []
        for si, (s, e, kind, txt, cls) in enumerate(segs):
            if kind == "ins":
                if ps <= s <= pe and si not in used:
                    used.add(si)
                    punct_only = all(nchar(c) == "" for c in txt)
                    if len(txt) >= 30 and not punct_only:
                        buf.append(f'<ins class="i b">{disp(txt)}</ins>')
                        n_add += 1
                    elif len(txt) >= BLOCK_INS and not punct_only:
                        buf.append(f'<details class="insb"><summary>夏校本多出 {len(txt)} 字</summary>'
                                   f'<span>{disp(txt)}</span></details>')
                        n_add += 1
                    elif punct_only:
                        buf.append(f'<ins class="f">{disp(txt)}</ins>')
                        n_formal += 1
                    else:
                        buf.append(f'<ins class="i">{disp(txt)}</ins>')
                        n_add += 1
                continue
            lo, hi = max(s, ps), min(e, pe)
            if lo >= hi:
                continue
            piece = a[lo:hi]
            if kind == "eq":
                buf.append(disp2(piece))
            else:
                c = "a" if kind == "alt" else "d"
                buf.append(f'<del class="{c}">{disp2(piece)}</del>')
                if kind == "alt":
                    n_sub += 1
                else:
                    n_formal += 1
        out.append("<p>" + "".join(buf) + "</p>")
    return out, n_sub, n_add, n_formal


def render_hh(p, rec):
    """人卫本：diff / merged / none 三态。返回 (html, 改字, 增文, 形式, meta)。"""
    plain = [f"<p>{esc(x)}</p>" for x in p["paras"]]
    if not rec or rec.get("mode") == "none":
        return plain + ['<div class="note">人卫本无对应篇。</div>'], 0, 0, 0, dict(mode="none")
    if rec["mode"] == "merged":
        meta = dict(mode="merged", no=rec["no"], title=rec["title"], chars=rec.get("chars", 0))
        return plain + [f'<div class="note">人卫本并入第 {rec["no"]} 节「{esc(rec["title"])}」'
                        f'（{rec.get("chars",0)} 字），未逐字对照。</div>'], 0, 0, 0, meta
    h, ns, na, nf = render(p, dict(paras=rec["paras"]))[0:4]
    return h, ns, na, nf, dict(mode="diff", no=rec["no"], title=rec["title"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pian", required=True)
    ap.add_argument("--type", required=True)
    ap.add_argument("--m01secs", required=True)
    ap.add_argument("--hh", required=True, help="人卫本索引 07_人卫本索引.json")
    ap.add_argument("--ranges", required=True)
    ap.add_argument("--r03", required=True)
    ap.add_argument("--zjm", required=True, help="ZJ12映射.csv（v3篇→R03卷序）")
    ap.add_argument("--classes", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    pian = json.load(open(a.pian, encoding="utf-8"))["pian"]
    typ = {r["篇号"]: r for r in csv.DictReader(open(a.type, encoding="utf-8-sig"))}
    secs = load_m01_secs(a.m01secs)
    m01 = map_m01(pian, secs)
    hh = json.load(open(a.hh, encoding="utf-8"))["pian"]

    # 倪区间
    rg = defaultdict(list)
    for r in csv.DictReader(open(a.ranges, encoding="utf-8-sig")):
        rg[r["篇号"]].append([int(r["集"]), r["BVID"], r["时间起"], r["时间止"],
                              int(r["判语数"]), int(r["时间起秒"])])

    # R03 映射：先用 ZJ12映射 定卷/序（245 篇落位），再查页锚表拿 PDF 页与实测状态
    anchor = {}
    for r in csv.DictReader(open(a.r03, encoding="utf-8-sig")):
        anchor[(r["卷"], r["序"])] = r
    r03map = {}
    for r in csv.DictReader(open(a.zjm, encoding="utf-8-sig")):
        pid = r["v3篇号"]; j = (r["R03卷"] or "").strip(); seq = (r["R03序"] or "").strip()
        if not j or not seq:
            continue
        A = anchor.get((j, seq))
        r03map[pid] = dict(j=j, t=r["R03篇题"] or "", ye=(A["叶码"] if A else ""),
                           pg=(A["PDF页"] if A else ""), st=(A["页锚状态"] if A else ""),
                           rel=r["关系"])
    # 兜底：主表未落位的（多为「细目/并入」类），按题名相似度取 R03 目次最近条
    pool = list(anchor.values())
    for p in pian:
        if p["pid"] in r03map:
            continue
        best = None
        for r in pool:
            sc = ratio(r["篇题"], p["title"])
            if sc < 0.55:
                continue
            if best is None or sc > best[0]:
                best = (sc, r)
        if best:
            r = best[1]
            r03map[p["pid"]] = dict(j=r["卷"], t=r["篇题"], ye=r["叶码"], pg=r["PDF页"],
                                    st=r["页锚状态"], rel="近似（细目）", seq=r["序"])
    # 重复指向超过 3 篇的，判为无效（题名同而实非一条，如 14 条「考正穴法」都指向「穴法圖」）
    share = defaultdict(list)
    for pid, v in r03map.items():
        if v.get("rel", "").startswith("近似"):
            share[(v["j"], v.get("seq", ""))].append(pid)
    for key, pids in share.items():
        if len(pids) > 3:
            for pid in pids:
                r03map[pid] = dict(j=r03map[pid]["j"], t=r03map[pid]["t"], ye="", pg="", st="",
                                   rel="并入（无独立条）", seq=r03map[pid].get("seq", ""))

    # B1 大类
    cls = defaultdict(list)
    for r in csv.DictReader(open(a.classes, encoding="utf-8-sig")):
        for t in (r["归入篇题"] or "").split("；"):
            if t:
                cls[(r["卷"], t)].append(r["B1大类"])

    data, meta = {}, dict(pian=len(pian), m01=0, sub=0, add=0, formal=0, cov=0, vids=0)
    nav = []
    for j in [f"卷{x}" for x in "一二三四五六七八九十"]:
        rows = []
        for p in pian:
            if p["juan"] != j:
                continue
            pid = p["pid"]
            htmlp, nsub, nadd, nformal = render(p, m01.get(pid))
            hh_html, hh_sub, hh_add, hh_f, hh_meta = render_hh(p, hh.get(pid))
            if m01.get(pid):
                meta["m01"] += 1
            meta["sub"] += nsub
            meta["add"] += nadd
            meta["formal"] += nformal
            vids = rg.get(pid, [])
            if vids:
                meta["cov"] += 1
                meta["vids"] += len(vids)
            item = dict(id=pid, j=j, t=p["title"], ty=typ.get(pid, {}).get("篇型", ""), n=p["char_count"],
                        h=htmlp, d=nsub, ad=nadd, f=nformal,
                        hh=hh_html, hd=hh_sub, ha=hh_add, hf=hh_f, hm=hh_meta,
                        md=None if not m01.get(pid) else dict(t=m01[pid]["title"], r=m01[pid]["r"],
                                                              lr=m01[pid]["lr"], x=m01[pid].get("cross", False)),
                        v=vids, r3=r03map.get(pid), b1=cls.get((j, p["title"]), [])[:1])
            data[pid] = item
            rows.append(dict(id=pid, t=p["title"], d=nsub + nadd, v=len(vids), m=1 if m01.get(pid) else 0))
        nav.append(dict(j=j, ps=rows))

    payload = dict(meta=meta, nav=nav, pian=data)
    html = TPL.replace("__DATA__", json.dumps(payload, ensure_ascii=False, separators=(",", ":")))
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    open(a.out, "w", encoding="utf-8").write(html)
    print(f"{a.out}  {os.path.getsize(a.out)/1024/1024:.2f} MB")
    print(f"篇 {meta['pian']}｜夏校本对上 {meta['m01']}｜改字 {meta['sub']} 处 + 增文 {meta['add']} 处｜标点异体 {meta['formal']} 处｜有讲解 {meta['cov']} 篇 / {meta['vids']} 段")


TPL = r"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>针灸大成 · 对照阅读</title><style>
:root{--bg:#f6f3ec;--paper:#fffdf8;--line:#e2d9c8;--ink:#241f19;--dim:#7d7365;--acc:#8a6d3b;
--del:#b3453a;--delbg:#f7e4e0;--ins:#2b6b58;--insbg:#e2efe9;--w:#a99a80;--wbg:#f3eee3}
@media(prefers-color-scheme:dark){:root{--bg:#171512;--paper:#1f1c18;--line:#332e26;--ink:#e9e2d5;--dim:#9a9082;--acc:#c9a86a;
--del:#e08d7f;--delbg:#3a231f;--ins:#7fc4ab;--insbg:#1b3129;--w:#8b8172;--wbg:#262119}}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.95 -apple-system,"PingFang SC","Hiragino Sans GB",sans-serif}
header{position:sticky;top:0;z-index:9;background:var(--bg);border-bottom:1px solid var(--line);padding:8px 14px 9px}
.bar{display:flex;gap:8px;align-items:center;flex-wrap:nowrap;max-width:720px;margin:0 auto}
select{font:inherit;font-size:13px;padding:6px 8px;border:1px solid var(--line);border-radius:8px;background:var(--paper);color:var(--ink);flex:1;min-width:0}
.seg{display:flex;flex:none;border:1px solid var(--line);border-radius:8px;overflow:hidden;background:var(--paper)}
.seg .btn{border:0;border-radius:0;border-left:1px solid var(--line);padding:6px 9px;font-size:12.5px;background:transparent;color:var(--dim)}
.seg .btn:first-child{border-left:0}
.seg .btn.on{background:var(--acc);color:#fff}
.btn.sm{padding:3px 8px;font-size:12px}
.btn{font:inherit;font-size:13px;padding:5px 10px;border:1px solid var(--line);border-radius:7px;background:var(--paper);color:var(--ink);cursor:pointer;white-space:nowrap}
.btn:active{background:var(--wbg)}
.btn.on{background:var(--acc);border-color:var(--acc);color:#fff}

main{max-width:720px;margin:0 auto;padding:0 18px 90px}
h1{font:600 23px/1.4 "Songti SC","STSong",serif;letter-spacing:1.5px;margin:24px 0 6px}
.meta{font-size:11.5px;color:var(--dim);display:flex;gap:6px;flex-wrap:wrap;margin-bottom:6px}
.meta span{border:1px solid var(--line);border-radius:10px;padding:0 7px;background:var(--paper)}
.sum{display:flex;gap:8px;align-items:center;flex-wrap:wrap;font-size:12.5px;color:var(--dim);
border-top:1px solid var(--line);border-bottom:1px solid var(--line);padding:7px 0;margin:14px 0 18px}
.sum b{color:var(--acc);font-weight:600}
.sum .ok{color:var(--ins)}
.meta .no{color:var(--del);border-color:var(--delbg)}
.txt{font:17.5px/2.08 "Songti SC","STSong",serif;text-align:justify}
.txt p{margin:0 0 .55em;text-indent:2em}
del{text-decoration:none;border-bottom:1.5px solid var(--del);background:var(--delbg);color:var(--del);padding:0 1px;border-radius:2px}
del.d{border-bottom-style:dotted;background:var(--wbg);color:var(--w)}
ins{text-decoration:none;border-bottom:1.5px solid var(--ins);background:var(--insbg);color:var(--ins);padding:0 1px;border-radius:2px;font-size:.94em}

ins.f{background:none;color:inherit;border:0;padding:0;font-size:inherit}
.kt{border-bottom:1px dotted var(--w);cursor:help}
.vw{position:relative;margin-left:auto;display:flex;align-items:stretch;border:1px solid var(--line);border-radius:8px;background:var(--paper);flex:none}
.vpl{display:flex;align-items:center;gap:5px;padding:3px 9px;text-decoration:none;color:var(--acc);font-size:12px;font-weight:600}
.vpl:hover{background:var(--wbg);border-radius:7px 0 0 7px}
.vdr{border:0;border-left:1px solid var(--line);background:transparent;color:var(--dim);padding:0 7px;cursor:pointer;font-size:10px;line-height:1}
.vdr:hover{background:var(--wbg);border-radius:0 7px 7px 0}
.vmenu{display:none;position:absolute;right:0;top:calc(100% + 5px);z-index:30;min-width:220px;background:var(--paper);
border:1px solid var(--line);border-radius:9px;box-shadow:0 10px 28px rgba(0,0,0,.16);padding:4px}
.vmenu.on{display:block}
.vmenu a{display:flex;justify-content:space-between;gap:10px;padding:7px 9px;border-radius:6px;text-decoration:none;color:var(--ink);font-size:12.5px}
.vmenu a:hover{background:var(--wbg)}
.vmenu em{font-style:normal;color:var(--dim);font-size:11.5px}
.vstand{display:flex;justify-content:flex-end;margin:2px 0 10px}
.hint{display:none;font-size:12.5px;color:var(--dim);line-height:1.8;padding:6px 0 0}
.hint.on{display:block}
#tip{position:fixed;z-index:99;left:0;top:0;max-width:300px;padding:6px 10px;border-radius:7px;
background:#2b2419;color:#f9f4e8;font:13px/1.65 -apple-system,"PingFang SC",sans-serif;letter-spacing:.2px;
box-shadow:0 6px 20px rgba(0,0,0,.24);opacity:0;transition:opacity .1s;pointer-events:none}
#tip.on{opacity:1}
@media(prefers-color-scheme:dark){#tip{background:#efe6d5;color:#221d16}}
ins.i.b{border-left:2px solid var(--ins);padding:1px 5px;margin:0 1px;border-radius:0 3px 3px 0}
body.hidef del.d{background:none;color:inherit;border-bottom:0;padding:0;border-radius:0}
body.hidef ins.f{display:none}
body.hidef del.d::after{content:""}
details.insb{margin:6px 0 10px;border-left:2px solid var(--ins);background:var(--insbg);border-radius:0 5px 5px 0;padding:3px 10px;text-indent:0}
details.insb summary{cursor:pointer;font:12.5px/1.9 -apple-system,sans-serif;color:var(--ins);list-style:none}
details.insb summary::-webkit-details-marker{display:none}
details.insb span{display:block;font:15.5px/1.95 "Songti SC",serif;color:var(--ink);margin-top:4px}
.pure del,.pure ins{background:none;color:inherit;border:0;padding:0;font-size:inherit;text-decoration:none}
.pure ins,.pure details.insb{display:none}
.card{background:var(--paper);border:1px solid var(--line);border-radius:9px;padding:12px 14px;margin:10px 0}
.card h4{margin:0 0 8px;font-size:13px;letter-spacing:1px;color:var(--dim);font-weight:600}
.row{display:flex;gap:10px;font-size:13.5px;line-height:1.85;padding:5px 0;border-top:1px dashed var(--line)}
.row:first-of-type{border-top:0}
.row .k{color:var(--dim);width:76px;flex:none;font-size:12px}
.vid{display:flex;justify-content:space-between;align-items:center;gap:8px;padding:9px 2px;border-top:1px dashed var(--line);text-decoration:none;color:var(--ink);font-size:14px}
.vid:first-child{border-top:0}
.vid b{font-weight:600;color:var(--acc)}
.vid:hover{background:var(--wbg);border-radius:6px}
.vid em{font-style:normal;color:var(--dim);font-size:12px}
details.note{margin:30px 0 0;border-top:1px solid var(--line);padding-top:12px;font-size:12.5px;color:var(--dim);line-height:1.85}
details.note summary{cursor:pointer;letter-spacing:.5px}
details.note p{margin:8px 0 0}
.nav2{display:flex;justify-content:space-between;gap:10px;margin:22px 0 0;padding-top:14px;border-top:1px solid var(--line)}
.nav2 .btn{flex:1;text-align:center;overflow:hidden;text-overflow:ellipsis}
.dl{max-height:0;overflow:hidden;transition:max-height .25s}
.dl.open{max-height:70vh;overflow:auto}
.dl .it{padding:7px 2px;border-top:1px dashed var(--line);font-size:13px;line-height:1.7;cursor:pointer}
.dl .it:first-child{border-top:0}
.dl .a{color:var(--del)}.dl .b{color:var(--ins)}
.dl .no{color:var(--dim);font-size:11px;margin-right:4px}
.flash{animation:fl 1.6s ease}
@keyframes fl{0%,60%{background:#f5e6b8}100%{background:transparent}}
@media(max-width:520px){body{font-size:15.5px}.txt{font-size:16.5px;line-height:2}h1{font-size:20px}main{padding:0 13px 80px}
header{padding:7px 10px 8px}select{font-size:12.5px;padding:6px 6px}.seg .btn{padding:6px 7px;font-size:12px}
.sum{gap:7px}.btn.sm{padding:3px 7px;font-size:11.5px}}
</style></head><body>
<header>
<div class="bar">
  <select id="sel" aria-label="选择篇"></select>
  <div class="seg" id="mode" role="group" aria-label="对照对象">
    <button class="btn on" data-m="m01" title="正文内联标出与夏校本的差异">夏校本</button>
    <button class="btn" data-m="hh" title="正文内联标出与人卫本的差异">人卫本</button>
    <button class="btn" data-m="ver" title="版本坐标">版本</button>
    <button class="btn" data-m="pure" title="隐去差异标记">原文</button>
  </div>
</div>
</header>
<main id="main"></main>
<script>
const D=__DATA__;const M=D.pian;const ALL=[];D.nav.forEach(g=>g.ps.forEach(p=>ALL.push(p.id)));
const esc=s=>String(s||'').replace(/[&<>]/g,x=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[x]));
let cur=ALL[0],mode='m01';
// 选择器
const sel=document.getElementById('sel');
sel.innerHTML=D.nav.map(g=>`<optgroup label="${g.j}">`+g.ps.map(p=>`<option value="${p.id}">${esc(p.t)}${p.d?' ·'+p.d:''}</option>`).join('')+'</optgroup>').join('');
sel.value=cur;sel.onchange=()=>{cur=sel.value;draw();};
let showFormal=false;
document.body.classList.add('hidef');
document.querySelectorAll('#mode .btn').forEach(b=>b.onclick=()=>{
  mode=b.dataset.m;document.querySelectorAll('#mode .btn').forEach(x=>x.classList.toggle('on',x===b));draw();
});
function vidWidget(p){
  // 粗锚：该篇在该集判语 >3 条视为整集讲此篇，不给时间戳；<=3 条才定位到秒
  const vs=(p.v||[]).slice().sort((a,b)=>a[0]-b[0]);
  if(!vs.length)return '';
  const timed=v=>v[4]<=3;
  const url=v=>timed(v)?`https://www.bilibili.com/video/${v[1]}?t=${v[5]}`:`https://www.bilibili.com/video/${v[1]}`;
  const tag=v=>`针${String(v[0]).padStart(2,'0')}`;
  const lb=v=>timed(v)?`${tag(v)} ${v[2]}`:`${tag(v)} 整集`;
  const f=vs[0],n=vs.length;
  return `<div class="vw">
    <a class="vpl" href="${url(f)}" target="_blank" rel="noopener" title="倪师 ${tag(f)}${timed(f)?' '+f[2]:'（整集）'} · ${f[4]} 条判语">
      <svg width="11" height="11" viewBox="0 0 12 12" aria-hidden="true"><path d="M3 2l7 4-7 4z" fill="currentColor"/></svg><span>${tag(f)}</span></a>
    ${n>1?`<button class="vdr" id="vdr" title="共 ${n} 个视频">▾</button>
    <div class="vmenu" id="vmenu">${vs.map(v=>`<a href="${url(v)}" target="_blank" rel="noopener"><span>${lb(v)}</span><em>${v[2].slice(0,5)}–${v[3].slice(0,5)} · ${v[4]} 条</em></a>`).join('')}</div>`:''}
  </div>`;
}

function draw(){
  const p=M[cur];const i=ALL.indexOf(cur);
  let body='';
  if(mode==='m01'||mode==='hh'||mode==='pure'){
    const arr=(mode==='hh')?p.hh:p.h;
    body=(arr||[]).map(x=>x).join('')||'<p style="color:var(--dim)">本篇无正文（门头）。</p>';
  }else if(mode==='ver'){
    const r3=p.r3,b1=p.b1&&p.b1[0],md=p.md;
    body=`<div class="card"><h4>版本坐标</h4>
      <div class="row"><div class="k">篇号</div><div>${p.id} · ${esc(p.ty||'')} · ${p.n} 字</div></div>
      <div class="row"><div class="k">清抄本</div><div>${b1?esc(b1)+'（大类，机械归属）':'目录无对应大类'}</div></div>
      <div class="row"><div class="k">民国本</div><div>${r3?`卷${r3.j}${r3.seq?'·'+r3.seq:''} · ${esc(r3.t)} · 叶码 ${esc(r3.ye)||'—'} · ${r3.pg?('PDF '+r3.pg+(r3.st?'（'+esc(r3.st)+'）':'')):esc(r3.st||r3.rel||'页锚未定')}`:'目次未匹配'}</div></div>
      <div class="row"><div class="k">夏校本</div><div>${md?esc(md.t)+`（题名相似 ${md.r}${md.x?' · 跨卷':''}）`:'无对应篇'}</div></div>
    </div>
    <div class="card"><h4>说明</h4><div style="font-size:13.5px;color:var(--dim);line-height:1.85">
      篇级坐标出自排印本切分。清抄本＝國圖善本 18180（十卷，只到目录大类）；民国本＝大中国图书公司本（十二卷）——<b>叶码是编目者估算，与实位可差 20 叶</b>，PDF 页为逐页读图实测（上册 173 条、下册 131 条已定位）。</div></div>`;
  }else{
    body=(p.h||[]).join('')||'';
  }
  const isHH = mode==='hh';
  const md = isHH ? p.hm : p.md;
  const nsub = isHH ? p.hd : p.d, nadd = isHH ? p.ha : p.ad, nfor = isHH ? p.hf : p.f;
  const same = md && nsub===0 && nadd===0;
  const label = isHH ? '人卫本' : '夏校本';
  const merged = isHH && md && md.mode==='merged';
  const sum = (mode==='m01'||mode==='hh'||mode==='pure') && md ? `<div class="sum">
      ${merged
        ? `<span>人卫本并入第 <b>${md.no}</b> 节「${esc(md.title)}」（${md.chars} 字）</span>`
        : (same?`<span class="ok">与${label}逐字一致</span>`:`<span>异文 · 改字 <b>${nsub}</b> · 增文 <b>${nadd}</b></span>`)}
      ${!merged?`<button class="btn sm${showFormal?' on':''}" id="tfb">标点异体 ${nfor}</button>`:''}
      ${!merged&&(nsub+nadd)?`<button class="btn sm" id="tg">差异清单</button>`:''}
      <button class="btn sm" id="th" title="怎么看差异">?</button>
      ${vidWidget(p)}
    </div><div class="hint" id="hint">悬停或点按带底色／虚线的字，看该处具体差异。红底＝电子本有而夏校本不同或无；绿底＝夏校本多出；虚线＝标点或异体。</div><div class="dl" id="dl"></div>` : '';
  document.getElementById('main').innerHTML=`
    <h1>${esc(p.t)}</h1>
    <div class="meta"><span>${p.id}</span><span>${esc(p.ty||'')}</span><span>${p.n} 字</span>
      ${p.md?`<span>夏校本：${esc(p.md.t)}</span>`:`<span class="no">夏校本无对应</span>`}
      ${p.hm&&p.hm.mode==='diff'?`<span>人卫本：${esc(p.hm.title)}</span>`:''}</div>
    ${sum||!p.v.length?'':`<div class="vstand">${vidWidget(p)}</div>`}
    ${sum}<div class="txt ${mode==='pure'?'pure':''}" id="txt">${body}</div>
    <div class="nav2"><button class="btn" ${i<=0?'disabled':''} id="p2">${i>0?'‹ '+esc(M[ALL[i-1]].t):'已是首篇'}</button>
      <button class="btn" ${i>=ALL.length-1?'disabled':''} id="n2">${i<ALL.length-1?esc(M[ALL[i+1]].t)+' ›':'已是末篇'}</button></div>`;
  document.getElementById('p2').onclick=()=>{if(i>0){cur=ALL[i-1];sel.value=cur;draw();scrollTo(0,0)}};
  document.getElementById('n2').onclick=()=>{if(i<ALL.length-1){cur=ALL[i+1];sel.value=cur;draw();scrollTo(0,0)}};
  const tfb=document.getElementById('tfb');
  if(tfb) tfb.onclick=()=>{
    showFormal=!showFormal;document.body.classList.toggle('hidef',!showFormal);draw();};
  const vdr=document.getElementById('vdr');
  if(vdr) vdr.onclick=e=>{e.stopPropagation();document.getElementById('vmenu').classList.toggle('on');};
  const th=document.getElementById('th');
  if(th) th.onclick=()=>{document.getElementById('hint').classList.toggle('on');};
  const tg=document.getElementById('tg');
  if(tg){tg.onclick=()=>{const dl=document.getElementById('dl');dl.classList.toggle('open');
    if(!dl.dataset.built){dl.dataset.built=1;dl.innerHTML=buildDiff();}
  };}
  function buildDiff(){
    const ps=[...document.getElementById('txt').querySelectorAll('p')];
    let out=[],n=0;
    ps.forEach((el,pi)=>{
      el.querySelectorAll('del.a').forEach(d=>{
        const nx=d.nextElementSibling&&d.nextElementSibling.tagName==='INS'?d.nextElementSibling:null;
        n++;out.push(`<div class="it" data-p="${pi}"><span class="no">${n}</span><span class="a">${esc(d.textContent)}</span>${nx?` → <span class="b">${esc(nx.textContent)}</span>`:' <span style="color:var(--dim)">（夏校本无）</span>'}</div>`);
      });
      el.querySelectorAll('ins.i').forEach(v=>{
        if(v.previousElementSibling&&v.previousElementSibling.tagName==='DEL')return;
        n++;out.push(`<div class="it" data-p="${pi}"><span class="no">${n}</span><span style="color:var(--dim)">（夏校本多）</span> <span class="b">${esc(v.textContent)}</span></div>`);
      });
    });
    return out.join('')||'<div class="it" style="color:var(--dim)">无</div>';
  }
  document.getElementById('dl')?.addEventListener('click',e=>{
    const it=e.target.closest('.it');if(!it)return;
    const ps=document.getElementById('txt').querySelectorAll('p');
    const el=ps[+it.dataset.p];if(!el)return;
    el.scrollIntoView({block:'center',behavior:'smooth'});el.classList.remove('flash');void el.offsetWidth;el.classList.add('flash');
  });
}
draw();

// ---- 差异就地提示 ----
const TIP=document.createElement('div');TIP.id='tip';document.body.appendChild(TIP);
const canHover=matchMedia('(hover:hover) and (pointer:fine)').matches;
let tipPinned=false;
function clip(s,n){s=(s||'').replace(/HT/g,'〔图〕').replace(/[\s\u3000]+/g,'').trim();return s.length>n?s.slice(0,n)+'…':s;}
function tipOf(el){
  if(el.dataset.tip)return el.dataset.tip;
  if(el.classList.contains('kt'))return '电子本原有图像字占位符（KT），未臆补';
  const tag=el.tagName,txt=clip(el.textContent,26);
  const pv=el.previousElementSibling,nx=el.nextElementSibling;
  const formal=el.classList.contains('d')||el.classList.contains('f');
  if(tag==='DEL'){
    if(nx&&nx.tagName==='INS')return (formal?'标点异体：':'')+'电子本「'+txt+'」→ 夏校本「'+clip(nx.textContent,26)+'」';
    return (formal?'标点异体：':'')+'电子本「'+txt+'」，夏校本无此';
  }
  if(tag==='INS'){
    if(pv&&pv.tagName==='DEL')return (formal?'标点异体：':'')+'电子本「'+clip(pv.textContent,26)+'」→ 夏校本「'+txt+'」';
    return '夏校本多出「'+txt+'」';
  }
  return '';
}
function showTip(el,x,y){
  const t=tipOf(el);if(!t)return;
  TIP.textContent=t;
  const r=el.getBoundingClientRect();
  TIP.classList.add('on');
  const tw=TIP.offsetWidth,th=TIP.offsetHeight;
  let left=Math.min(Math.max(8,x-tw/2),innerWidth-tw-8);
  let top=y-th-12;
  if(top<8)top=(r.bottom||y)+16;
  TIP.style.left=left+'px';TIP.style.top=top+'px';
}
function hideTip(){TIP.classList.remove('on');tipPinned=false;}
if(canHover){
  document.addEventListener('mouseover',e=>{
    const el=e.target.closest('del,ins,.kt');if(el)showTip(el,e.clientX,e.clientY);
  });
  document.addEventListener('mousemove',e=>{
    if(!TIP.classList.contains('on'))return;
    const el=e.target.closest('del,ins,.kt');
    if(el)showTip(el,e.clientX,e.clientY);else TIP.classList.remove('on');
  });
  document.addEventListener('mouseout',e=>{
    if(e.target.closest('del,ins,.kt'))TIP.classList.remove('on');
  });
}else{
  document.addEventListener('pointerdown',e=>{
    const el=e.target.closest('del,ins,.kt');
    if(el){tipPinned=true;showTip(el,e.clientX,e.clientY);}
    else if(tipPinned)hideTip();
  },true);
}
addEventListener('scroll',()=>{if(!canHover)TIP.classList.remove('on')},{passive:true});
document.addEventListener('click',e=>{
  if(!e.target.closest('.vw'))document.querySelectorAll('.vmenu.on').forEach(x=>x.classList.remove('on'));
});
</script></body></html>"""

if __name__ == "__main__":
    main()
