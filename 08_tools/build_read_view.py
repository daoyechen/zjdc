#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成《针灸大成》原文阅读页（对比版 v0，单版），右侧「衍生资料」按章节折叠。

形态原则（2026-11-28 用户定）：
  - 主体是原文，不是字幕卡
  - 外部内容只到「章节 → 视频区间」，点开才看逐条判语
  - 区间是实测范围，不是原视频章节标记

输出：90_out/gujia/index.html
"""
import argparse
import csv
import json
import os
import sys
from collections import defaultdict


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pian", required=True, help="02_正文.json")
    ap.add_argument("--type", required=True, help="03_篇型表.csv")
    ap.add_argument("--ranges", required=True, help="03_章节视频索引.csv")
    ap.add_argument("--notes", required=True, help="notes_pian.jsonl")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    d = json.load(open(a.pian, encoding="utf-8"))
    typ = {r["篇号"]: r for r in csv.DictReader(open(a.type, encoding="utf-8-sig"))}
    notes = [json.loads(l) for l in open(a.notes, encoding="utf-8")]

    def secs(t):
        h, m, s = (int(x) for x in t.split(":"))
        return h * 3600 + m * 60 + s

    # 判语按区间归属：篇+集，落在 [t0,t1] 内
    rg = defaultdict(list)
    for r in csv.DictReader(open(a.ranges, encoding="utf-8-sig")):
        rg[r["篇号"]].append(
            {"ep": int(r["集"]), "t0": int(r["时间起秒"]), "a": r["时间起"], "b": r["时间止"], "n": int(r["判语数"]), "bv": r["BVID"]}
        )
    # 判语去重存一份，区间只存索引，避免同一注在多个篇下重复膨胀
    flat, index = [], {}
    for n in notes:
        rec = {"q": n["quote"], "s": secs(n["src"]["t_hms"]), "t": n["src"]["t_hms"],
               "xb": [x["name"] for x in n["xue"]], "ep": n["src"]["ep"], "bv": n["src"]["bvid"]}
        flat.append(rec)
        for pid in n["pian_ids"]:
            index.setdefault((pid, n["src"]["ep"]), []).append(len(flat) - 1)

    pian = []
    for p in d["pian"]:
        pid = p["pid"]
        vids = []
        for r in sorted(rg.get(pid, []), key=lambda x: x["ep"]):
            ids = [i for i in index.get((pid, r["ep"]), []) if r["t0"] <= flat[i]["s"] <= secs(r["b"])]
            ids.sort(key=lambda i: flat[i]["s"])
            vids.append({"ep": r["ep"], "bv": r["bv"], "a": r["a"], "b": r["b"], "n": r["n"], "t0": r["t0"], "ix": ids})
        pian.append(
            {
                "id": pid,
                "j": p["juan"],
                "t": p["title"],
                "ty": typ.get(pid, {}).get("篇型", ""),
                "n": p["char_count"],
                "ps": p["paras"],
                "v": vids,
            }
        )

    cov = sum(1 for p in pian if p["v"])
    payload = {"pian": pian, "notes": flat, "meta": {"pian": len(pian), "vids": sum(len(p["v"]) for p in pian), "covered": cov}}
    html = TEMPLATE.replace("__DATA__", json.dumps(payload, ensure_ascii=False, separators=(",", ":")))
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    open(a.out, "w", encoding="utf-8").write(html)
    print(f"写出 {a.out}（{os.path.getsize(a.out)/1024:.0f} KB）；有衍生资料 {cov}/{len(pian)} 篇")


TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>针灸大成 · 原文（对比版 v0）</title>
<style>
:root{--bg:#f7f4ee;--paper:#fffdf8;--line:#e3dac9;--ink:#26221d;--dim:#7c7365;--accent:#8a6d3b;--hi:#2e7d5b}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.9 -apple-system,"PingFang SC",sans-serif}
header{position:sticky;top:0;z-index:9;background:rgba(247,244,238,.97);border-bottom:1px solid var(--line);padding:9px 18px;display:flex;gap:14px;align-items:baseline;flex-wrap:wrap}
h1{font-size:15px;margin:0;font-weight:600;letter-spacing:.8px}
.sub{font-size:12px;color:var(--dim)}
main{display:grid;grid-template-columns:250px minmax(0,1fr) 330px;align-items:start}
nav{position:sticky;top:49px;max-height:calc(100vh - 49px);overflow:auto;border-right:1px solid var(--line);padding:6px 8px 40px}
.juan{font-size:11px;color:var(--dim);letter-spacing:2px;margin:14px 6px 4px;cursor:pointer}
.juan:hover{color:var(--accent)}
.pian{display:flex;justify-content:space-between;gap:6px;padding:4px 8px;border-radius:5px;cursor:pointer;font-size:13px;line-height:1.5}
.pian:hover{background:#efeadf}
.pian.on{background:#e9dfcc;font-weight:600}
.pian .b{color:var(--hi);font-size:10px}
article{background:var(--paper);min-height:calc(100vh - 49px);padding:34px 46px 120px;border-right:1px solid var(--line)}
h2{font-size:22px;margin:0 0 6px;font-weight:600;letter-spacing:1px;font-family:"Songti SC","STSong",serif}
.tags{font-size:11px;color:var(--dim);margin-bottom:22px;display:flex;gap:8px;flex-wrap:wrap}
.tags span{border:1px solid var(--line);border-radius:10px;padding:0 8px;background:#fbf7ef}
.body{font-family:"Songti SC","STSong",serif;font-size:17px;line-height:2.05;color:#1f1c18}
.body p{margin:0 0 .55em;text-indent:2em}
.body p.note{color:var(--dim);font-size:14px;text-indent:0;margin-bottom:1em}
aside{position:sticky;top:49px;max-height:calc(100vh - 49px);overflow:auto;padding:16px 14px 60px}
aside h3{font-size:12px;letter-spacing:1px;color:var(--dim);margin:4px 0 10px;font-weight:600}
.vid{background:#fff;border:1px solid var(--line);border-radius:7px;padding:8px 10px;margin-bottom:8px}
.vid .r{display:flex;justify-content:space-between;align-items:center;gap:8px}
.vid a{color:var(--accent);text-decoration:none;font-size:13px;font-weight:600}
.vid a:hover{text-decoration:underline}
.vid .m{color:var(--dim);font-size:11px}
.vid summary{cursor:pointer;color:var(--dim);font-size:11px;margin-top:6px;outline:none}
.vid .li{font-size:12px;line-height:1.55;color:#403a32;padding:3px 0;border-top:1px dashed #eee5d6}
.vid .li a{color:#9a8258;font-weight:400;font-size:11px;white-space:nowrap}
.x{color:#6b5327;background:#fbf6ec;border:1px solid #e6d9bf;border-radius:8px;padding:0 4px;font-size:10px;margin-left:4px}
.lic{font-size:10px;color:#a09889;line-height:1.6;margin-top:14px;border-top:1px solid var(--line);padding-top:8px}
.empty{font-size:12px;color:var(--dim);padding:10px;border:1px dashed var(--line);border-radius:6px}
input{flex:1;min-width:180px;padding:5px 9px;border:1px solid var(--line);border-radius:5px;font-size:12px;background:#fff}
@media(max-width:1080px){main{grid-template-columns:1fr}nav,aside{position:static;max-height:none;border:0;border-bottom:1px solid var(--line)}article{padding:20px;border:0}}
</style>
</head>
<body>
<header>
  <h1>《针灸大成》原文</h1>
  <span class="sub" id="sub"></span>
  <span class="sub">对比版 v0：当前仅电子本一版（B1 清抄本、R03 民国本待接入）</span>
  <input id="q" type="search" placeholder="搜篇题…">
</header>
<main>
  <nav id="nav"></nav>
  <article>
    <h2 id="pt">—</h2>
    <div class="tags" id="tg"></div>
    <div class="body" id="bd"></div>
  </article>
  <aside>
    <h3>衍生资料 · 倪海厦《人纪》</h3>
    <div id="side"></div>
    <div class="lic">判语引文出自 nihai-renji-corpus（CC BY-NC-SA 4.0），出处为 B 站公开视频；本页只给时间区间与回放入口，不搬运视频。</div>
  </aside>
</main>
<script>
const D=__DATA__;
let cur=D.pian[0].id,q='';
const esc=s=>s.replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]));
document.getElementById('sub').textContent=`${D.meta.pian} 篇 · ${D.meta.covered} 篇有讲解 · ${D.meta.vids} 个视频区间`;
function nav(){
  const box=document.getElementById('nav');box.innerHTML='';
  const groups={};D.pian.forEach(p=>{(groups[p.j]=groups[p.j]||[]).push(p)});
  for(const [j,arr] of Object.entries(groups)){
    const h=document.createElement('div');h.className='juan';h.textContent=j;h.onclick=()=>{cur=arr[0].id;render()};box.appendChild(h);
    arr.filter(p=>!q||p.t.includes(q)).forEach(p=>{
      const d=document.createElement('div');d.className='pian'+(cur===p.id?' on':'');
      d.innerHTML=`<span>${esc(p.t)}</span>${p.v.length?`<span class="b">▶${p.v.reduce((s,x)=>s+x.n,0)}</span>`:''}`;
      d.onclick=()=>{cur=p.id;render()};box.appendChild(d);
    });
  }
}
function render(){
  nav();
  const p=D.pian.find(x=>x.id===cur);if(!p)return;
  document.getElementById('pt').textContent=p.t;
  document.getElementById('tg').innerHTML=`<span>${p.id}</span><span>${p.ty}</span><span>${p.n} 字</span>`;
  document.getElementById('bd').innerHTML=p.ps.map(x=>`<p>${esc(x)}</p>`).join('')||'<p class="note">（本篇电子本无正文，仅存目。）</p>';
  const s=document.getElementById('side');
  if(!p.v.length){s.innerHTML='<div class="empty">本版未见对应讲解。倪师按经络与专题讲，未逐篇覆盖。</div>';return}
  s.innerHTML=p.v.map(v=>`
    <div class="vid">
      <div class="r">
        <a href="https://www.bilibili.com/video/${v.bv}?t=${v.t0}" target="_blank" rel="noopener">针${String(v.ep).padStart(2,'0')} · ${v.a}–${v.b}</a>
        <span class="m">${v.n} 条</span>
      </div>
      <details><summary>展开 ${v.n} 条判语</summary>
        ${v.ix.map(i=>{const x=D.notes[i];return `<div class="li">${esc(x.q)}${x.xb.map(n=>`<span class="x">${esc(n)}</span>`).join('')} <a href="https://www.bilibili.com/video/${v.bv}?t=${x.s}" target="_blank" rel="noopener">${x.t}</a></div>`}).join('')}
      </details>
    </div>`).join('');
}
document.getElementById('q').oninput=e=>{q=e.target.value.trim();nav()};
render();
</script>
</body>
</html>
"""

if __name__ == "__main__":
    sys.exit(main())
