# 90_out · 可发布产物（只能由脚本生成）

| 路径 | 内容 | 生成脚本 |
|---|---|---|
| `index.html` | **入口页**：两张卡进阅读页与判语核对，页脚列查证样例 | 手写（唯一手写件，改样式直接改本文件） |
| `gujia/index.html` | **对照阅读（单栏，手机可读）**：正文为主体，差异内联；差异处悬停／点按就地显示「电子本「X」→ 夏校本「Y」」；摘要行右侧 ▶ 直开对应讲解 | `08_tools/build_diff_view.py` |
| `check/挂接核对.html` | 判语逐条核对（内部对账，不是阅读页） | `08_tools/build_check_view.py` |
| `sample/*.html` | 过程页：影印样例、结构对照、三源篇目、R03 页锚。**不作为交付**，仅查证用 | 一次性 |

重建阅读页：

```bash
python3 08_tools/build_diff_view.py \
  --pian 50_data/52_l1_assembly/zhenjiu/02_正文.json \
  --type 50_data/52_l1_assembly/zhenjiu/03_篇型表.csv \
  --m01secs 50_data/52_l1_assembly/zhenjiu/05_夏校本节.json \
  --hh 50_data/52_l1_assembly/zhenjiu/07_人卫本索引.json \
  --ranges 50_data/51_notes/nihai/03_章节视频索引.csv \
  --r03 01_skeleton/R03页锚表_v2.csv \
  --classes 01_skeleton/大类对照.csv \
  --out 90_out/gujia/index.html
```

## 形态约定（2026-11-29 定）

- **单栏，不叠栏位。** 对比对象用切换替换，不是并排加栏。
- 差异直接内联在正文：主文有而对校本无 → 红底删除线；对校本多出 → 绿底。
- 标点与异体差异默认隐藏（显示主文原样），顶部开关可开。
- 手机优先：版心 720px、正文 16.5–17.5px、工具条可换行。

禁止手改产物；改样式改脚本。
