#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""按篇型切最小单位（ju / xue / duan），试点卷一、卷八。

为什么不是「条」：03_spec/注锚模型 已批准「全库无条界，不造条」，
最小单位按篇型取——歌赋按句、经穴按穴、散论按段。本脚本只做这层切分，
不改骨架（骨架只读），单位号沿用方案里的 J{卷}-P{篇}-{d|j|x}{序}。

用法：
  python3 08_tools/split_units.py --juan 卷一 卷八 --out 50_data/.../08_单位_卷一_卷八.csv
"""
import argparse
import csv
import json
import re

SEP = re.compile(r'(?<=[。！？])')
JING_ALIAS = {
    '手厥阴心包络经': '手厥阴心包经',
}


def load_units(path):
    """经 → [(穴名, 正文写法)]，按经内序。"""
    out = {}
    for r in csv.DictReader(open(path, encoding='utf-8-sig')):
        out.setdefault(r['经'], []).append((r['穴名'], r['正文写法'] or r['穴名']))
    return out


def jing_of_title(title):
    t = re.sub(r'^[子丑寅卯辰巳午未申酉戌亥]、', '', title).strip()
    return JING_ALIAS.get(t, t)


XUE_PAT = re.compile(r'([\u4e00-\u9fa5]{2,3})\s+在')


def clean_xue(raw, names):
    """正文常把前一条末字粘进来（七经渠、壮大都、灸复溜），按穴名表回剥。"""
    if raw in names:
        return raw, 0
    if raw[1:] in names:
        return raw[1:], 1
    if raw[:-1] in names:
        return raw[:-1], 0
    return raw, 0


def split_xue(text, names):
    """按穴名在正文中的出现位置切；返回 [(穴名, 文本)]，找不到返回 None。"""
    pos = []
    cur = 0
    for xue, form in names:
        i = text.find(form, cur)
        if i < 0:
            continue
        pos.append((i, xue, form))
        cur = i + len(form)
    if len(pos) < 2:
        return None
    # 单调性检查
    if any(pos[i][0] >= pos[i + 1][0] for i in range(len(pos) - 1)):
        return None
    out = []
    for k, (i, xue, form) in enumerate(pos):
        j = pos[k + 1][0] if k + 1 < len(pos) else len(text)
        out.append((xue, text[i:j].strip()))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--skeleton', default='01_skeleton/骨架_v3_定稿.csv')
    ap.add_argument('--text', default='50_data/52_l1_assembly/zhenjiu/02_正文.json')
    ap.add_argument('--xue', default='50_data/52_l1_assembly/zhenjiu/04_穴表.csv')
    ap.add_argument('--juan', nargs='+', default=['卷一', '卷八'])
    ap.add_argument('--out', required=True)
    a = ap.parse_args()

    sk = {r['篇号']: r for r in csv.DictReader(open(a.skeleton, encoding='utf-8-sig'))}
    txt = {x['pid']: x for x in json.load(open(a.text, encoding='utf-8'))['pian']}
    xue_tab = load_units(a.xue)

    rows = []
    stat = {}
    for pid, meta in txt.items():
        if meta['juan'] not in a.juan:
            continue
        s = sk.get(pid, {})
        unit = s.get('锚单位', 'duan')
        jn = 'J' + str('一二三四五六七八九十'.index(meta['juan'][1]) + 1)
        # 门头：0 字
        if meta['char_count'] == 0:
            stat[unit] = stat.get(unit, 0) + 0
            continue

        if unit == 'xue':
            jing = jing_of_title(meta['title'])
            names = xue_tab.get(jing, [])
            full = ''.join(meta['paras'])
            all_names = {n for v in xue_tab.values() for n, _ in v}
            ms = []
            for m in XUE_PAT.finditer(full):
                nm, skip = clean_xue(m.group(1), all_names)
                ms.append((m.start() + skip, nm))
            got = None
            if len(ms) >= 3 and all(ms[i][0] < ms[i + 1][0] for i in range(len(ms) - 1)):
                got = []
                for k, (pos, nm) in enumerate(ms):
                    end = ms[k + 1][0] if k + 1 < len(ms) else len(full)
                    seg = full[pos:end].strip()
                    if k == len(ms) - 1 and seg.endswith(jing):
                        seg = seg[:-len(jing)].strip()
                    got.append((nm, seg))
            if got:
                for k, (xue, seg) in enumerate(got, 1):
                    rows.append(dict(单位号=f'{jn}-P{meta["seq"]:02d}-x{k:02d}', 卷=meta['juan'],
                                     篇号=pid, 篇题=meta['title'], 锚单位='xue', 篇内序=k,
                                     锚名=xue, 文本=seg, 字数=len(seg),
                                     条界来源='穴名切分（正文「穴名＋在」形式定位，穴名表校验）', 置信='穴名命中'))
                stat['xue'] = stat.get('xue', 0) + len(got)
                continue
            # 退化为段
            for k, seg in enumerate(meta['paras'], 1):
                rows.append(dict(单位号=f'{jn}-P{meta["seq"]:02d}-d{k:02d}', 卷=meta['juan'],
                                 篇号=pid, 篇题=meta['title'], 锚单位='duan', 篇内序=k,
                                 锚名='', 文本=seg, 字数=len(seg),
                                 条界来源='穴名未全命中，退化为电子本自然段', 置信='退化'))
            stat['退化'] = stat.get('退化', 0) + 1
            continue

        if unit == 'ju':
            k = 0
            for para in meta['paras']:
                for seg in [x for x in SEP.split(para) if x.strip()]:
                    k += 1
                    rows.append(dict(单位号=f'{jn}-P{meta["seq"]:02d}-j{k:02d}', 卷=meta['juan'],
                                     篇号=pid, 篇题=meta['title'], 锚单位='ju', 篇内序=k,
                                     锚名='', 文本=seg.strip(), 字数=len(seg.strip()),
                                     条界来源='句读切分（。！？为界）', 置信='句界'))
            stat['ju'] = stat.get('ju', 0) + k
            continue

        for k, seg in enumerate(meta['paras'], 1):
            rows.append(dict(单位号=f'{jn}-P{meta["seq"]:02d}-d{k:02d}', 卷=meta['juan'],
                             篇号=pid, 篇题=meta['title'], 锚单位='duan', 篇内序=k,
                             锚名='', 文本=seg, 字数=len(seg),
                             条界来源='电子本自然段（排印本切分）', 置信='段界'))
        stat['duan'] = stat.get('duan', 0) + len(meta['paras'])

    with open(a.out, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['单位号', '卷', '篇号', '篇题', '锚单位', '篇内序',
                                          '锚名', '文本', '字数', '条界来源', '置信'])
        w.writeheader()
        w.writerows(rows)

    print('单位', len(rows), '｜分项', stat)
    print('总字', sum(r['字数'] for r in rows))


if __name__ == '__main__':
    main()
