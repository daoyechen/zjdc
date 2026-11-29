# 30_dispatch · 派发

包体与 zip 不入库（`.gitignore`），只留 TASK、底本说明与打包脚本。当前状态见 `00_拆包清单.md`。

``` 
ZJD-EXT-01/  外线取件（已回，见 40_return）
ZJD-VER-01/  书目销号（已回）
ZJD-P01/     目录补录（回传已收）
ZJD-P02/     转录试点（回传已收）
ZJD-P03/     清抄本册2–5取件（已回，验收通过）
ZJD-P08/     民国本目次转录（已回，313条）
ZJD-P09/     民国本下册页锚（可发）
ZJD-P11/     版本身份判定（可发）
ZJD-P12/     十二卷↔十卷映射（可发）
```

重打包：`python3 08_tools/build_pack.py 30_dispatch/ZJD-P09`
