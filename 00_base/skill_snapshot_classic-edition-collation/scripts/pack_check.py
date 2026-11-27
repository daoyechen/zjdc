#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""派发包 / 回传包自检。发包前自己先跑一遍。

用法：
    python3 scripts/pack_check.py <包.zip> [--manifest manifest.json] \
        [--expect 路径1 路径2 ...] [--forbid 路径片段1 路径片段2 ...] \
        [--max-mb 25] [--allow-nonascii]

检查五件事（对应 SKILL 阶段 10「派发包自查」）：
  1. ZIP 完整性（testzip）
  2. 文件名是否全 ASCII（跨系统乱码的主因）
  3. manifest 逐文件 sha256 / bytes 是否与实际一致
  4. 任务书引用的路径是否真在包里（防「漏发脚本」）
  5. 体积是否超上限

退出码：0 全过 / 1 有问题 / 2 用法错误
"""
import sys, os, re, json, zipfile, hashlib, argparse

def sha(b): return hashlib.sha256(b).hexdigest()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("zip")
    ap.add_argument("--manifest", default="manifest.json")
    ap.add_argument("--expect", nargs="*", default=[],
                    help="必须存在的路径（精确或后缀匹配）")
    ap.add_argument("--forbid", nargs="*", default=[],
                    help="不应存在的路径片段，如 db / state/")
    ap.add_argument("--max-mb", type=float, default=25.0)
    ap.add_argument("--allow-nonascii", action="store_true")
    ap.add_argument("--ref-files", nargs="*", default=[],
                    help="在这些文本文件里找反引号路径，检查是否在包内")
    ap.add_argument("--ref-prefix", nargs="*",
                    default=["scripts/", "references/", "templates/", "spec/", "state/"],
                    help="只检查以这些前缀开头的引用（默认排除产出物名，如 00_立项书.md）")
    a = ap.parse_args()

    if not os.path.exists(a.zip):
        print("找不到包:", a.zip); return 2

    errs, warns = [], []
    size = os.path.getsize(a.zip)
    print(f"包        : {a.zip}")
    print(f"字节      : {size} ({size/1048576:.2f} MB)")

    z = zipfile.ZipFile(a.zip)
    bad_crc = z.testzip()
    if bad_crc:
        errs.append(f"CRC 错: {bad_crc}")
    names = [i.filename for i in z.infolist() if not i.is_dir()]
    print(f"条目      : {len(names)}")
    print(f"testzip   : {'OK' if bad_crc is None else 'FAIL'}")

    # 1) ASCII 名
    nonascii = [n for n in names if any(ord(c) > 127 for c in n)]
    if nonascii and not a.allow_nonascii:
        errs.append(f"非 ASCII 文件名 {len(nonascii)} 个，例: {nonascii[:3]}")
    print(f"非ASCII名 : {len(nonascii)}")

    # 2) 体积
    if size > a.max_mb * 1048576:
        errs.append(f"体积 {size/1048576:.2f} MB 超过上限 {a.max_mb} MB")

    # 3) manifest
    mpath = None
    for n in names:
        if n == a.manifest or n.endswith("/" + a.manifest):
            mpath = n; break
    if not mpath:
        warns.append(f"包内无 {a.manifest}，跳过哈希校验")
        print("manifest  : 无")
    else:
        try:
            m = json.loads(z.read(mpath).decode("utf-8"))
        except Exception as e:
            errs.append(f"manifest 解析失败: {e}")
            m = None
        if m:
            ents = m.get("files") or m.get("entries") or []
            if isinstance(ents, dict):
                ents = [{"path": k, **(v if isinstance(v, dict) else {"sha256": v})}
                        for k, v in ents.items()]
            bad, miss = [], []
            for e in ents:
                p = e.get("path")
                if not p: continue
                if p not in names:
                    miss.append(p); continue
                b = z.read(p)
                if e.get("sha256") and sha(b) != e["sha256"]:
                    bad.append(p)
                elif e.get("bytes") is not None and len(b) != e["bytes"]:
                    bad.append(p)
            print(f"manifest  : {len(ents)} 条 | 缺 {len(miss)} | 哈希/字节不符 {len(bad)}")
            if miss: errs.append(f"manifest 登记但不在包内: {miss[:5]}")
            if bad:  errs.append(f"manifest 哈希/字节不符: {bad[:5]}")
            listed = {e.get("path") for e in ents if e.get("path")}
            extra = [n for n in names if n not in listed and n != mpath]
            if extra:
                warns.append(f"包内有 {len(extra)} 个文件未登记: {extra[:5]}")

    # 4) 必须存在
    for pat in a.expect:
        hit = [n for n in names if n == pat or n.endswith("/" + pat) or pat in n]
        if not hit:
            errs.append(f"缺少必需文件: {pat}")
        else:
            print(f"expect    : {pat} -> {hit[0]}")

    # 5) 禁止出现
    for pat in a.forbid:
        hit = [n for n in names if pat in n]
        if hit:
            errs.append(f"出现禁止内容 '{pat}': {hit[:3]}")

    # 6) 任务书引用路径
    for rf in a.ref_files:
        if not os.path.exists(rf):
            warns.append(f"参考文件不存在: {rf}"); continue
        txt = open(rf, encoding="utf-8", errors="replace").read()
        refs = set(re.findall(r"`([A-Za-z0-9_./\-\u4e00-\u9fff]+\.(?:py|sh|mjs|js|json|csv|tsv|md|sql|db))`", txt))
        # 只看「包内资源」类引用；产出物名（00_立项书.md 之类）不在包里是正常的
        refs = {r for r in refs if any(r.startswith(pf) or (pf.rstrip("/") + "/") in r
                                       for pf in a.ref_prefix)}
        missing = [r for r in sorted(refs)
                   if not any(n == r or n.endswith("/" + r) or r in n for n in names)]
        if missing:
            errs.append(f"{os.path.basename(rf)} 引用了包内不存在的路径: {missing[:5]}")
        print(f"refs      : {os.path.basename(rf)} 引用 {len(refs)} 个路径，缺 {len(missing)}")

    print()
    for w in warns: print("  WARN", w)
    for e in errs:  print("  ERR ", e)
    print("RESULT:", "PASS" if not errs else "FAIL")
    return 0 if not errs else 1

if __name__ == "__main__":
    sys.exit(main())
