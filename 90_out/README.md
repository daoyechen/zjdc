# 90_out · 可发布产物（只能由脚本生成）

| 路径 | 内容 | 生成脚本 |
|---|---|---|
| `gujia/index.html` | **三栏对照阅读**：电子本 ／ M01（1997 中国中医药·夏魁周校注）／ 倪海厦《人纪》区间 | `08_tools/build_compare_view.py` |
| `sample/对照样例.html` | 单篇样例：原文＋B1 影印页 | 手工一次性 |
| `sample/结构对照.html` | 卷级结构对照＋卷三、卷六实例 | 手工一次性 |
| `sample/三源篇目对照.html` | v3↔R03 篇级自动匹配 212/292 | 手工一次性 |
| `sample/R03页锚核对.html` | R03 313 条页锚/叶码核对 | 手工一次性 |
| `check/挂接核对.html` | 判语逐条核对（内部对账，不是阅读页） | `08_tools/build_check_view.py` |

重建对照阅读页：

```bash
python3 08_tools/build_compare_view.py \
  --pian 50_data/52_l1_assembly/zhenjiu/02_正文.json \
  --type 50_data/52_l1_assembly/zhenjiu/03_篇型表.csv \
  --m01 50_data/52_l1_assembly/zhenjiu/05_M01文本.json \
  --ranges 50_data/51_notes/nihai/03_章节视频索引.csv \
  --notes 50_data/51_notes/nihai/notes_pian.jsonl \
  --out 90_out/gujia/index.html
```

禁止手改；改样式改脚本。
