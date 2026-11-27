# 《针灸大成》候选 17 条核验包（R2）

- 核验日期：2026-11-07
- 基线：`deliver/zhenjiu_dacheng_versions.csv`（61 条）及 `01_A_明清版本谱系.md`、`02_B_现代版本.md`
- 升「已核」标准（任务口径）：至少两个独立可信源（OPAC／出版社官网／ISBN 系统／Google Books／馆藏目录／期刊正式著录），或一个馆藏 OPAC 原件著录＋可复核标识（ISBN／GPN／NCID／馆藏号）。
- 链接均为 browser.search / browser.open 实测原文，未拼造；个别页 browser.open 被 403 拦下者，已注明「据搜索摘录」。
- 疑似重复一律不合并，只互注。

## 汇总

| 结果 | 条数 | 编号 |
|---|---|---|
| 升已核 | 5 | ZJD-019（弱）、ZJD-035、ZJD-036、ZJD-053（限定）、ZJD-056 |
| 维持候选 | 12 | ZJD-005、007、009、012、013、020、024、025、042、044、045、050 |
| 降存疑 | 0 | — |

---

## ZJD-005 明万历刻清顺治、康熙递修本

- 原可信度：候选
- **建议新可信度：候选（维持）**
- 新增证据原文摘录：
- 「第四十七篇 《针灸大成》考 593 …… 二、版本 594 （一）明万历赵文炳刻本 594 （二）明万历刻清顺治李月桂重修本 594 （三）明万历刻清顺治、康熙递修本 595 （四）清康熙李月桂重刻本 597 （五）清乾隆章廷珪刻本 598」——来源标题：针灸典籍考_黄龙祥2017P759_14274229-详情页 - MedPdf医学；URL：http://www.medpdf.com/DiscuDetail/DiscuDetail/177007（与基线黄龙祥目录同源，本轮复核页码分目）
- 「现存明万历赵文炳刻本，明万历刻清顺治李月桂重修本，明万历刻清顺治、康熙递修本，清康熙李月桂重刻本，清乾隆章廷珪刻本等，1949年后有影印本和排印本出版。」——来源标题：《针灸大成》明 杨继洲撰（360doc）／《针灸大成》全文-国学云学堂；URL：https://www.360doc.cn/article/6711903_1125035804.html ；https://www.guoxue.my/zhenjiudacheng/
- 缺证说明：360doc 与国学云学堂两站逐字同文，显系同一百科条目转载，与黄龙祥目录是否同源亦未明，不计独立第二源；全部来源仅「版本分类名」层面，无任何 OPAC 著录、无藏所、无索书号/馆藏号、无具体实物的册数/存缺信息；与 ZJD-004 是否同一实物不同印次，无版片证据可判。
- CSV 字段修改建议：可信度不变；证据摘录追加「360doc/国学云学堂百科条目同名并列，然两站同文、疑同源转载，不计独立源」；备注补「2026-11-07 复核：仍无 OPAC/藏所/馆藏号，实物指认未立」；其余字段不动。与 ZJD-004 互注保留。

## ZJD-007 清康熙五十七年李月桂校订本（1718）

- 原可信度：候选
- **建议新可信度：候选（维持；存世与番号已获官方清单旁证，距已核只差内阁文库 Digital Archive 原件详情页）**
- 新增证据原文摘录：
- 「针灸大成.10册.著者]杨継洲明].校订者]李月桂清].清康煕19年刊本.内阁文库番号]304-0276」「针灸大成.10册.著者]杨継洲明].校订者]李月桂清].清康煕57年刊本.内阁文库番号]304-0277」——来源标题：5号 - 中華古籍書目表（gjziliao）；URL：http://www.gjziliao.com/home/lists/index.html?tid=5（基线单一源本轮逐字复核）
- 「３０４－０２７６　針灸大成」「３０４－０２７７　針灸大成」——来源标题：20220713.pdf - 国立公文書館（内閣文庫（漢籍）簿冊番号一覧）；URL：https://www.archives.go.jp/news/pdf/20220713.pdf（本轮新增，官方清单，0276/0277 并列各一行）
- 旁证（此为 0276 而非 0277，仅示同系列著录形态）：「Title 針灸大成 / Reference Code ３０４－０２７６ / Person Name 選者:楊継洲（明） / 校訂者:李月桂（清） / Bibliographic Content 刊本（後印）::清康煕:190000: / Extent 10冊 / １０巻」——来源标题：針灸大成 - National Archives of Japan Digital Archive；URL：https://www.digital.archives.go.jp/file/en/1083713（browser.open 返回 403，据搜索摘录）
- 缺证说明：官方簿册清单只载番号与书名，不载年份（康熙57年）、校订者（李月桂）、册数（10册）——三项细节仍仅 gjziliao 转录一源，且 gjziliao 与官方案头同出内阁文库目录系统，独立性打折；未检得 304-0277 在 Digital Archive 的独立详情页；与 ZJD-006 是同版后印还是另刻无据。
- CSV 字段修改建议：可信度不变；证据摘录追加官方清单一条；藏所补注「（番号经国立公文书馆官方清单复核）」；备注补「待查：Digital Archive 中 0277 独立详情页」。与 ZJD-006 互注保留。

