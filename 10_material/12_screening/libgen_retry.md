# 《针灸大成》LibGen 12 条续取报告（r2）

- 执行时间：2026-11-07 01:47–02:05（CST；服务器日志 UTC 2026-11-06 17:51–17:54）
- 结论：**成功 10 条 / 失败 2 条**；成功件总计 **140,127,525 字节**，全部经文件 MD5 实测与 LibGen 著录 md5 **逐一吻合**（match=YES）。
- 入库目录：`~/workspace/zhenjiu_dacheng/downloads/libgen_r2/`，文件名统一为 `<md5>.<扩展名>`。
- 清单：`~/workspace/zhenjiu_dacheng/work_r2/libgen_manifest.csv`（10 行：md5, filename, bytes, sha256, format, pages）。
- 检索工具：盘叔搜书（panshu_soushu）`ebook_hunter.py` 阶段 0。

## 尝试路径总览

1. **脚本 search（成功）**：`ebook_hunter.py search "针灸大成" --limit 30` 约 2 秒返回 12 条，序号与基线（`deliver/03_C_下载链接.md` 备注 1）md5 **一一对应、无增减**（详见下表序号列；`.last_results.json` 已刷新）。
2. **脚本 download（失败，仍是 SSL 握手超时）**：`ebook_hunter.py download 1` 运行约 63 秒后抛错。错误原文（关键行）：
   `urllib.error.URLError: <urlopen error _ssl.c:983: The handshake operation timed out>`，发生在 `libgen_download()` 跟随 `get.php` 跳转时（`TimeoutError: _ssl.c:983: The handshake operation timed out`）。即脚本的 Python urllib 经代理访问 CDN 下载主机时握手超时——与上轮失败同因。
3. **Python 直连逐镜像探测 ads.php（多不可达）**：实测原文——`libgen.li FAIL URLError(TimeoutError('timed out'))`；`libgen.is` 同；`libgen.rs` 同；`libgen.st FAIL URLError(RemoteDisconnected('Remote end closed connection without response'))`；`libgen.gs` 同；`libgen.fun FAIL <HTTPError 404: 'Not Found'>`；`libgen.lc FAIL URLError(SSLEOFError(8, '[SSL: UNEXPECTED_EOF_WHILE_READING] …'))`；`libgen.vg` 超时。
4. **改走 curl（经本机 egress 代理）取件（成功路径）**：curl 对 `libgen.li` 的 `index.php`/`ads.php` 均秒级 200。逐条流程：`ads.php?md5=…` 页面提取 `get.php?md5=…&key=…`（链接来自页面实测，未拼造）→ `curl -L` 跟随 307 跳转至 `cdn*.booksdl.lc/get.php?…` → 下载 → `md5sum` 校验。10 条一次通过（各条 get 的 key 见下表备注列日志，进程日志 summary 已随本报告核对）。
5. **失败 2 条的追加尝试**（见该两条条目）：换 `libgen.vg` 取 ads（成功，key 不同）、换其他镜像 ads、换 CDN 节点序号、library.lol / Anna's Archive 多域名 HEAD——均未取得文件，原因逐项记录于下。

## 逐条结果

| # | 题名（检索著录） | md5 | 形式/著录大小 | 结果 | 字节数 / 页数 / SHA256 |
|---|---|---|---|---|---|
| 1 | 针灸大成 (实用中医古籍丛书)，明·杨继洲，天津科学技术出版社，2006 | `34760671c4405b02fcca5b440abdd7ba` | AZW3 / 14 MB | ✅ 成功，MD5 吻合 | 14,898,305 B；页数著录 0（未著录）；SHA256 `9dca9fa921b525e224d5f8929f0051d109fe77a2cfa4b32b17cbd5d4edfea2e5`；file：Mobipocket E-book, version 8, codepage 65001（AZW3/KF8 容器） |
| 2 | 针灸大成，（明）杨继洲原著，2009 | `4c84f0a079bea1bffc893d7a62d2736e` | PDF / 8 MB | ✅ 成功，MD5 吻合 | 8,197,238 B；228 页（pdfinfo 实测，与著录同）；SHA256 `8f0dff155718b66531e8bfde53cc08a4dd9cefab3584316deab5264435cfaebd`；PDF 1.5 |
| 3 | 针灸大成，姜兴俊，中国中医药出版社，1997 | `82912f9d579fb6d3aa46b880d8c981af` | AZW3 / 11 MB | ✅ 成功，MD5 吻合 | 11,348,461 B；页数著录 0（未著录）；SHA256 `83086e10452e62d46ff9aa70c80827a19554cab730de35a1b4fa407106bd8a3c`；Mobipocket E-book, version 8 |
| 4 | 针灸大成 (实用中医古籍丛书)，2006 | `528f062ab76731cb316e38f15af05d32` | EPUB / 14 MB | ✅ 成功，MD5 吻合 | 14,758,487 B；273 页（LibGen 著录，非实测）；SHA256 `e47bd5c402d50789f698fbec4ccd4daa57b242ff854bbde3bc59162238b3b5ff`；EPUB document |
| 5 | 针灸大成 (实用中医古籍丛书)，2006 | `682d57296dfb5b1fc60032f6af81977f` | EPUB / 12 MB | ✅ 成功，MD5 吻合 | 12,143,663 B；275 页（LibGen 著录，非实测）；SHA256 `507c15508cb5c440081454418a1a41185fe37ea4fd16deb6e282ef705f5acac6`；EPUB document |
| 6 | 针灸大成 (实用中医古籍丛书)，2006 | `04411197ede30e5978696ece1ef86b67` | MOBI / 15 MB | ✅ 成功，MD5 吻合 | 15,227,071 B；页数著录 0（未著录）；SHA256 `ddba7a247f5b942efe323dda093be50bf0a4fa6ea0fc8f12b342bfbe65f7962e`；Mobipocket E-book, version 6 |
| 7 | 姜兴俊本，ISBN 9787800895791，中国中医药出版社，1997 | `2477b67f237511556be5364404a319ec` | EPUB / 10 MB | ❌ 失败：仓库未同步（见下） | 未取得（仅 118 B 错误页，已移出下载目录存证） |
| 8 | 针灸大成·简体书签引导版，hbtmxy 制作，2009 | `f802477085c946df7c3c80a1916bcbb8` | PDF / 3 MB，396 页 | ❌ 失败：仓库未同步（见下） | 未取得（仅 118 B 错误页，已移出下载目录存证） |
| 9 | 针灸大成，杨继洲，2024 | `3432d1103db462f16005930665f09dd7` | PDF / 5 MB | ✅ 成功，MD5 吻合 | 5,012,114 B；569 页（pdfinfo 实测；著录「569 / 569」）；SHA256 `3aff2e49c8b3935f0f8258393d2e3197af8c7c803cf7957a8ccfcac30e0558f4`；PDF 1.3 |
| 10 | 针灸大成（无著者著录） | `fd163bd84eb32a7e126e1ae812a7f24c` | PDF / 37 MB | ✅ 成功，MD5 吻合 | 38,694,978 B；341 页（pdfinfo 实测；著录「341 / 1003」，取 pdfinfo 值）；SHA256 `5f3b3302add9790bb588d9a24a3217813c11b909921ee50bac7c5c496994e553`；PDF 1.7 |
| 11 | 针灸大成，（明）杨继洲编著、夏魁周校注，中国中医药出版社，1997 | `69e362bab4bcdfa3e86d573664355fb4` | PDF / 14 MB | ✅ 成功，MD5 吻合 | 15,083,163 B；522 页（pdfinfo 实测；著录「522 / 506」，取 pdfinfo 值）；SHA256 `4f61ebf604c9be6d454fd5c1b7dafaa28af5b3ac140bc72e2ac4e1226a4ad7d3`；PDF 1.7 |
| 12 | 针灸大成 [明]杨继洲（高清文字版） | `64be7b2ecad32dc286c9c0d3fe6e38b5` | PDF / 5 MB | ✅ 成功，MD5 吻合 | 4,764,045 B；569 页（pdfinfo 实测，与著录同）；SHA256 `7edca09969f4552df525f8d85c81e65d2c6fd768ce1cafed93919ab791e1b29a`；PDF 1.3 |

