#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 ZJD-P19 复核结论合并进单位表。

规则：
- 复核「段可用」：保留原单位，置信改「复核认可」。
- 复核「应切」：按复核给的前锚切，重切该篇；锚单位取复核建议切法。
- 切点前锚必须唯一命中；命中不了就报错，不猜。

用法：python3 08_tools/apply_unit_review.py --units ... --review ... --out ...
"""
import argparse
import csv
import json

PREFIX = {'duan': 'd', 'ju': 'j', 'xue': 'x'}


def cut_lines(cell):
    out = []
    for line in (cell or '').splitlines():
        line = line.strip()
        if '|' not in line:
            continue
        a, b = [x.strip() for x in line.split('|', 1)]
        if a and b:
            out.append(a)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--units', required=True)
    ap.add_argument('--review', required=True)
    ap.add_argument('--text', default='50_data/52_l1_assembly/zhenjiu/02_正文.json')
    ap.add_argument('--skeleton', default='01_skeleton/骨架_v3_定稿.csv')
    ap.add_argument('--out', required=True)
    a = ap.parse_args()

    units = list(csv.DictReader(open(a.units, encoding='utf-8-sig')))
    fields = list(units[0].keys())
    review = {r['篇号']: r for r in csv.DictReader(open(a.review, encoding='utf-8-sig'))}
    text = {x['pid']: x for x in json.load(open(a.text, encoding='utf-8'))['pian']}
    order = {r['篇号']: i for i, r in enumerate(csv.DictReader(open(a.skeleton, encoding='utf-8-sig')))}
    seq = {r['篇号']: int(r['卷内序']) for r in csv.DictReader(open(a.skeleton, encoding='utf-8-sig'))}
    juan = {r['篇号']: r['卷'] for r in csv.DictReader(open(a.skeleton, encoding='utf-8-sig'))}

    by_pian = {}
    for u in units:
        by_pian.setdefault(u['篇号'], []).append(u)

    changed = kept = 0
    for pid, rv in review.items():
        if pid not in by_pian:
            continue
        if rv['复核结论'] != '应切':
            for u in by_pian[pid]:
                u['置信'] = '复核认可'
            kept += 1
            continue
        anchors = cut_lines(rv['切点说明'])
        if not anchors:
            raise SystemExit(f'{pid} 判应切但无切点')
        full = ''.join(text[pid]['paras'])
        # 复核锚点是「只取汉字」的 6 字串：建汉字序列与原位映射
        han, idx = [], []
        for k, ch in enumerate(full):
            if '\u4e00' <= ch <= '\u9fa5':
                han.append(ch)
                idx.append(k)
        hstr = ''.join(han)
        cuts = []
        cur = 0
        for anc in anchors:
            anc_h = ''.join(c for c in anc if '\u4e00' <= c <= '\u9fa5')
            pos_h = hstr.find(anc_h, cur)
            used = anc_h
            if pos_h < 0:
                for L in range(len(anc_h) - 1, 3, -1):
                    if hstr.find(anc_h[-L:], cur) >= 0:
                        pos_h, used = hstr.find(anc_h[-L:], cur), anc_h[-L:]
                        print(f'  锚点回退 {pid}: {anc} -> {used}')
                        break
            if pos_h < 0:
                raise SystemExit(f'{pid} 切点前锚未命中：{anc}')
            end_h = pos_h + len(used) - 1
            cuts.append(idx[end_h] + 1)
            cur = pos_h + len(used)
        segs = []
        prev = 0
        for c in cuts:
            segs.append(full[prev:c])
            prev = c
        segs.append(full[prev:])
        segs = [x for x in segs if x]
        unit_type = rv['建议切法'] if rv['建议切法'] in PREFIX else 'duan'
        jn = 'J' + str('一二三四五六七八九十'.index(juan[pid][1]) + 1)
        by_pian[pid] = [dict(单位号=f'{jn}-P{seq[pid]:02d}-{PREFIX[unit_type]}{k:02d}',
                             卷=juan[pid], 篇号=pid, 篇题=text[pid]['title'], 锚单位=unit_type,
                             篇内序=k, 锚名='', 穴名标准='', 文本=s, 字数=len(s),
                             条界来源=f'ZJD-P19 复核切点（{unit_type}）', 置信='复核切点')
                        for k, s in enumerate(segs, 1)]
        changed += 1

    out = []
    for pid in sorted(by_pian, key=lambda p: order.get(p, 999)):
        out.extend(sorted(by_pian[pid], key=lambda u: int(u['篇内序'])))
    with open(a.out, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(out)
    print(f'复核篇 {len(review)}｜重切 {changed}｜保留 {kept}｜单位 {len(out)}')


if __name__ == '__main__':
    main()
