# 90_out · 可发布产物（只能由脚本生成）

| 路径 | 内容 | 生成脚本 |
|---|---|---|
| `gujia/index.html` | **阅读页（对比版 v0，单版）**：原文为主体，右侧「衍生资料」按章节折叠，倪海厦只到「集＋时间区间」，点开才看判语 | `08_tools/build_read_view.py` |
| `check/挂接核对.html` | 内部核对页：判语逐条查看、按置信/穴锚/歧义筛。**不是阅读页**，仅供对账 | `08_tools/build_check_view.py` |

重建：

```bash
python3 08_tools/build_read_view.py \
  --pian 50_data/52_l1_assembly/zhenjiu/02_正文.json \
  --type 50_data/52_l1_assembly/zhenjiu/03_篇型表.csv \
  --ranges 50_data/51_notes/nihai/03_章节视频索引.csv \
  --notes 50_data/51_notes/nihai/notes_pian.jsonl \
  --out 90_out/gujia/index.html
```

禁止手改；改样式改脚本。
