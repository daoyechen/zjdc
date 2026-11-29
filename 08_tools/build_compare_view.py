#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""三栏对照阅读页：电子本 ／ M01（1997 中国中医药校注本）／ 倪海厦区间。

输入：02_正文.json、03_篇型表.csv、05_M01文本.json、03_章节视频索引.csv、notes_pian.jsonl
输出：90_out/gujia/index.html
"""
import argparse, csv, json, os, sys
from collections import defaultdict


def secs(t):
    h, m, s = (int(x) for x in t.split(":"))
    return h * 3600 + m * 60 + s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pian"); ap.add_argument("--type"); ap.add_argument("--m01")
    ap.add_argument("--ranges"); ap.add_argument("--notes"); ap.add_argument("--out")
    a = ap.parse_args()
    d = json.load(open(a.pian, encoding="utf-8"))
    m01 = json.load(open(a.m01, encoding="utf-8"))["pian"]
    typ = {r["篇号"]: r for r in csv.DictReader(open(a.type, encoding="utf-8-sig"))}
    notes = [json.loads(l) for l in open(a.notes, encoding="utf-8")]
    rg = defaultdict(list)
    for r in csv.DictReader(open(a.ranges, encoding="utf-8-sig")):
        rg[r["篇号"]].append(dict(ep=int(r["集"]), t0=int(r["时间起秒"]), a=r["时间起"], b=r["时间止"], n=int(r["判语数"]), bv=r["BVID"]))
    flat, bykey = [], defaultdict(list)
    for n in notes:
        flat.append(dict(q=n["quote"], s=secs(n["src"]["t_hms"]), t=n["src"]["t_hms"]))
        for pid in n["pian_ids"]:
            bykey[(pid, n["src"]["ep"])].append(len(flat) - 1)
    pian = []
    for p in d["pian"]:
        pid = p["pid"]; mv = m01.get(pid)
        vids = []
        for r in sorted(rg.get(pid, []), key=lambda x: x["ep"]):
            ids = [i for i in bykey.get((pid, r["ep"]), []) if r["t0"] <= flat[i]["s"] <= secs(r["b"])]
            ids.sort(key=lambda i: flat[i]["s"])
            vids.append(dict(ep=r["ep"], bv=r["bv"], a=r["a"], b=r["b"], n=r["n"], t0=r["t0"], ix=ids))
        pian.append(dict(id=pid, j=p["juan"], t=p["title"], ty=typ.get(pid, {}).get("篇型", ""), n=p["char_count"],
                         ps=p["paras"], m=(mv["paras"] if mv else None), ms=(mv["sim"] if mv else 0), v=vids))
    meta = dict(pian=len(pian), m01=sum(1 for x in pian if x["m"]), vids=sum(len(x["v"]) for x in pian), cov=sum(1 for x in pian if x["v"]))
    html = TPL.replace("__DATA__", json.dumps(dict(pian=pian, notes=flat, meta=meta), ensure_ascii=False, separators=(",", ":")))
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    open(a.out, "w", encoding="utf-8").write(html)
    print(f"{a.out} {os.path.getsize(a.out)/1024:.0f} KB；M01 {meta['m01']}/{meta['pian']}，有讲解 {meta['cov']}")


TPL = r"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>针灸大成 · 对照阅读</title><style>
:root{--bg:#f7f4ee;--paper:#fffdf8;--line:#e3dac9;--ink:#26221d;--dim:#7c7365;--accent:#8a6d3b}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.9 -apple-system,"PingFang SC",sans-serif}
header{position:sticky;top:0;z-index:9;background:rgba(247,244,238,.98);border-bottom:1px solid var(--line);padding:8px 16px;display:flex;gap:14px;align-items:baseline;flex-wrap:wrap}
h1{font-size:15px;margin:0;font-weight:600;letter-spacing:.8px}.sub{font-size:12px;color:var(--dim)}
main{display:grid;grid-template-columns:210px minmax(0,1fr) minmax(0,1fr) 300px;align-items:start}
nav{position:sticky;top:48px;max-height:calc(100vh - 48px);overflow:auto;border-right:1px solid var(--line);padding:6px 8px 40px}
.juan{font-size:11px;color:var(--dim);letter-spacing:2px;margin:12px 6px 4px}
.pian{padding:3px 8px;border-radius:5px;cursor:pointer;font-size:12.5px;line-height:1.45;display:flex;justify-content:space-between;gap:6px}
.pian:hover{background:#efeadf}.pian.on{background:#e9dfcc;font-weight:600}.b{color:#2e7d5b;font-size:10px}
.col{background:var(--paper);min-height:calc(100vh - 48px);padding:26px 26px 100px;border-right:1px solid var(--line)}
h2{font-size:20px;margin:0 0 4px;font-family:"Songti SC","STSong",serif;letter-spacing:1px}
.tags{font-size:11px;color:var(--dim);margin-bottom:18px;display:flex;gap:6px;flex-wrap:wrap}
.tags span{border:1px solid var(--line);border-radius:10px;padding:0 7px;background:#fbf7ef}
.txt{font-family:"Songti SC","STSong",serif;font-size:16.5px;line-height:2.02}
.txt p{margin:0 0 .5em;text-indent:2em}
aside{position:sticky;top:48px;max-height:calc(100vh - 48px);overflow:auto;padding:14px 12px 60px}
aside h3{font-size:12px;letter-spacing:1px;color:var(--dim);margin:4px 0 10px;font-weight:600}
.vid{background:#fff;border:1px solid var(--line);border-radius:7px;padding:7px 9px;margin-bottom:7px}
.vid .r{display:flex;justify-content:space-between;gap:6px;align-items:center}
.vid a{color:var(--accent);text-decoration:none;font-size:12.5px;font-weight:600}
.vid .m{color:var(--dim);font-size:11px}
.vid summary{cursor:pointer;color:var(--dim);font-size:11px;margin-top:5px}
.vid .li{font-size:11.5px;line-height:1.5;color:#403a32;padding:3px 0;border-top:1px dashed #eee5d6}
.vid .li a{color:#9a8258;font-weight:400;font-size:10.5px}
.empty{font-size:12px;color:var(--dim);padding:9px;border:1px dashed var(--line);border-radius:6px}
.warn{color:#b04a3e;font-size:11px;margin-top:4px}
@media(max-width:1100px){main{grid-template-columns:1fr}nav,aside{position:static;max-height:none;border:0;border-bottom:1px solid var(--line)}.col{border:0;border-bottom:1px solid var(--line)}}
</style></head><body>
<header><h1>对照阅读</h1><span class="sub" id="sub"></span>
<span class="sub">左：电子本（无版本著录）｜中：M01 中国中医药出版社 1997（夏魁周校注）｜右：倪海厦《人纪》区间</span></header>
<main>
<nav id="nav"></nav>
<div class="col"><h2 id="t1">—</h2><div class="tags" id="g1"></div><div class="txt" id="b1"></div></div>
<div class="col"><h2 id="t2">—</h2><div class="tags" id="g2"></div><div class="txt" id="b2"></div></div>
<aside><h3>倪海厦《人纪·针灸大成》</h3><div id="side"></div></aside>
</main>
<script>
const D=__DATA__;let cur=D.pian[0].id;
const esc=s=>String(s||'').replace(/[&<>]/g,x=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[x]));
document.getElementById('sub').textContent=`${D.meta.pian} 篇 · M01 有文 ${D.meta.m01} 篇 · 讲解 ${D.meta.cov} 篇`;
function nav(){const box=document.getElementById('nav');box.innerHTML='';const g={};D.pian.forEach(p=>{(g[p.j]=g[p.j]||[]).push(p)});
 for(const [j,arr] of Object.entries(g)){const h=document.createElement('div');h.className='juan';h.textContent=j;box.appendChild(h);
  arr.forEach(p=>{const d=document.createElement('div');d.className='pian'+(cur===p.id?' on':'');
   d.innerHTML=`<span>${esc(p.t)}</span>${p.v.length?`<span class="b">▶${p.v.reduce((s,x)=>s+x.n,0)}</span>`:''}`;
   d.onclick=()=>{cur=p.id;render()};box.appendChild(d)})}}
function render(){nav();const p=D.pian.find(x=>x.id===cur);if(!p)return;
 document.getElementById('t1').textContent=p.t;
 document.getElementById('g1').innerHTML=`<span>${p.id}</span><span>${esc(p.ty)}</span><span>${p.n} 字</span><span>电子本</span>`;
 document.getElementById('b1').innerHTML=p.ps.map(x=>`<p>${esc(x)}</p>`).join('')||'<p class="warn">（无正文）</p>';
 document.getElementById('t2').textContent=p.m?p.m.length?p.t:'':p.t;
 document.getElementById('g2').innerHTML=p.m?`<span>M01</span><span>相似度 ${p.ms}</span>`:`<span>M01 无对应</span>`;
 document.getElementById('b2').innerHTML=p.m?(p.m.map(x=>`<p>${esc(x)}</p>`).join('')||'<p class="warn">（本篇 M01 无正文）</p>'):'<p class="warn">本书未收此篇，或篇题差异过大未映射。</p>';
 const s=document.getElementById('side');
 s.innerHTML=p.v.length?p.v.map(v=>`<div class="vid"><div class="r"><a href="https://www.bilibili.com/video/${v.bv}?t=${v.t0}" target="_blank" rel="noopener">针${String(v.ep).padStart(2,'0')} · ${v.a}–${v.b}</a><span class="m">${v.n} 条</span></div>
  <details><summary>展开 ${v.n} 条判语</summary>${v.ix.map(i=>{const x=D.notes[i];return `<div class="li">${esc(x.q)} <a href="https://www.bilibili.com/video/${v.bv}?t=${x.s}" target="_blank" rel="noopener">${x.t}</a></div>`}).join('')}</details></div>`).join(''):'<div class="empty">本版未见对应讲解。</div>';
}
render();
</script></body></html>"""

if __name__ == "__main__":
    sys.exit(main())