## ZJD-009 清乾隆章廷珪重修本·十卷木版本

- 原可信度：候选
- **建议新可信度：候选（维持；馆方正式出版物原件级著录＋NCID＋备品番号双标识，但仍单一文献）**
- 新增证据原文摘录：
- 「2914(206)　鍼灸大成 10巻　章延珪重修; 鄭維綱, 歸天鎔 校讐; 李本修督刊　木版　10　BA59364089　2914(207)」——来源标题：衛生学教室旧蔵中国古医書コレクションについて（九州大学附属図書館研究開発室年報 2019/2020）；URL：https://api.lib.kyushu-u.ac.jp/opac_download_md/4061017/02_p049_koga.pdf（表列：备品番号 2914(207)、NCID BA59364089、木版、10 册；同表上一行为 ZJD-018 石印本「鍼灸大成 12巻 章廷珪重修 石印 6 BA5924354X 2914(104)」，两本分列分明；browser.open 该 PDF 失败，据搜索返回的 PDF 正文摘录）
- 同一文献内人名两写并存：叙述部分（4.2 节）作「（清）章廷珪重修」，目录表作「章延珪重修」。
- 缺证说明：以「BA59364089」等多组词检索 CiNii Books，未返回 CiNii 本体著录页，NCID 未能在 CiNii 实际复核；九州大学展示页只介绍 ZJD-018，不及本条；该著录不载出版年，「清乾隆间？」仍属推定；与 ZJD-008（乾隆二年十二卷本）关系无据。若按宽口径「馆方目录＋NCID」可主张升核，本项目严口径（单一文献不升）下维持候选，待 CiNii 直查命中即可升。
- CSV 字段修改建议：可信度不变；证据摘录具体化为「九州大学附属図書館研究開発室年報 2019/2020 所载衛生学教室旧蔵目録表：备品番号 2914(207)、NCID BA59364089、木版、10 册」；备注补「叙述作廷珪、目録表作延珪，同文献内并存；CiNii 以 NCID 检索未返回本体页，待直查复核」。与 ZJD-008 互注保留。

## ZJD-012 清抄本·六册本

