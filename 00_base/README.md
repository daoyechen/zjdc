# 00_base · 目录总表与基础层

> 改结构先改这里。历史文档里的旧路径不追改，本文件第五节给新旧映射。

## 一、全项目目录树（2026-11-27 起）

```
AGENTS.md          硬规则（先读这个）
CHANGES.md         进度与已定结论
README.md          项目说明
00_base/           基础层：立项、版本清点、答问、状态账本、技能快照、本文件
01_skeleton/       骨架：v1 十二卷坐标（历史件）＋ v2 十卷坐标（主骨架）
02_engine/         引擎：解析、总装、注入（待建）
03_spec/           规范：编号、字段、记号、反幻觉（待建）
06_rulings/        人工裁定与映射（待建）
07_templates/      任务书与交付格式模板（待建）
08_tools/          可执行脚本
10_material/       物料，本地只留指针                          不入库
├── 11_inbox/      未分类新件，常态为空
├── 12_screening/  筛选记录：哪些留、哪些删（**入库**）
├── 15_catalog/    物料台账：底本登记、缺书清单、谱系图、状态账本（**入库**）
│   └── 判定依据_R03/  R03 亲见取证图
└── 19_nas →       NAS 实体入口（软链，勿当临时目录）
20_process/        未完工任务                                  不入库
30_dispatch/       已发出、未回（ZJD-EXT-01 / P01 / P02 / VER-01）
40_return/         回传与验收
├── 41_return_tmp/           原始回传包                        不入库
└── 49_return_persistence/   验收报告，永久留存（**入库**）
50_data/           整合后的数据（待建）
└── 52_l1_assembly/  L1 总装（各版原文、结构、对齐）
└── 51_notes/        L2 注文（倪海厦判语锚 L1）
90_out/            可发布站点（待建，只能由脚本生成）
.archive/          历史材料，逐件核剩余价值                     不入库
```

## 二、编号规则

顶层 `00~99`，每项一号，不嵌套。`00~09` 基础层平级；`x1` 入口、`x2~x8` 并列、`x9` 出口。不预留空号。
顶层英文名（跨平台、脚本安全），任务子目录用中文。

## 三、入库边界

| 层 | 入库 | 机制 |
|---|---|---|
| `00~09` `50_data` `90_out` | 是 | 正常跟踪 |
| `10_material`（除 `12_screening`、`15_catalog`）`20_process` `30_dispatch` `40_return/41` `.archive` | 否 | `.gitignore` 整层忽略，只放行 README.md |
| `40_return/49_return_persistence` | 是 | 显式放行 |

每个目录都有 README.md，不靠 `.keep` 占位。NAS 上的原始件不入库（体积，且 NAS 才是唯一留存地）。

## 四、物料边界（一句话）

NAS 是唯一留存地，本地只留当前工作集。`19_nas` 是同一批实体的入口，不是第二份副本；删链下文件就是删 NAS 实体。清理只列候选，执行另批。

## 五、旧目录 → 新位置（2026-11-27 重组）

| 旧 | 现 |
|---|---|
| `00_立项书.md` `00_版本清点.md` `00_答问_能否开始对比.md` | `00_base/` |
| `01_规范/skill_snapshot_classic-edition-collation/` | `00_base/` |
| `02_谱系与清单/谱系图.md` `底本登记.csv` `缺书清单.csv` | `10_material/15_catalog/` |
| `02_谱系与清单/ledger.json` | `00_base/ledger.json`（状态账本） |
| `02_谱系与清单/gen_missing_list.py` | `08_tools/` |
| `03_骨架/` | `01_skeleton/` |
| `04_派发/` | `30_dispatch/` |
| `05_回传/*_RETURN/` | `40_return/41_return_tmp/` |
| `05_回传/AUDIT_*.md` | `40_return/49_return_persistence/` |
| `06_数据/原始件/raw_commons/`（13 件） | `19_nas/01_版本底本/`（SHA256 逐件核过） |
| `06_数据/原始件/work/`（108 件渲染件） | `19_nas/_work_derived/`（可由原件重建） |
| `06_数据/原始件/判本_R03_*.png` | `10_material/15_catalog/判定依据_R03/` |
| `muse侯选清单/` | `10_material/12_screening/` |
| `07_交付/`（空） | 删除；输出改 `90_out/` |
| `nas` → NAS 根 | `10_material/19_nas` → NAS 根（同一软链，位置调整） |

## 六、NAS 侧结构

```
针灸大成/
├── 00_导航.md            唯一入口
├── 01_版本底本/          已登记版本实体（CADAL 九册、R03、B1 册1、A1p 残册）
├── 02_现代排印与讲义/    txt 同源 PDF、校释、新编、身份未判扫描件
├── 03_电子文本/          两个全文本 txt ＋ epub
├── 04_配套语料/          nihai-renji-corpus（倪海厦判语库）
├── 05_参考文献/          论文 3 篇
└── _work_derived/        本机渲染件（可重建，清理候选）
```
