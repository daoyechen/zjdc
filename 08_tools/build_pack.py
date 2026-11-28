#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把一个派发目录打成 zip：附 manifest（逐文件 sha256）与总量。

用法：python3 08_tools/build_pack.py 30_dispatch/ZJD-P08
产出：<dir>.zip（含 manifest.json）；同名旧 zip 覆盖。
"""
import hashlib, json, os, sys, zipfile

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()

def main():
    d = sys.argv[1].rstrip("/")
    files = []
    for root, _, fs in os.walk(d):
        for fn in fs:
            if fn.endswith(".zip"):
                continue
            p = os.path.join(root, fn)
            files.append((os.path.relpath(p, d), os.path.getsize(p), sha(p)))
    files.sort()
    man = {"pack": os.path.basename(d), "files": [{"path": a, "bytes": b, "sha256": c} for a, b, c in files],
           "total_bytes": sum(b for _, b, _ in files), "count": len(files)}
    zpath = d + ".zip"
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for rel, _, _ in files:
            z.write(os.path.join(d, rel), rel)
        z.writestr("manifest.json", json.dumps(man, ensure_ascii=False, indent=1))
    print(f"{zpath}  {os.path.getsize(zpath)/1024:.0f} KB  {len(files)} 文件")

if __name__ == "__main__":
    main()