## 失败 2 条详情（#7、#8，共同模式）

- **首试（libgen.li）**：ads 页正常，`get.php` 307 跳转至 `https://cdn5.booksdl.lc/get.php?…`，该主机返回 HTTP 200 但内容仅 118 字节 ASCII，原文：
  `<h1 style="color:#A00000">Error</h1><p>File not found. The repositories may not be synchronized, try downloading later`
  （两条返回体逐字相同，其 MD5 同为 `858353f9014a84c846d10ea3c08dcfc2`，确证为同一错误页、非书体。错误页存证：`work_r2/libgen_error_2477b67f237511556be5364404a319ec.txt`、`work_r2/libgen_error_f802477085c946df7c3c80a1916bcbb8.txt`，未留在下载目录充当书件。）
- **隔时重试**：约 10 分钟后（02:02 CST）复试，cdn5 仍返回同一错误页。
- **换镜像 libgen.vg（ads 可达）**：#7 得新 key `TNTJG58TJBDRL7EB`、#8 得新 key `7DHYV331284TQYOF`，但 `libgen.vg/get.php` 仍 307 跳回同一 `cdn5.booksdl.lc`，实下仍为同一 118 B 错误页——即各镜像共用同一文件仓库，这两件不在该仓库中。
- **其余镜像 ads 实测**：`libgen.is / .rs / .st / .gs` 均为 `curl: (52) Empty reply from server`；`libgen.lc` 仅回 980 B（无 get 链接）；`libgen.fun` 404（Python 探测）。
- **换 CDN 节点探针（先 HEAD 小请求验证，未下大文件）**：以 .li 的 key 试 `cdn / cdn1 / cdn2 / cdn3 / cdn4 / cdn6.booksdl.lc`——cdn、cdn1、cdn6 为 Empty reply，cdn2、cdn3 为 500 Internal Server Error，cdn4 为 307（key 与节点绑定，替换无效）。结论：不能靠换节点取得。
- **旁路源 HEAD 实测**：`library.lol/main/<md5>`、`annas-archive.org/md5/<md5>`、`libgen.lol` 均 Empty reply；`annas-archive.se` Empty reply；`annas-archive.gl` 回 ddos-guard 302→源站 500；`annas-archive.li` 200 但为域名停放页（原文含 "This domain may be for sale"），非 Anna's Archive 本站。均不可用。
- **定性**：非本机网络问题（同批其余 10 条同路径同分钟内成功），是 LibGen 仓库端这两件未同步/缺件，服务器自述 "try downloading later"。建议后续换日再以同一 md5 重试 cdn5 一次即可判定是否补同步。
- **内容覆盖备注（不预判、仅著录事实）**：#7 与已取得的 #3 为同一版本（姜兴俊，中国中医药出版社，1997；#7 题名即该书 ISBN 9787800895791），仅格式不同（#7 EPUB 未得 / #3 AZW3 已得）；#8「简体书签引导版」无对应已得件。

## 页数口径

- PDF：`pdfinfo` 实测页数（#2/#9/#10/#11/#12）。
- EPUB：无分页实测工具，填 LibGen 著录页数（#4=273、#5=275），已在上表注明「著录，非实测」。
- AZW3/MOBI：LibGen 著录页数为 0，即未著录，manifest 中留空。