- 原可信度：候选
- **建议新可信度：候选（维持）**
- 新增证据原文摘录：
- 「针灸大成 明）杨继洲撰 清抄本 6册」（基线行，本轮复核）——来源标题：中華古籍書目表（gjziliao 首页）；URL：http://gjziliao.com/
- 「针灸大成(明）杨继洲撰清抄本」（无册数）——来源标题：26.1（gjziliao 子表）；URL：http://www.gjziliao.com/home/lists/index.html?tid=90（本轮新检得，但同站同源，不计独立源；且无「6册」字样，是否同一部未明）
- 缺证说明：两条记录同出 gjziliao 一站（疑同为聚合转录）；至今无藏所、无索书号/普查编号，无任何 OPAC 命中「清抄本 6 册」独立著录；卷数未明。与有藏所、有善本书号 18180 的 ZJD-011 不得并入。
- CSV 字段修改建议：可信度不变；证据摘录追加 gjziliao 另一子表行并注明同源；备注补「2026-11-07 复核：无第二源、无藏所」。与 ZJD-011 互注保留。

## ZJD-013 上海图书馆藏清刻配本

- 原可信度：候选
- **建议新可信度：候选（维持）**
- 新增证据原文摘录：
- 「书名 《針灸大成十卷》 / 作者 楊繼洲[纂] / 版本 此書內有配清刻本 / 分类 子部>醫家類>針灸類>通論類 / 下落 上海圖書館 / 馆藏 上海圖書館 / 说明 本栏目只提供馆藏线索，不代表本站有影印。」——来源标题：国学大师 - 古籍书目《針灸大成十卷》；URL：https://m.guoxuedashi.com/shumu/gj-1548990ng.html（基线源本轮复核，browser.open 失败，据搜索摘录）
- 核查路径旁证：「上海圖書館－古籍書目數據庫 本資料庫收錄上海圖書館收藏的中文古籍書目……共計129660條。」——来源标题：上海圖書館－古籍書目數據庫（蔣經國基金會数据库介绍页）；URL：http://www.cckf.org/zh/sino/00113（仅证明待查路径存在，未取得本条记录）
- 缺证说明：「此書內有配清刻本」至今只有国学大师一站转述，其上游疑为《中国古籍总目》系统，但未回查到总目原文页与总目编号；上海图书馆古籍书目数据库为表单检索型 OPAC，公开搜索引擎未索引其《针灸大成》条目，未取得上图 OPAC 原件著录（索书号、主体版本与配补部分各属何本均未明）；无第二家目录转录此配本信息。
- CSV 字段修改建议：可信度不变；证据摘录补注来源性质「国学大师转述，疑源出《中国古籍总目》系统，未回查到总目原条」；备注补「后续宜站内检索上图古籍数据库取索书号后回填」。

## ZJD-019 民国昌文书局石印本《增补绘图针灸大成》

- 原可信度：候选
- **建议新可信度：已核（弱）——两个独立售书源四项全合；无馆藏源，落库时须在证据摘录注明此点，供主方复裁**
- 新增证据原文摘录：
- 「349 增补绘图针灸大成 十二卷 民国十九年(1930)上海昌文书局石印本」——来源标题：长期出售邮购古旧图书、古籍善本（古泉社区）第 349 条；URL：https://bbs.chcoin.com/show-6390276-2.html（browser.open 并定位到该行；与孔夫子非同一售家，为第二独立源）
- 原源复核：「增补绘图针灸大成（民国石印本） 作者：不详 出版人：上海昌文书局 年代：1930-11 纸张：机器纸 刻印方式：石印 装帧：线装 尺寸：20 × 13.5 × 1.8 cm 册数：6册」——来源：孔夫子旧书网·燧石的书摊；URL：https://shop.kongfz.com/102735/all/0_50_0_0_10_price_asc_0_0/
- 缺证说明：九州大学、上海图书馆、内阁文库等 OPAC 均未检得昌文书局本著录（九州检得者为天宝书局本 ZJD-018）；同题名另有锦章图书局石印本，不得混作昌文本证据；年代仍据售家著录，非版权页核读。
- CSV 字段修改建议：可信度改「已核」；出版年「民国（售家著录作 1930-11）」改「民国十九年（1930）」；卷册页数「未明（6 册）」改「12 卷（6 册）」（古泉作十二卷，与孔夫子 6 册合读，与 ZJD-018 同式）；证据摘录追加古泉第 349 条；备注保留「与 ZJD-018 版片关系未明，不合并」「无馆藏源，两源均为售书源」。

## ZJD-020 民国大中国图书公司印行本

- 原可信度：候选
- **建议新可信度：候选（维持；字段有实质补强）**
- 新增证据原文摘录：
- 「Original file (918 × 1,408 pixels, file size: 18.07 MB, MIME type: application/pdf, 411 pages)」「Publisher 大中國圖書公司[印行者]」「Publication date [1911?-1949?]」「載體形態 191,210頁」——来源标题：File:NLC416-17jh007773-103689 針灸大成.pdf - Wikimedia Commons；URL：https://commons.wikimedia.org/wiki/File:NLC416-17jh007773-103689_%E9%87%9D%E7%81%B8%E5%A4%A7%E6%88%90.pdf（browser.open 返回 403，据搜索摘录；与基线同属国图民国图书备份项目，非独立第二源）
- 甄别性新见（非本条证据，属 ZJD-046 线索）：「33.（清）楊繼洲（著），薛瑜（發行人）.針灸大成[M].臺灣臺北：大中國圖書公司，民國六十一年九月（1972-9）（再版）.」——来源：台湾博硕士论文参考文献（NDLTD）；URL：https://ndltd.ncl.edu.tw/cgi-bin/gs32/gsweb.cgi/login?o=dnclcdr&s=id=%22106NCCU5183006%22.&searchmode=basic（此为台北 1972 再版本，与本条国图藏民国印本非同一实物，不得用以升格）
- 缺证说明：除国图（经 Commons 转录）外无第二独立源；国图 OPAC 原记录未直检得；年份仍未定（[1911?-1949?]）。
- CSV 字段修改建议：可信度不变；卷册页数「未明」改「191,210頁（著录原文照录，疑为分册页数，待判读；影像 PDF 411 页）」；备注追加与 ZJD-046 及台北 1972 再版本（薛瑜发行）的互注。

## ZJD-024 针灸大成（1973年版）

- 原可信度：候选
- **建议新可信度：候选（维持，仍单一售家源）**
- 新增证据原文摘录（同一售家页面，字段较基线时更完整）：
- 「针灸大成 1973年版 书边有水印，总体品相一般 作者：杨继洲 出版社：人民卫生出版社 出版时间：1973 版次：1 印刷时间：1973 印次：1 印数：100千册 装帧：平装 字数：364千字」——来源：孔夫子旧书网·回龙之阁；URL：https://shop.kongfz.com/46158/cat_17/
- 缺证说明：「364 千字」与 ZJD-023（1963 本）孔夫子著录字数全同，支持同版系统；但同页「版次：1／印次：1」若属实则非简单重印，售家字段未经版权页核读，两说并存不预判；以多组词检索豆瓣全部版本页、Google Books、WorldCat 均无 1973 年著录（Google Books 只有 1963 年 427 页本）；无 OPAC、无第二售家。
- CSV 字段修改建议：可信度不变；备注/版次印次补入上引成套字段并注明「均出同一售家页，未经版权页核读」。与 ZJD-023 互注保留，不合并。

## ZJD-025 针灸大成（第2版，1980）

- 原可信度：候选
- **建议新可信度：候选（维持；转引增至至少三见且分属不同文献系统，仍全为转引）**
- 新增证据原文摘录：
- 「(Yang Ji Zhou. Zhen Jiu da cheng [Great Compendium of Acupuncture] Renmin weisheng chubanshe, Beijing, 1980, p. 188). This is a typeset printed edition of this book.」——来源：英文学术论文脚注（Academia.edu 载）；URL：https://www.academia.edu/34687900/What_happened_when_the_pre_modern_Chinese_medicine_body_chart_encountered_the_modern_Western_body_chart
- 「[27] 杨继洲. 针灸大成[M]. 第2版. 北京: 人民卫生出版社, 1980.」「[5] (明)杨继洲. 针灸大成[M]. 第2 版. 北京: 人民卫生出版社, 1980.」——来源：汉斯期刊两见；URL：https://www.hanspub.org/journal/paperinformation?paperid=67630 ；https://pdf.hanspub.org/tcm20241311_492272252.pdf（与基线「两见」可能部分重合）
- 缺证说明：全部证据均为期刊参考文献转引，无 OPAC、无 ISBN、无页数著录，不合升格标准；英文引文只称 1980 年排印本、未言「第 2 版」，与中文引文版次关系未明；不得把 ZJD-023 的 427 页／ISBN 9787117013574 套到 1980 本。
- CSV 字段修改建议：可信度不变；证据摘录追加 Academia.edu 英文引文；备注加「1980 本或即 1963 排印本之第 2 版，引文系统外无书目著录佐证」。与 ZJD-023、ZJD-024 互注保留。

## ZJD-035 针灸大成（收入《针灸名著集成》）

- 原可信度：候选
- **建议新可信度：已核——年份定 1996；升格范围限「集成收录《针灸大成》、黄龙祥主编、华夏出版社、1996 年、《大成》起 p.997」，集成全书 ISBN 与总页数仍未核**
- 新增证据原文摘录（多篇独立期刊正式著录，页码互相咬合）：
- 「[26]杨继洲.针灸大成[M]//黄龙祥.针灸名著集成.北京:华夏出版社, 1996.」——来源标题：中国针灸（CNKI）；URL：https://zgze.cbpt.cnki.net/portal/journal/portal/client/paper/d85214434a54fd77363b381c0aee9dbd
- 「杨继洲．针灸大成[M]∥黄龙祥．针灸名著集成．北京：华夏出版社，1996：997.」——来源：医经/光明穴论文（rs.yiigle.com）；URL：https://rs.yiigle.com/cmaid/901729
- 「[30] 黄龙祥. 针灸名著集成[M]. 北京: 华夏出版社, 1996: 1191.」——来源标题：《针灸内篇》考述；URL：https://www.sciopen.com/article_pdf/10.13703/j.0255-2930.20250210-k0002.pdf（证明全书至少至 1191 页，非总页数）
- 「Huang LX. Zhen jiu ming zhu ji cheng. 1st rev. Beijing: Huaxia chu ban she; 1996, p. 524.」——来源：韩文期刊转引（KoreaScience）；URL：https://koreascience.or.kr/article/JAKO202118248882685.page?_escaped_fragment_=&lang=en
- 缺证说明：1997 说仅见人物介绍页与温州新闻网二手叙述（http://www.tcm360.com/culture/zysj/qwmy-12-81096.html ；https://news.66wz.com/system/2024/06/29/105642093.shtml），无页码级引文，与期刊群证不敌，降为异说备注、原文保留不删；集成全书 ISBN 未经 OPAC 复核（按：另有期刊参考文献在集成相关条目下给出「ISBN: 7-5080-0792-1 / 9787508007922」，归属与准确性未核，不填入 ISBN 字段，仅记于此待核）；全书总页数未核。
- CSV 字段修改建议：可信度改「已核」；出版年改「1996（1997 说为二手叙述异说，见备注）」；ISBN 维持「未核」；卷册页数补「《针灸大成》起 p.997；全书页数未核（引文见至 p.1191）」；证据摘录追加上列期刊四条。

## ZJD-036 针灸大成（中国中医药出版社，2023）

- 原可信度：候选
- **建议新可信度：已核——补页数 485 页，并定丛书为「中医必读经典读本丛书」（基线悬问已解决：是此丛书本）**
- 新增证据原文摘录：
- 「《中医必读经典读本丛书 针灸大成》是由杨继洲,古典医籍编辑部总编著的针灸学、针灸疗法图书，由北京：中国中医药出版社出版」「ISBN 9787513223713」「出版日期 2023-11-01 页数 485」——来源标题：教客网图书页；URL：https://jiaokey.com/download/15378198.pdf（browser.open 核读，第二源）
- 「针灸大成 明杨继洲 撰（中医必读经典读本丛书）中国中医药出版社」——来源：京东新款页；URL：https://www.jd.com/xinkuan/1713fd0d32de8830f7db.html（第三源，无 ISBN，独立补强丛书＋出版社）
- 原源复核：「楊繼洲(明) 中國中醫藥出版社 2023年11月01日 ISBN：9787513223713」——来源标题：針灸大成 - MyBookOne；URL：https://www.mybookone.com.hk/page/detail_w/1941181111863734273/%E9%87%9D%E7%81%B8%E5%A4%A7%E6%88%90/9787513223713.html
- 缺证说明：教客网内容简介与 MyBookOne 全同，两源可能同出出版社元数据流，独立性为部分独立（京东条独立补强）；出版社官网站内检索无结果，未检得 OPAC 著录，此点如实保留；责任者「古典医籍编辑部总」系教客网原文截断，照录待核。
- CSV 字段修改建议：可信度改「已核」；卷册页数「未核」改「485 页」；书名/类型补丛书「中医必读经典读本丛书」，类型改「点校/经典读本（据丛书名）」；责任者补「古典医籍编辑部（总主编，原文截作『古典医籍编辑部总』，照录待核）」；备注与 ZJD-038 关系更新为「同丛书另有《针灸大成白话解（附1光盘）》，系不同书，互注不合并」，与 ZJD-037（ISBN 9787513273633）关系仍未核。

## ZJD-042 针灸大成（四川科学技术出版社，2024）

- 原可信度：候选
- **建议新可信度：候选（维持；仍仅一馆 OPAC，但责任者已补出）**
- 新增证据原文摘录（原 OPAC 页，字段较基线更全）：
- 「Contributors - 姜庆荣,•Jiang, Qingrong, Editor」「Publication - 成都市: 四川科学技术出版社, 2024.•Chengdu Shi: Sichuan ke xue ji shu chu pan she, 2024.」「Book, 2024, Di 1 ban, Available」——来源标题：Zhen jiu da cheng - Richmond Public Library | BiblioCommons；URL：https://yourlibrary.bibliocommons.com/v2/record/S101C1594973（记录号 S101C1594973 为 OPAC 复核标识；browser.open 直读时 Contributors 栏未展开，以 search 摘录为准）
- 缺证说明：以书名＋出版社＋年份、编者名、WorldCat/OCLC 向等多轮检索，除 Richmond 外零命中；无 ISBN、无页数/开本；OPAC 主题标目作「Acupuncture — Early works to 1800」提示按古籍重印著录，但编者姜庆荣为现代作者，本书究竟点校重印还是编著改编，未明。
- CSV 字段修改建议：可信度不变；责任者改「杨继洲著；姜庆荣编（Editor，据 Richmond OPAC）」；类型改「未核（候选：OPAC 主题标目作 Early works to 1800，性质待版权页核）」；备注补 OPAC 记录号 S101C1594973；ISBN、页数维持「未核」，不得推填。

## ZJD-044 校勘注解针灸大成 十卷（黄明堂校勘，台北文光，1988）

- 原可信度：候选
- **建议新可信度：候选（维持，无第二源）**
- 新增证据原文摘录：无新增第二源。多角度检索（精确题名、黄明堂＋文光、索书号「413.91 4623」等）均只回同一源：
- 「|H0003062|s|校勘注解針灸大成 十卷 / (明)楊繼洲著 黃明堂校勘|楊 繼洲 (明) 著|413.91 4623-2|臺北市: 文光, 民77[1988]|」——来源标题：傳統醫學科B（台北医学大学图书馆目录 XLS）；URL：https://library.tmu.edu.tw/Upload/File/Form050105/4/%E5%82%B3%E7%B5%B1%E9%86%AB%E5%AD%B8%E7%A7%91B.xls
- 缺证说明：台湾国家图书馆书目整合查询检索未得可读条目（页面返回 Can not preload，未能核读，不能据此断言无藏）；WorldCat、Google Books、博客来均未检得；无 ISBN（1988 年台湾书常无 ISBN，不构成反证，但无可复核标识补强）。
- CSV 字段修改建议：字段不改；证据摘录后可追加「2026-11-07 复核：多角度检索仍仅台北医学大学一源，未检得第二源，维持候选」。

## ZJD-045 针灸大成（李坤城新编，台北志远书局，1988）

- 原可信度：候选
- **建议新可信度：候选（维持——书系存在获旁证，但旁证年份为 2007，不能为 1988 年背书）**
- 新增证据原文摘录：
- 原源：「|W0013450|v|針灸大成 / (明)楊繼洲原著 李坤城新編|楊, 繼洲|413.91 4623-3|臺北市: 志遠書局, 1988[民77]|」——来源标题：傳統醫學科B（台北医学大学图书馆目录 XLS）；URL：https://library.tmu.edu.tw/Upload/File/Form050105/4/%E5%82%B3%E7%B5%B1%E9%86%AB%E5%AD%B8%E7%A7%91B.xls
- 「▹正版新書◃ 針灸大成 部定中醫師檢覆/特考指定用書 李坤城 志遠書局」「ISBN：9786686090597, 出版社：志遠書局, 作者：李坤城, 裝訂：平裝, 出版日：2007/04/15」「本書共十卷……」——来源标题：志遠書局自营店商品页（经飞比聚合页打开）；URL：https://jycm.fslol.com/product/BA01057/%E3%80%90%E5%BF%97%E9%81%A0%E3%80%91%E2%96%B9%E6%AD%A3%E7%89%88%E6%96%B0%E6%9B%B8%E2%97%83%E9%87%9D%E7%81%B8%E5%A4%A7%E6%88%90%E9%83%A8%E5%AE%9A%E4%B8%AD%E9%86%AB%E5%B8%AB%E6%AA%A2%E8%A6%86%E7%89%B9%E8%80%83%E6%8C%87%E5%AE%9A%E7%94%A8%E6%9B%B8 ；聚合页：https://feebee.com.tw/bid/%E5%BF%97%E9%81%A0%E6%9B%B8%E5%B1%80%20%E4%B8%AD%E9%86%AB/
- 缺证说明：店录为 2007/04/15 印本，疑为 1988 本之重印/后印，不能证明 1988 年；店录 ISBN「9786686090597」单独检索无任何其他著录（且非台湾常见 ISBN 段），不可采入 ISBN 字段，仅照录存疑；1988 年仍仅 TMU 一源。
- CSV 字段修改建议：可信度、出版年不变；ISBN 维持「未核」；备注追加店录一条并注明年份不合、不采其 ISBN。切勿与 ZJD-049（弘扬图书 2023，ISBN 9786269537341）混同。

## ZJD-050 针灸大成（电子书）（台湾风车文化）

- 原可信度：候选
- **建议新可信度：候选（维持，证据略加强）**
- 新增证据原文摘录：
- 原源：「針灸大成 by 楊繼洲 - Books on Google Play / 針灸大成 / 楊繼洲 / 風車文化出版社 / Ebook / 217 / Pages」——URL：https://play.google.com/store/books/details?id=lbjvEAAAQBAJ&rdid=book-lbjvEAAAQBAJ&rdot=1&pcampaignid=books_booksearch_atb
- 「Title 針灸大成 | Author 楊繼洲 | Publisher 風車文化出版社」——来源标题：針灸大成 - 楊繼洲 - Google Books；URL：https://www.google.com.sg/books/edition/_/lbjvEAAAQBAJ?sa=X&ved=2ahUKEwi4to2t8KqXAxXqGVkFHSCsDj4Q7_IDegQIDxAC
- 缺证说明：Google Books 与 Google Play 为同一出版者供稿、同一书籍 ID（lbjvEAAAQBAJ），非两个独立源；两页均无出版日期、无 ISBN；再检亦无第二出版者/馆藏源；217 页是否全本十卷仍未核（预览起始为「針灸方宜始論」，与卷一内文合，不足以判全/节录）。与倪海厦《人紀：針灸大成》风车本（Google Books id=m_JeEQAAQBAJ，207 页）为不同 ID、不同书，已区分。
- CSV 字段修改建议：可信度、年份、ISBN 不变（仍未核）；证据摘录追加 Google Books 同 ID 著录及可复核标识「Google Books ID: lbjvEAAAQBAJ」；备注保留「节录或全本未核」。

## ZJD-053 침구대성（鍼灸大成，悬吐校正本）（韩国行林书院）

- 原可信度：候选
- **建议新可信度：已核（限定）——限定于「行林书院悬吐本实存及 1956 年初版」；1963/1967/1973 各年仍只有论文脚注一源，须在备注写明限定。若主方不接受限定式已核，则维持候选并按下列证据分年标注**
- 新增证据原文摘录：
- 原源：「한의학 서적 전문 출판사인 행림서원에서 1943년 이래 1956, 1963, 1967, 1973년까지 수차례 『침구대성』을 간행했지만 모두 국역이 아닌 현토 교정본이었다.」——来源标题：Korean Journal of Medical History / Lee Byeong-haeng's Taegeuk Acupuncture…；URL：https://www.medhist.or.kr/journal/view.php?number=2512
- 「신정현토 침구대성-양계주 저 이태호 편 1956년초판 행림서원 발행」（新訂懸吐鍼灸大成，楊繼洲著、李泰浩編，1956 年初版，行林書院發行；李泰浩为行林书院创办人，另见 KCI 论文 https://www.kci.go.kr/kciportal/landing/article.kci?arti_id=ART002999883 ）——来源标题：신정현토 침구대성（코베이옥션 Kobay，物号 2610OO2NFSZ）；URL：https://www.kobay.co.kr/kobay/item/itemView.do?itemseq=2610OO2NFSZ（实物拍卖页，独立源，直接证 1956 本并补正式题名与编者）
- 「9. 楊繼洲. 鍼灸大成. 서울: 행림서원. 1975: 75, 159, 190.」——来源标题：05-김성환-Bells Palsy에 대한 침치료와…（KoreaScience PDF）；URL：https://koreascience.kr/article/JAKO201029158647732.pdf（独立学术引文，年份作 1975，与脚注 1973 有出入，照录不并）
- 缺证说明：韩国国立中央图书馆（NLK）检索未取得行林书院这一印本的 OPAC 著录；1963/1967 两年除论文脚注外无第二源；1973 与引文 1975 孰是（抑或 1975 为又一印次）未定，并存待判。
- CSV 字段修改建议：可信度按限定改「已核」；书名补正式题名「（신정현토）침구대성〔新訂懸吐鍼灸大成〕」；责任者由「未核」改「(明)楊繼洲著；이태호(李泰浩)編（据 1956 初版实物页）」；出版年保留「1956 / 1963 / 1967 / 1973」并在备注追加「另有学术引文作 서울: 행림서원. 1975，年份异文并存待判；已核仅及 1956 初版与行林本实存」；证据摘录追加 Kobay 与 KoreaScience 两条。

## ZJD-056 The Golden Needle, and Other Odes of Traditional Acupuncture

- 原可信度：候选
- **建议新可信度：已核——馆藏 OPAC＋Google Books ISBN 双重满足，多源一致**
- 新增证据原文摘录：
- 「The golden needle: and other odes of traditional acupuncture book two of Yang Jizhou's grand compendium (1601) / translated by Richard Bertschinger.」「Publication/Creation: Edinburgh; New York: Churchill Livingstone, 1991.」「Physical description: xviii, 159 pages: illustrations (one colour); 26 cm」「Also known as: Zhen jiu da cheng. Juan 2. English」——来源标题：Wellcome Collection（馆藏 OPAC）；URL：https://wellcomecollection.org/works/zfptjjgw
- 「Publisher | Churchill Livingstone, 1991 | ISBN | 0443043906, 9780443043901 | Length | 159 pages」——来源标题：The Golden Needle（Google Books, id=IJJtQgAACAAJ）；URL：https://www.google.com.sg/books/edition/The_Golden_Needle/IJJtQgAACAAJ?sa=X&ved=2ahUKEwj11drHwKuXAxXLFlkFHfjeGJcQiKUDegQIGBAQ
- 「Publisher, Churchill Livingstone, Publication date, 1991, Language, English, ISBN 10, 0443043906, ISBN 13, 9780443043901, Binding, Hardcover」——来源：AbeBooks 书目页；URL：https://www.abebooks.com/9780443043901/golden-needle-odes-traditional-acupuncture-0443043906/plp（其页内个别卖家作 186 页，与馆藏 xviii, 159 不合，不采 186）
- 旁证：「First published as The Golden Needle and Other Odes of Traditional Acupuncture in 1991 by Churchill Livingstone」——2013 年重印本《The Great Intent》版权页；URL：https://wp-sd.hachette-push.io/wp-content/uploads/2013/05/Bertschinger-the-great-intent-extract-of-2-poems.pdf
- 缺证/纠错说明：任务线索中曾出现的 ISBN「0443045562」经单独及组合检索均无与本书相关的任何命中，全部可信源一致作 0443043906 / 9780443043901，故 0443045562 系误记嫌疑，不得填入；译者正字为 Bertschinger（Google Books 截作「Bertsching」系元数据截断，不采）；「仅译 Book Two」与各源副题合。
- CSV 字段修改建议：可信度改「已核」；ISBN 改「9780443043901（ISBN-10: 0443043906）」；卷册页数改「xviii, 159 页」；出版者补「Churchill Livingstone（Edinburgh; New York）」；证据摘录追加 Wellcome＋Google Books 两条。
