#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""十四经穴表：以标准穴名逐经、按序回查「考正穴法」正文，输出穴表。

为什么不能靠正则猜：电子本把 GB2312 外字符（髎、臑、髃、譩、譆、彧、瘈）整字丢失，
正文出现「瞳子 （一名太阳」这类空位；同时「足三里」写作「三里」、「膈俞」写作「鬲俞」。
故采用：标准穴名 → 生成候选写法（去手足头腹膝耳前缀、去非 GB2312 字、异写映射）
→ 按经内顺序单调定位（穴序＝标准序），命中即记「正文写法」。

输出：50_data/52_l1_assembly/zhenjiu/04_穴表.csv
"""
import argparse
import csv
import json
import re
import sys

# 十四经标准穴名（针灸大成 10 卷本系统；督脉不含印堂，故合计 360）
JING_XUE = {
    "手太阴肺经": "中府 云门 天府 侠白 尺泽 孔最 列缺 经渠 太渊 鱼际 少商",
    "手阳明大肠经": "商阳 二间 三间 合谷 阳溪 偏历 温溜 下廉 上廉 手三里 曲池 肘髎 手五里 臂臑 肩髃 巨骨 天鼎 扶突 禾髎 迎香",
    "足阳明胃经": "承泣 四白 巨髎 地仓 大迎 颊车 下关 头维 人迎 水突 气舍 缺盆 气户 库房 屋翳 膺窗 乳中 乳根 不容 承满 梁门 关门 太乙 滑肉门 天枢 外陵 大巨 水道 归来 气冲 髀关 伏兔 阴市 梁丘 犊鼻 足三里 上巨虚 条口 下巨虚 丰隆 解溪 冲阳 陷谷 内庭 厉兑",
    "足太阴脾经": "隐白 大都 太白 公孙 商丘 三阴交 漏谷 地机 阴陵泉 血海 箕门 冲门 府舍 腹结 大横 腹哀 食窦 天溪 胸乡 周荣 大包",
    "手少阴心经": "极泉 青灵 少海 灵道 通里 阴郄 神门 少府 少冲",
    "手太阳小肠经": "少泽 前谷 后溪 腕骨 阳谷 养老 支正 小海 肩贞 臑俞 天宗 秉风 曲垣 肩外俞 肩中俞 天窗 天容 颧髎 听宫",
    "足太阳膀胱经": "睛明 攒竹 眉冲 曲差 五处 承光 通天 络却 玉枕 天柱 大杼 风门 肺俞 厥阴俞 心俞 督俞 膈俞 肝俞 胆俞 脾俞 胃俞 三焦俞 肾俞 气海俞 大肠俞 关元俞 小肠俞 膀胱俞 中膂俞 白环俞 上髎 次髎 中髎 下髎 会阳 承扶 殷门 浮郄 委阳 委中 附分 魄户 膏肓 神堂 譩譆 膈关 魂门 阳纲 意舍 胃仓 肓门 志室 胞肓 秩边 合阳 承筋 承山 飞扬 跗阳 昆仑 仆参 申脉 金门 京骨 束骨 足通谷 至阴",
    "足少阴肾经": "涌泉 然谷 太溪 大钟 水泉 照海 复溜 交信 筑宾 阴谷 横骨 大赫 气穴 四满 中注 肓俞 商曲 石关 阴都 腹通谷 幽门 步廊 神封 灵墟 神藏 彧中 俞府",
    "手厥阴心包经": "天池 天泉 曲泽 郄门 间使 内关 大陵 劳宫 中冲",
    "手少阳三焦经": "关冲 液门 中渚 阳池 外关 支沟 会宗 三阳络 四渎 天井 清冷渊 消泺 臑会 肩髎 天髎 天牖 翳风 瘈脉 颅息 角孙 耳门 耳和髎 丝竹空",
    "足少阳胆经": "瞳子髎 听会 上关 颔厌 悬颅 悬厘 曲鬓 率谷 天冲 浮白 头窍阴 完骨 本神 阳白 头临泣 目窗 正营 承灵 脑空 风池 肩井 渊腋 辄筋 日月 京门 带脉 五枢 维道 居髎 环跳 风市 中渎 膝阳关 阳陵泉 阳交 外丘 光明 阳辅 悬钟 丘墟 足临泣 地五会 侠溪 足窍阴",
    "足厥阴肝经": "大敦 行间 太冲 中封 蠡沟 中都 膝关 曲泉 阴包 足五里 阴廉 急脉 章门 期门",
    "任脉": "会阴 曲骨 中极 关元 石门 气海 阴交 神阙 水分 下脘 建里 中脘 上脘 巨阙 鸠尾 中庭 膻中 玉堂 紫宫 华盖 璇玑 天突 廉泉 承浆",
    "督脉": "长强 腰俞 阳关 命门 悬枢 脊中 筋缩 至阳 灵台 神道 身柱 陶道 大椎 哑门 风府 脑户 强间 后顶 百会 前顶 囟会 上星 神庭 素髎 水沟 兑端 龈交",
}
# 正文异写（标准名 -> 正文写法）
YIXIE = {"膈俞": "鬲俞", "膈关": "鬲关", "渊腋": "渊液", "跗阳": "附阳", "彧中": "郁中", "阴郄": "阴郤", "浮郄": "浮郤", "郄门": "郤门"}
# 经内顺序定位时的空位写法（电子本丢字，正文只剩前几字）
DROPPED = {"腰俞": "腰", "素髎": "素", "巨髎": "巨", "颧髎": "颧", "居髎": "居", "肘髎": "肘", "禾髎": "禾",
           "上髎": "上髎", "次髎": "次", "中髎": "中髎", "下髎": "下髎", "肩髃": "肩", "臂臑": "臂",
           "臑俞": "臑俞", "臑会": "会", "肩髎": "肩髎", "天髎": "天髎", "耳和髎": "和", "瞳子髎": "瞳子",
           "瘈脉": "脉", "譩譆": "譩", "阴郄": "阴", "郄门": "门", "浮郄": "浮"}
# 已人工核实的正文缺口（2026-11-28 目验）
KNOWN_GAPS = {
    ("足太阳膀胱经", "譩譆"): ("（缺字）", "两字全丢，正文仅存描述（肩膊内廉，侠六椎下…）"),
    ("足厥阴肝经", "急脉"): ("（无此条）", "阴廉与章门之间正文直接相接，无急脉条"),
}


def variants(name: str):
    outs = []
    if name in YIXIE:
        outs.append(YIXIE[name])
    if name in DROPPED:
        outs.append(DROPPED[name])
    outs.append(name)
    if name[0] in "手足头腹膝耳" and len(name) > 2:
        outs.append(name[1:])
    gb = "".join(c for c in name if c.encode("gb2312", "ignore"))
    if gb and gb != name:
        outs.append(gb)
    return list(dict.fromkeys(outs))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pian", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    d = json.load(open(a.pian, encoding="utf-8"))
    kao = [p for p in d["pian"] if p["title"] == "考正穴法"]
    order = list(JING_XUE)
    assert len(kao) == len(order), f"考正穴法 {len(kao)} != 经数 {len(order)}"

    rows, missing = [], []
    for jing, p in zip(order, kao):
        text = "".join(p["paras"])
        pos = 0
        for k, std in enumerate(JING_XUE[jing].split(), 1):
            hit = None
            for v in variants(std):
                if not v:
                    continue
                i = text.find(v, pos)
                if i < 0:
                    i = text.find(v)  # 允许回看（前一条目正文里提到后穴）
                if i >= 0 and (hit is None or i < hit[0]):
                    hit = (i, v)
            if hit is None:
                gap = KNOWN_GAPS.get((jing, std))
                if gap:
                    rows.append([jing, k, std, gap[0], "", p["pid"], gap[1]])
                else:
                    missing.append((jing, std, p["pid"]))
                continue
            pos = hit[0] + len(hit[1])
            als = re.findall(r"一名([\u4e00-\u9fa5]{2,4})", text[pos: pos + 40]) if text[pos: pos + 1] == "（" else []
            for alias in als or [""]:
                rows.append([jing, k, std, hit[1], alias, p["pid"], "正文命中" if hit[1] == std else "正文异写/缺字"])

    with open(a.out, "w", encoding="utf-8-sig", newline="") as f:
        f.write("经,经内序,穴名,正文写法,别名,篇号,校验\n")
        for r in rows:
            f.write(",".join('"' + str(x).replace('"', '""') + '"' for x in r) + "\n")

    print(f"穴表 {len(rows)} 行")
    print("缺:", len(missing))
    for x in missing:
        print("  MISS", x)


if __name__ == "__main__":
    sys.exit(main())
