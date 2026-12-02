#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把判语挂到全部穴位单位（卷五/六/七/八的 xue 单位）。

比卷八版更严：用判语自带的 (穴名, 经) 与单位的 (标准名, 篇内经) 双匹配，
不靠字面猜同音/简写。篇内经取该篇穴名在穴表里的众数。

用法：python3 08_tools/attach_notes_unit_all.py --out ...
"""
import argparse
import collections
import csv
import json


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--units', default='50_data/52_l1_assembly/zhenjiu/08_单位_全10卷.csv')
    ap.add_argument('--xue', default='50_data/52_l1_assembly/zhenjiu/04_穴表.csv')
    ap.add_argument('--notes', default='50_data/51_notes/nihai/notes_pian.jsonl')
    ap.add_argument('--out', required=True)
    a = ap.parse_args()

    tab = collections.defaultdict(set)
    for r in csv.DictReader(open(a.xue, encoding='utf-8-sig')):
        tab[r['穴名']].add(r['经'])

    units = [x for x in csv.DictReader(open(a.units, encoding='utf-8-sig')) if x['锚单位'] == 'xue']
    by_pian = collections.defaultdict(list)
    for u in units:
        by_pian[u['篇号']].append(u)
    # 篇 → 经（众数）
    pian_jing = {}
    for pid, us in by_pian.items():
        c = collections.Counter()
        for u in us:
            for j in tab.get(u['穴名标准'] or u['锚名'], []):
                c[j] += 1
        pian_jing[pid] = c.most_common(1)[0][0] if c else ''

    # (经, 标准名) → [单位]
    idx = collections.defaultdict(list)
    for u in units:
        j = pian_jing.get(u['篇号'], '')
        idx[(j, u['穴名标准'] or u['锚名'])].append(u)

    # 句/段单位：篇级锚命中 + 单位文本含该穴名 -> 中
    all_names = set(tab)
    text_units = collections.defaultdict(list)
    list_units = set()
    for x in csv.DictReader(open(a.units, encoding='utf-8-sig')):
        if x['锚单位'] == 'xue':
            continue
        # 穴名列表段（如「九穴心包手厥阴，天池、天泉、曲泽…」）不做锚目标
        hitn = sum(1 for nm in all_names if nm and nm in x['文本'])
        if hitn >= 5:
            list_units.add(x['单位号'])
            continue
        text_units[x['篇号']].append(x)
    rows = []
    for line in open(a.notes, encoding='utf-8'):
        n = json.loads(line)
        q = n.get('quote', '')
        names = [(x.get('name'), x.get('jing')) for x in (n.get('xue') or [])]
        if not names:
            continue
        for pid in (n.get('pian_ids') or []):
            for u in text_units.get(pid, []):
                hit = [nm for nm, _ in names if nm and nm in u['文本']]
                if not hit:
                    continue
                # 同一篇内该穴出现在过多单位 -> 太泛，不挂
                same = sum(1 for v in text_units.get(pid, []) if hit[0] in v['文本'])
                if same > 2:
                    continue
                rows.append(dict(note_id=n['note_id'], unit_id=u['单位号'], 穴名=hit[0],
                                 经='', 卷=u['卷'], 篇题=u['篇题'],
                                 匹配依据=f'篇级锚＋单位内穴名命中（{u["锚单位"]}，同篇 {same} 处）', 置信='低',
                                 引文=q[:40], 出处=n['src'].get('url', '')))
    for line in open(a.notes, encoding='utf-8'):
        n = json.loads(line)
        q = n.get('quote', '')
        for x in n.get('xue') or []:
            name, jing = x.get('name'), x.get('jing')
            cands = idx.get((jing, name), [])
            if not cands:
                continue
            for u in cands:
                rows.append(dict(note_id=n['note_id'], unit_id=u['单位号'], 穴名=name,
                                 经=jing, 篇题=u['篇题'], 卷=u['卷'],
                                 匹配依据='穴名＋经双匹配（判语自带 xue 字段）', 置信='高',
                                 引文=q[:40], 出处=n['src'].get('url', '')))
    # 句/段单位已在上方并入 rows
    # 同 (note, unit) 只留一行
    seen, uniq = set(), []
    for r in rows:
        k = (r['note_id'], r['unit_id'])
        if k in seen:
            continue
        seen.add(k)
        uniq.append(r)
    uniq.sort(key=lambda r: (r['卷'], r['unit_id'], r['note_id']))
    with open(a.out, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['note_id', 'unit_id', '穴名', '经', '卷', '篇题', '匹配依据', '置信', '引文', '出处'])
        w.writeheader()
        w.writerows(uniq)
    print('对', len(uniq), '| 卷', dict(collections.Counter(r['卷'] for r in uniq)),
          '| 覆盖单位', len({r['unit_id'] for r in uniq}), '/', len(units))


if __name__ == '__main__':
    main()
