#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成挂接核对页（单文件 HTML，双击即开）。

只做核对，不是交付站：
  - 左栏 292 篇（按卷分组），点一篇看挂在该篇上的全部判语
  - 右栏判语卡：原文、出处、置信、穴名（可点筛）
  - 搜索覆盖 判语/穴名/篇题；可只看有穴锚、只看歧义
输出：90_out/check/挂接核对.html
"""
import argparse
import csv
import json
import os
import sys


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--catalog", required=True)
    ap.add_argument("--type", required=True)
    ap.add_argument("--notes", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    cat = list(csv.DictReader(open(a.catalog, encoding="utf-8-sig")))
    typ = {r["篇号"]: r for r in csv.DictReader(open(a.type, encoding="utf-8-sig"))}
    notes = [json.loads(l) for l in open(a.notes, encoding="utf-8")]

    pian = []
    for r in cat:
        pian.append(
            {
                "id": r["篇号"],
                "j": r["卷"],
                "t": r["篇题"],
                "ty": typ.get(r["篇号"], {}).get("篇型", ""),
                "u": typ.get(r["篇号"], {}).get("锚单位", ""),
                "n": int(r["字数"] or 0),
            }
        )
    data = []
    for n in notes:
        data.append(
            {
                "q": n["quote"],
                "h": n["h2"],
                "c": n["anchor_confidence"],
                "p": n["pian_ids"],
                "x": [x["name"] for x in n["xue"]],
                "a": 1 if any("ambiguous" in x for x in n["xue"]) else 0,
                "b": n["src"]["bvid"],
                "s": n["src"]["t_hms"],
                "e": n["src"]["ep"],
            }
        )

    payload = {"pian": pian, "notes": data}
    html = TEMPLATE.replace("__DATA__", json.dumps(payload, ensure_ascii=False, separators=(",", ":")))
    html = html.replace("__NP__", str(len(pian))).replace("__NN__", str(len(data)))
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    open(a.out, "w", encoding="utf-8").write(html)
    print(f"写出 {a.out}（{os.path.getsize(a.out)/1024:.0f} KB）")


TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>针灸大成 · 判语挂接核对</title>
<style>
:root{--bg:#faf8f5;--panel:#fff;--line:#e6ded2;--ink:#2a2724;--dim:#7a7268;--accent:#8a6d3b;
--hi:#2e7d5b;--mid:#b7791f;--lo:#b04a3e;--chip:#f1ece4}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:14px/1.6 -apple-system,"PingFang SC","Songti SC",serif}
header{position:sticky;top:0;z-index:5;background:rgba(250,248,245,.97);border-bottom:1px solid var(--line);padding:10px 16px;display:flex;gap:12px;align-items:center;flex-wrap:wrap}
h1{font-size:16px;margin:0;font-weight:600;letter-spacing:.5px}
.stat{color:var(--dim);font-size:12px}
input[type=search]{flex:1;min-width:220px;padding:6px 10px;border:1px solid var(--line);border-radius:6px;background:#fff;font-size:13px}
.btn{border:1px solid var(--line);background:#fff;color:var(--ink);border-radius:14px;padding:3px 10px;font-size:12px;cursor:pointer}
.btn.on{background:var(--accent);color:#fff;border-color:var(--accent)}
main{display:grid;grid-template-columns:300px 1fr;height:calc(100vh - 56px)}
aside{overflow:auto;border-right:1px solid var(--line);padding:8px}
.juan{font-size:12px;color:var(--dim);margin:10px 4px 4px;letter-spacing:1px}
.pian{display:flex;justify-content:space-between;gap:6px;padding:5px 8px;border-radius:6px;cursor:pointer;font-size:13px}
.pian:hover{background:#f3eee5}
.pian.on{background:#efe6d6;font-weight:600}
.pian .cnt{color:var(--dim);font-size:11px}
section{overflow:auto;padding:12px 16px}
.card{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:10px 12px;margin-bottom:8px}
.q{font-size:14px}
.meta{margin-top:6px;display:flex;gap:8px;flex-wrap:wrap;align-items:center;font-size:12px;color:var(--dim)}
.tag{border-radius:10px;padding:0 7px;background:var(--chip);font-size:11px;color:#5f5850}
.tag.h{color:var(--hi)}.tag.m{color:var(--mid)}.tag.l{color:var(--lo)}
.xue{border:1px solid #d9cdb8;background:#fbf6ec;color:#6b5327;border-radius:10px;padding:0 7px;font-size:11px;cursor:pointer}
a{color:var(--accent)}
.empty{color:var(--dim);text-align:center;margin-top:40px}
.count{margin:0 0 8px;color:var(--dim);font-size:12px}
@media(max-width:820px){main{grid-template-columns:1fr;height:auto}aside{max-height:38vh;border-right:0;border-bottom:1px solid var(--line)}}
</style>
</head>
<body>
<header>
  <h1>《针灸大成》判语挂接核对</h1>
  <span class="stat">__NP__ 篇 · __NN__ 条判语</span>
  <input id="q" type="search" placeholder="搜判语 / 穴名 / 篇题…">
  <button class="btn on" data-c="all">全部置信</button>
  <button class="btn" data-c="高">高</button>
  <button class="btn" data-c="中">中</button>
  <button class="btn" data-c="低">低</button>
  <button class="btn" id="onlyx">仅有穴锚</button>
  <button class="btn" id="onlya">仅歧义</button>
</header>
<main>
  <aside id="list"></aside>
  <section>
    <p class="count" id="count"></p>
    <div id="notes"></div>
  </section>
</main>
<script>
const D=__DATA__;
const byPian={};D.notes.forEach((n,i)=>n.p.forEach(p=>{(byPian[p]=byPian[p]||[]).push(i)}));
let cur=null,q='',conf='all',onlyX=false,onlyA=false;
const esc=s=>s.replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]));
function pianList(){
  const box=document.getElementById('list');box.innerHTML='';
  let j='';
  const groups={};
  D.pian.forEach(p=>{(groups[p.j]=groups[p.j]||[]).push(p)});
  for(const [juan,arr] of Object.entries(groups)){
    const h=document.createElement('div');h.className='juan';h.textContent=juan;box.appendChild(h);
    arr.forEach(p=>{
      const n=(byPian[p.id]||[]).length;
      const d=document.createElement('div');d.className='pian'+(cur===p.id?' on':'');
      d.innerHTML=`<span>${esc(p.t)}</span><span class="cnt">${n||''}</span>`;
      d.onclick=()=>{cur=p.id;q='';document.getElementById('q').value='';render()};
      box.appendChild(d);
    });
  }
}
function match(n){
  if(cur&&!n.p.includes(cur))return false;
  if(conf!=='all'&&n.c!==conf)return false;
  if(onlyX&&!n.x.length)return false;
  if(onlyA&&!n.a)return false;
  if(q){const s=(n.q+n.h+n.x.join('')).toLowerCase();if(!s.includes(q))return false}
  return true;
}
function render(){
  pianList();
  const idx=D.notes.map((n,i)=>i).filter(i=>match(D.notes[i]));
  const p=cur?D.pian.find(x=>x.id===cur):null;
  document.getElementById('count').textContent=
    (p?`${p.j} ${p.t}（${p.ty}/${p.u}，${p.n} 字）—— `:'')+`命中 ${idx.length} 条`;
  const box=document.getElementById('notes');box.innerHTML='';
  if(!idx.length){box.innerHTML='<div class="empty">无命中</div>';return}
  idx.slice(0,400).forEach(i=>{
    const n=D.notes[i];
    const cls=n.c==='高'?'h':n.c==='中'?'m':'l';
    const el=document.createElement('div');el.className='card';
    el.innerHTML=`<div class="q">${esc(n.q)}</div>
      <div class="meta">
        <span class="tag ${cls}">${n.c}</span>
        <span class="tag">${esc(n.h)}</span>
        ${n.x.map(x=>`<span class="xue" data-x="${esc(x)}">${esc(x)}</span>`).join('')}
        ${n.a?'<span class="tag l">穴名歧义</span>':''}
        <a href="https://www.bilibili.com/video/${n.b}?t=${hms(n.s)}" target="_blank" rel="noopener">针${String(n.e).padStart(2,'0')} ${n.s} 回放</a>
      </div>`;
    el.querySelectorAll('.xue').forEach(c=>c.onclick=()=>{q=c.dataset.x;document.getElementById('q').value=q;render()});
    box.appendChild(el);
  });
  if(idx.length>400){const d=document.createElement('div');d.className='empty';d.textContent=`仅显示前 400 条（共 ${idx.length}），请缩小范围`;box.appendChild(d)}
}
function hms(t){const[a,b,c]=t.split(':').map(Number);return a*3600+b*60+c}
document.getElementById('q').oninput=e=>{q=e.target.value.trim().toLowerCase();render()};
document.querySelectorAll('[data-c]').forEach(b=>b.onclick=()=>{
  conf=b.dataset.c;document.querySelectorAll('[data-c]').forEach(x=>x.classList.toggle('on',x===b));render()});
document.getElementById('onlyx').onclick=e=>{onlyX=!onlyX;e.target.classList.toggle('on',onlyX);render()};
document.getElementById('onlya').onclick=e=>{onlyA=!onlyA;e.target.classList.toggle('on',onlyA);render()};
render();
</script>
</body>
</html>
"""

if __name__ == "__main__":
    sys.exit(main())
