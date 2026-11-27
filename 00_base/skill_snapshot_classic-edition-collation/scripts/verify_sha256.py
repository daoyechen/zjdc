#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""流式计算大件 sha256 与字节数；可对照预期值判定。

用法：
    python3 scripts/verify_sha256.py 文件1 [文件2 ...]
    python3 scripts/verify_sha256.py --expect <sha256>[:<bytes>] 文件

为什么要这个脚本：
    1. 影印件动辄数百 MB，一次性 read() 会吃满内存
    2. 限时下载会「假成功」——curl 返回 200 但只下到一半
    3. 验收方必须独立复算，不能复用承接人的清单

退出码：0 全通过 / 1 有不符 / 2 用法错误
"""
import sys, os, hashlib

def sha_file(path, chunk=1 << 20):
    h = hashlib.sha256(); n = 0
    with open(path, "rb") as f:
        for blk in iter(lambda: f.read(chunk), b""):
            h.update(blk); n += len(blk)
    return h.hexdigest(), n

def main():
    args = sys.argv[1:]
    if not args:
        print(__doc__); return 2
    expect = None
    if args[0] == "--expect":
        if len(args) < 3:
            print("--expect 需要 <sha256>[:<bytes>] 和至少一个文件"); return 2
        spec = args[1]
        expect = spec.split(":")
        expect = (expect[0].lower(), int(expect[1]) if len(expect) > 1 and expect[1] else None)
        args = args[2:]

    bad = 0
    for p in args:
        if not os.path.exists(p):
            print(f"未找到: {p}"); bad += 1; continue
        h, n = sha_file(p)
        line = f"{os.path.basename(p)} | 字节 {n} | sha256 {h}"
        if expect:
            ok_sha = (h == expect[0])
            ok_len = (expect[1] is None or n == expect[1])
            line += f" | 预期 {expect[0][:16]}… {expect[1] if expect[1] is not None else ''}".rstrip()
            line += " | " + ("OK" if (ok_sha and ok_len) else
                             ("字节不符" if ok_sha else "sha256 不符"))
            if not (ok_sha and ok_len): bad += 1
        print(line)

    if expect and len(args) > 1:
        print("注意：多个文件时 --expect 只对每个文件用同一预期值，通常只该传一个文件")
    print("RESULT:", "PASS" if not bad else "FAIL")
    return 0 if not bad else 1

if __name__ == "__main__":
    sys.exit(main())
