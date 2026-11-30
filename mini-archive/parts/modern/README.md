# BMW 时代 MINI 原厂与地区资料

采集日期为 2026-11-25。`records.jsonl` 中的 275 条记录分别描述底盘变体、某版本技术规格、特定年款手册中的尺寸或历史事件。同一款车可以有多条记录。图片、规格文件和手册里的 `filename`、`local_pdf`、`local_evidence` 均相对于本目录。

| 文件或目录 | 内容与来源 |
| --- | --- |
| `records.jsonl` | 182 条原厂适配目录变体、20 份不重复的原厂全球技术规格、45 条美国手册尺寸、14 条爱好者存档技术表读数、3 条 Clubvan 发布资料、11 条原厂历史事件。其中 82 条包含长、宽、高、轴距。每条均带来源。 |
| `uk-fitment-observations.jsonl` | 5 个 MINI UK 零件适配表公开列出的 691 行。保留底盘原名、发动机、生产代码和有提供的日期。原表按零件和市场筛选，适配行的起止日期不能视作全车系的销售年限。原始标示 `LCI`、`BEV`、`One Eco`、`ALL4` 单独保留。 |
| `specifications/`、`press-specification-files.jsonl` | BMW 全球新闻中心 11 篇规格公告所附的 24 条下载链接，按文件散列得到 20 份 PDF。规格生效日期为 2023 至 2025 年。PDF 完整保留门座数、驱动、重量、动力、电池、性能等原始字段。[BMW 规格资料](https://newsroom.bmwgroup.com/global/?h=1&t=technical+data) |
| `us-owner-manual-index.jsonl` | MINI USA 页面原样列出的 2002–2025 年款手册，共 170 个入口、125 个不同 PDF 链接。不同年款也可能指向同一 PDF，年份以此入口的原标签为准。[MINI USA 历年车主手册](https://www.miniusa.com/owners/tools-support/legacy-owner-manuals.html) |
| `owner-manuals/`、`local-owner-manuals.jsonl` | 完整保存用于手册尺寸取证的 15 本原厂 PDF。记录指定的页码从 PDF 第 1 页起算，可能与印刷页码不同。2005 款双门/敞篷的尺寸来自图上标注。2013 美国 Clubman 手册把含后视镜和不含后视镜的宽度均写作 1913 mm，三条记录均保留该原值并标明异常。 |
| `press-images/`、`press-images.jsonl` | BMW 周年画廊的 495 个媒体条目都有原始图注、发布页、资产页、展示图与原图链接。464 张车辆、设计及相关历史场景的 JPEG 保存在本地，采用站方展示尺寸，原尺寸可用 `original_url` 定位。另有 31 张以生产工艺或人员为主题的背景资料仅留链接。部分图注仅指车系或多人活动，查阅时应以原图注为准。[BMW 周年画廊](https://newsroom.bmwgroup.com/emea/mini-timeline-2001---2026) |
| `mini-timeline-2001-2026.pdf`、`timeline-source.json` | BMW EMEA 公布的英国车型与生产年表原件、原始下载链接与文件散列。 |
| `enthusiast-documents/`、`enthusiast-documents.jsonl` | BMW-Treff 及 MotoringFile 保存的 5 份早期技术表，分别给出原下载地址、存储路径和 SHA-256。 |
| `german-price-brochure-index.jsonl` | 德国 Auto-Preislisten-Archiv 的 15 个 MINI 车型分类中，286 条带年份的价目表或销售手册入口。条目保留站方文件标题和落地页，部分下载需在资料页另行操作。[德国历史价目表目录](https://www.auto-preisliste.de/auto-preislisten-archiv/52-mini) |

## 荷兰登记尺寸补充

`netherlands-registration/passenger.csv` 来自荷兰 RDW 公开登记数据。查询选择品牌精确等于 MINI、车辆类型为乘用车、首次获准上路时间从 2001-01-01 起的记录，按登记商品名、型式、变体、版本、认证编号、车身、车门数、排量和四项尺寸分组。10,508 个登记组合涉及 158,192 辆；其中 4,364 组同时记录了非零长、宽、高。`commercial.csv` 将车辆类型改为商用车，得到 10 组、15 辆，其中 2 组具备完整非零三围。两份 CSV 的分组车辆数之和分别与 RDW 独立计数查询的返回值一致。各条查询的完整 URL、条件、单位、核对值均在 `netherlands-registration/queries.json`。登记源使用 CC0。[RDW 车辆登记数据及许可](https://data.overheid.nl/dataset/11441-open-data-rdw--gekentekende-voertuigen)

四个尺寸列 `lengte`、`breedte`、`hoogte_voertuig`、`wielbasis` 分别为车长、车宽、车高、轴距，单位为厘米；`cilinderinhoud` 单位为立方厘米。保留源表的空值和零；零值没有尺寸意义。`earliest_first_admission` 和 `latest_first_admission` 是该组车辆首次获准上路日期的极值。登记名称存在录入错误、空名称、别名和进口车地区差异，不能从组合数推算独立车型数。品牌与首次上路日期过滤也可能纳入较晚上牌的早年车辆。[RDW 字段手册](https://www.rdw.nl/over-rdw/dienstverlening/open-data/handleidingen)

## 使用边界

车型记录的毫米值取自该条记录明确指定的资料。不同市场、年份、传动、选装和测量口径的结果各自保留。英国适配表覆盖 21 个基础底盘代号，由 R50、R52、R53 到 J01、J05 和 U25；这一目录未覆盖每个国家的每个经销商特别版。历史图片、原厂 PDF 和爱好者保存的文献各自保留原有权利。BMW EMEA 对新闻中心素材标示仅限新闻用途。[BMW EMEA 使用条件](https://newsroom.bmwgroup.com/emea/legal-notice/)
