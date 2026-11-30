# Mini / MINI 车型档案

采集于 2026 年 11 月 25 日。双击本目录的 [index.html](index.html) 即可查找车型、查看本地图片或阅读原始 PDF。移动档案时请复制整个 `mini-archive` 文件夹，页面所用的图片、脚本和索引均在其中。

<!-- audit-summary-start -->

| 内容 | 数量 | 统计口径 |
| --- | ---: | --- |
| 车型及相关来源记录 | 6,190 | 每条对应一个可定位的来源条目，含配置、地区发行、赛事、衍生车和作品线索。 |
| 不同车型名称写法 | 2,917 | 归并大小写、全半角和空格，不同市场、年款仍可能指向同一辆车。 |
| 带尺寸原文的记录 | 1,845 | 1,788 条可同时给出单一的长、宽、高毫米值，区间另保留。 |
| 本地图片文件 | 14,108 | 按本地路径计，含照片、预览、扫描和工程图。按 SHA-256 计有 13,964 个不同文件内容。 |
| 离线文档 | 293 份 PDF、270 份 TXT | 含车主手册、技术规格、赛车认证、宣传册和来源页文字。 |
| 英国与荷兰登记资料 | 13,283 条 | 两国统计口径见下文。荷兰有 4,366 个组合列有完整长宽高。 |

1,783 条具体记录通过图库配置 ID、原厂附件或来源页图注等证据直接关联图片。另有七个经典世代、21 个现代底盘代号及 Clubvan 各配两张同世代或同底盘照片。

汽车之家目录的 714 个在售或停售配置均已取得能按配置 ID 核对的本地图片，共 2,603 条配图记录。[汽车之家逐配置核对表](parts/china-gallery/gallery-checks.jsonl) · [完整统计](data/summary.json) · [逐文件校验](data/verification.json)
<!-- audit-summary-end -->

## 从哪里查

| 想查的内容 | 入口 | 如何阅读 |
| --- | --- | --- |
| 先认世代和车型 | [车系导航](data/families.csv) · [车系代表照片](data/family_media.csv) | 从经典 Mini 的七个 Mark 世代、BMW Group Classic 的 52 张车型卡，以及现代 MINI 的 21 个基础底盘代号与 Clubvan 进入。同世代或同底盘的代表照片附 Wikimedia 原分类，可与具体配置的原厂配图区分。 |
| 一行查一个名称 | [车型名称索引](data/names.csv) | 归集来源车型名称，只合并大小写、全半角和空格差异。每个名称附全部原始记录 ID、市场、年份与关联代号。一个拼写可以对应多个世代，地区别名可能分别占行；社交作品标题单独保存在车型记录中。 |
| 某车在某地叫什么、何时销售 | [车型记录](data/models.csv) | 用名称、市场、年份与资料组筛选。中文、日文和英文尽量保留发布者用名。原厂发布、年款配置、赛事、第三方衍生车和社交作品可分别筛选。 |
| 直接阅读本地文字 | [原始文字索引](data/texts.csv) | 打开索引中的本地 TXT，或在车型详情中点击「离线来源文字」。文字来自有本地快照的来源页，记录附原网址、发布者、来源快照路径与散列。 |
| 长、宽、高和轴距 | [尺寸记录](data/dimensions.csv) | 四项均可判读时可直接比较毫米列。部分尺寸、区间、多车身共表和原文注释也保留。 |
| 图片及原始出处 | [图片索引](data/media.csv) · [车型与图片对照](data/model_media.csv) | 每图有本地路径、出处、原站图片或图册页码、权利信息和文件散列。同图见于多个来源时可有多条引用。 |
| 车主手册、技术表、旧宣传册、赛车认证 | [PDF 索引](data/documents.csv) | 直接打开对应的本地原件。个别印刷手册另有单页图片，收在图片库。 |
| 同时查询多张表 | [SQLite 数据库](data/mini.sqlite) | `models` 保留每条资料的整份原始字段。`media`、`model_media`、`documents`、`families` 与登记表保留各自的来源。 |
| 英国和荷兰登记名称 | 离线图鉴的「登记数据」 | 英国数据可看到车型名称、燃料和登记状态。荷兰数据可按商品名、型式、变体、版本、型式认证号或四项尺寸查询。 |

## 资料范围

