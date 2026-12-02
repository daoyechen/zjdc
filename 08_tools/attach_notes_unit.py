#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把判语挂到单位层（先做卷八经穴 82 穴）。

输入：
  --units   08_单位_全10卷.csv
  --notes   50_data/51_notes/nihai/notes_pian.jsonl
输出：
  --out     04_单位锚_<卷>_<类型>.csv：note_id, unit_id, 穴名, 匹配依据, 置信, 备注

口径见 50_data/51_notes/契约.md §四：
  高＝字面标准名；中＝简写＋经名/手足消歧；低＝简写无消歧或常见词。
"""
import argparse
import csv
import json
import re

# 正文简写 -> 标准名，需上下文消歧的放这里
ALIAS = {'三里': ['手三里', '足三里'], '临泣': ['足临泣'], '通谷': ['足通谷'],
         '窍阴': ['足窍阴'], '阳陵': ['阳陵泉']}
NEG = {'临泣': ['头临泣'], '通谷': ['腹通谷', '肾经'], '阳陵': [], '窍阴': [], '三里': []}
JING_WORDS = {'手阳明': ['手三里'], '足阳明': ['足三里'], '胆': ['足临泣', '足窍阴', '阳陵泉'],
              '膀胱': ['足通谷']}


def load_units(path, juan, utype):
    out = []
    for r in csv.DictReader(open(path, encoding='utf-8-sig')):
        if r['卷'] == juan and r['锚单位'] == utype:
            out.append(r)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--units', default='50_data/52_l1_assembly/zhenjiu/08_单位_全10卷.csv')
    ap.add_argument('--notes', default='50_data/51_notes/nihai/notes_pian.jsonl')
    ap.add_argument('--juan', default='卷八')
    ap.add_argument('--unit-type', default='xue')
    ap.add_argument('--out', required=True)
    a = ap.parse_args()

    units = load_units(a.units, a.juan, a.unit_type)
    by_std = {}
    for u in units:
        std = u['穴名标准'] or u['锚名']
        by_std.setdefault(std, []).append(u)
    alias_to_unit = {}
    for u in units:
        if u['锚名'] != (u['穴名标准'] or u['锚名']):
            alias_to_unit.setdefault(u['锚名'], []).append(u)

    rows = []
    for line in open(a.notes, encoding='utf-8'):
        n = json.loads(line)
        q = n.get('quote', '')
        hits = {}
        for std, us in by_std.items():
            if std and std in q:
                for u in us:
                    hits[u['单位号']] = (u, std, '标准名命中', '高')
        for al, us in alias_to_unit.items():
            if al not in q:
                continue
            if any(x in q for x in NEG.get(al, [])):
                continue
            # 句中已有含该简写的标准名（如「足三里」含「三里」），简写不再另挂
            if any((u2['穴名标准'] or '') in q and al in (u2['穴名标准'] or '')
                   for u2 in units):
                continue
            cand = [u for u in us if u['单位号'] not in hits
                    and (u['穴名标准'] or '') not in q]
            if not cand:
                continue
            ctx = [j for j, names in JING_WORDS.items()
                   if j in q and any(x['穴名标准'] in names for x in cand)]
            if len(cand) == 1:
                u = cand[0]
                hits[u['单位号']] = (u, al, '简写命中（本卷唯一候选）', '中')
            elif ctx:
                want = {n for j in ctx for n in JING_WORDS[j]}
                for u in cand:
                    if u['穴名标准'] in want:
                        hits[u['单位号']] = (u, al, f'简写命中＋经名消歧（{"、".join(ctx)}）', '中')
            else:
                for u in cand:
                    hits[u['单位号']] = (u, al, f'简写未消歧，候选{len(cand)}', '低')
        for uid, (u, name, how, conf) in hits.items():
            rows.append(dict(note_id=n['note_id'], unit_id=uid, 穴名=u['穴名标准'] or name,
                             篇题=u['篇题'], 匹配依据=how, 置信=conf,
                             引文=q[:40], 出处=n['src'].get('url', '')))

    rows.sort(key=lambda r: (r['unit_id'], r['note_id']))
    with open(a.out, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['note_id', 'unit_id', '穴名', '篇题', '匹配依据', '置信', '引文', '出处'])
        w.writeheader()
        w.writerows(rows)
    import collections
    print('挂接对', len(rows), '| 置信', dict(collections.Counter(r['置信'] for r in rows)),
          '| 覆盖穴', len({r['unit_id'] for r in rows}), '/', len(units))


if __name__ == '__main__':
    main()