| 资料组 | 收录范围与原始入口 |
| --- | --- |
| 经典 Mini | 含 Austin、Morris、Riley Elf、Wolseley Hornet、Innocenti、Authi、Rover、Moke、Van、Pick-up、Traveller、Clubman、1275 GT，以及澳洲、南非、智利等地生产版本。原厂车型卡、博物馆藏车、VIN 识别表、FIA 认证与经销宣传册可分开查。[经典库说明](parts/classic/README.md) · [BMW Group Classic](https://www.bmwgroup-classic.com/en/models/mini-classics.html) · [用户提供的 Mini 词条](https://en.wikipedia.org/wiki/Mini) |
| BMW 时代 MINI | 含 Hatch/Hardtop、Convertible/Cabrio、Clubman、Clubvan、Coupé、Roadster、Countryman、Paceman、Aceman 及 John Cooper Works。保留英国零件适配表、全球规格文件、美国手册、原厂年表和维基各代信息框及固定版本。[现代库说明](parts/modern/README.md) · [MINI 全球官网](https://www.mini.com/en_MS/home.html) · [MINI 全球产品家族](https://www.mini.com/en_MS/home/new-family.html) |
| 特别版与区域发售 | MINI 全球特别版年表、MINI USA 历史与 Icon Drops、英国与其他市场的厂方公告、MINI Japan 特别版价格表和海报。日本市场单独区分全球配额、日本配额与具体动力版本产量。[全球特别版年表](https://www.mini.com/en_MS/home/heritage/the-definitive-list-of-mini-special-editions.html) · [美国特别版图册](https://www.miniusa.com/stories/heritage/special-editions.html) · [日本原始资料说明](parts/japan-editions/README.md) · [地区发布记录](parts/regional-releases/records.jsonl) |
| 中国大陆 | MINI 中国官网产品与特别版资料、汽车之家 714 个在售或停售配置 ID、太平洋汽车 440 条配置。汽车之家目录包含展示车，部分尚未上市配置仅有站方计数。图库按配置 ID 对齐外观、座舱、官图等分组，每组保存能匹配的代表图。[中国目录说明](parts/china-history/README.md) · [汽车之家 MINI](https://www.autohome.com.cn/price/bc/brandid_56) · [MINI 中国官网](https://www.minichina.com.cn/home.html) |
| 日本日常销售配置 | CarSensor 的九个现代车系，加 Rover Mini。从 18 个世代目录进一步进入 1,058 个不重复的时期配置页，保存日文配置名、售价、车身尺寸、轴距及页面实际列出的规格。图库中的目录示意照片按世代或改款标注。[MINI 日本目录](https://www.carsensor.net/catalog/mini/) · [Rover Mini 日本目录](https://www.carsensor.net/catalog/rover/mni/) |
| 北美、法国、澳洲政府目录 | 美国 EPA 有 562 条年款动力配置，源表已发布到 2027 年款。加拿大 NRCan 有 484 条年款燃油、电动和插混记录，另存早期 196 条双循环测定原值。法国 ADEME 包含当期能效库与取得的 2015 年档案。澳大利亚 GVG 含 199 条现代配置和 6 条 2002–2003 年旧记录。[美国数据及字段](https://www.fueleconomy.gov/feg/download.shtml) · [加拿大公开数据](https://open.canada.ca/data/en/dataset/98f1a129-f628-4ce4-b24d-6f16bf24dd64) · [法国数据](https://data.ademe.fr/datasets/ademe-car-labelling) · [澳大利亚资料说明](parts/australia-gvg/README.md) |
| 体育赛事、概念车和第三方衍生车 | 区分原厂概念车、一次性展车、数字概念车、赛车、改装、手工车和衍生项目。X-raid 与 FIA 资料给出各自的技术数据，Mini Marcos Owners Club 的分类包含原型车、套件车与实验项目。[FIA 历史数据库](https://historicdb.fia.com/) · [Mini Marcos Owners Club 图库](https://www.minimarcos.org.uk/altpics/index1.html) · [专项来源记录](parts/specialist/records.jsonl) |
| 意大利、韩国与品牌杯赛 | 26 条补录涉及 Innocenti 本地产型和韩国市场发行。另收录 23 项单一品牌赛车或组别配置，可对照经典 Mini Se7en、Miglia、英国 JCW／Trophy、澳洲 R56、意大利与日本系列的原始技术规则。[意韩资料](parts/local-variants/README.md) · [杯赛车资料](parts/cup-racing/README.md) |
| 社区与图片出处 | 搜集了车主俱乐部、MotoringFile、历史宣传册收藏者以及 YouTube、B 站、抖音、微博、X、Instagram、小红书的公开作品或引用。X、YouTube、B 站部分条目有平台返回的作品资料和封面。Instagram 与小红书的部分作品只能从公开引用确认到链接或题名，记录中另标引用方。[平台作品记录](parts/community/records.jsonl) · [Wikimedia 逐文件元数据](parts/images/file_metadata.jsonl) |

## 尺寸与数量的口径

- 一条「车型记录」对应一份来源里的一个条目。一个名称可以出现在多个世代、市场、发动机或年款中。俱乐部自制车、赛事认证与视频标题也有独立资料组，可按需要筛除。
- `source_url` 是提供该条资料的页面，`specific_url` 可指向具体配置。`dimensions_source_url` 是尺寸出处。车型、尺寸、图片与 PDF 主表都有 `source_file` 和 `source_line`，可回到相应 JSONL 的具体行。名称表和配图对照表可通过记录 ID 找到出处。原文引用的上游资料、手册页码、图片摄影者或收藏者等信息见对应来源字段。
- `length_mm`、`width_mm`、`height_mm`、`wheelbase_mm` 是能从原文唯一确定的毫米值。来源明确区分后视镜时，含镜宽保存在 `width_with_mirrors_mm`。来源未说明测量方法时沿用来源的「宽」。范围与多配置合写保存在 `dimensions_as_reported`。源站零值及占位符仅留原始字段。
- 相同车名如有不同值，先核对市场、年款、动力、载重条件与后视镜口径。美国 2012、2013 年款 Clubman 的手册均把含镜和不含镜宽度印为 1913 mm，两个年款的六条记录保留了原值和说明。美国手册共提取 189 条尺寸记录，包括 144 条补录，其中 38 条可打开原厂工程尺寸图。[美国原厂手册尺寸说明](parts/us-manual-dimensions/README.md)
- 荷兰 RDW 的 10,508 个乘用车登记组合与 10 个商用车组合另表保存，其中 4,366 个组合有非零长宽高。登记原始单位为厘米，检索页同时给出毫米值。英国表有 1,450 条大不列颠序列与 1,315 条含北爱尔兰的全国序列，两地理范围重叠。两国登记数据与车型主表分别计数。[荷兰查询及单位](parts/modern/netherlands-registration/queries.json) · [英国来源及时间范围](parts/uk-registration/sources.json)
- 原图、新闻配图、扫描件和图库预览均按实际取得尺寸保存。Wikimedia Commons 共 6,647 张 JPEG，472 张保存为精选大图，6,175 张保存为标准预览。每张均有作者、许可和原图链接，2,532 张还保留了来源栏所列摄影平台或档案机构的链接。厂方新闻照、商业图库、图册、俱乐部和个人照片保留各自权利说明。照片可能展示同车系的多种配置、内饰细节、图示或展会场景，图注与所在来源有助识别。[Commons 图片清单和校验](parts/images/README.md)
- BMW Group Classic 的 52 张原厂车型卡已另存正文、技术栏和所配插图。其插图旁均有厂方的 AI 生成提示，部分版本共用图片；原提示写入图片范围栏。实车照片可从同名车型的馆藏、车主和比赛图中核对。[原厂车型卡清单](parts/classic-cards/cards.jsonl)
- 日本发布资料中，53 份本地文本给出发布者、原始网页或 PDF 网址，以及可核对的车型、价格或配额字段；文字范围及个别待核对的内容随条目标注。[日本公告文字索引](parts/japan-press/texts.jsonl)
- 地区图库保存了发布者提供的图库缩略图，并为 60 个来源页另存全尺寸代表图。两个历史 DOC 原件也随相应公告保存，入口见 [地区附件表](parts/regional-releases/press-document-files.jsonl)。
- 地方经销商自制版本、未数字化旧目录、失效原站和需登录的社交内容仍可能有遗漏。法国 2001–2014 历史文件在本次采集时返回 404，原资源清单与访问状态保存在 [法国来源表](parts/france/sources.json)。覆盖范围以最终盘点和实际来源为准。

## 重建与复核

在 `mini-archive` 目录运行 `python3 tools/build_catalog.py` 可从已保存的资料重建离线索引及 SQLite，不需要联网。完整性检查可运行 `python3 tools/verify_archive.py`，需要 Pillow 与 Poppler 的 `pdfinfo`。机器可读汇总在 [summary.json](data/summary.json)，逐文件与数据库的核验结果在 [verification.json](data/verification.json)，图鉴操作检查在[浏览器核验记录](data/browser-verification.json)。
