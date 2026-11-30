# MINI 地区车型与特别版

这部分收录 224 条有来源的车型、地区配置或特别版记录。日本的 Blue Note Tokyo Edition、澳大利亚的 Rallye Monte Carlo、加拿大的 Soho 与 Rallye、法国的 Shoreditch、意大利的 Ray G、南非的 Daredevil，以及台湾的「精工典藏版」均可直接按名字检索。

## 查车型

| 文件 | 内容 |
|---|---|
| records.jsonl | 车型名称、地区、类型、原始来源；已有资料还包括发布日期、限量、动力、车型或尺寸。以 source_url 关联其他清单。 |
| press-sources.jsonl、articles/ | BMW Group 的 67 篇地区与全球新闻，含标题、发布日期和压缩的原始 HTML。 |
| national-sources.jsonl、national/ | 87 处地区产品页、历史 PressClub、手册、发行商或俱乐部来源。其中 13 份保存了原始 HTML 快照。 |
| japan-press-index.jsonl | 日本 MINI 官方新闻档案中的 36 篇特别版公告，逐条标明标题、发布日期、车型公告页与原厂 PDF 链接。 |
| press-source-tables.jsonl | 14 篇新闻中可提取的 HTML 表格，保留原列序、单位、币种和文字。独立的随车技术手册见附件。 |
| press-candidates.jsonl | 从 BMW 的全球、EMEA、亚太与美洲公开网站地图中选出的 3,971 个 MINI 新闻链接。包括活动、赛车与产品报道，供后续按主题核对。各语言地址归于同一条地图记录。 |

## 图片与文档

| 清单 | 实际保存 |
|---|---|
| press-images.jsonl、images/ | 2,980 项相册引用；其中 2,980 项有关联本地照片，共 2,153 个不同图像文件。 |
| press-originals.jsonl、originals/ | 从各相关车型新闻选择一张厂商提供的原始分辨率照片。60 个来源页关联到 53 个不同原图文件。 |
| national-images.jsonl、national/images/ | 来自地区官网、进口商、经销商与车主档案，218 项关联到 218 个不同图像文件。 |
| press-documents.jsonl、press-document-files.jsonl、documents/ | 73 个新闻附件地址，73 项带有本地文件，共 71 份不同二进制文件，含 69 份 PDF、2 份 DOC。 |

每份媒体引用都保留来源页 source_url 和公开资产地址 asset_url。新闻图库的 asset_url 指向原图，gallery_thumbnail_url 与 gallery_view_url 来自网页相册。批量保存的 images/ 为网站公开展示的缩略图，图片裁切与尺寸取决于发布者。跨市场相册会重复使用同一张新闻图片。重复的同名条目经过发布者图片编号核对，以 download_url 记录实际获取的版本，download_source_url 表示该版本出现的页面。originals/ 另存厂商原图。local_path 均相对于此目录，sha256 可用于核验或跨目录查重。

同一篇稿有时介绍多个车型配置，也可能包含活动照、内饰、配件或人物。图片首先对应整篇来源，逐款识图时参考 gallery_caption 和 gallery_description。个别附件用于整批车型。墨西哥的 GP Inspired、1965 Victory 以及 Paul Smith 燃油与电动版，共 4 条车型的长、含后视镜宽、高与轴距均已对应到官方技术表格里的具体行列。

## 范围与口径

- 地区专属版本与全球版本的当地销售资料分别保留。市场写有 newsroom 或 publisher retrospective 的记录表示该地区的编辑或出版背景，不能单凭它判断当地实际出售。类别区分特别版、地区配置、展车与慈善单品；同一总限量分摊给几种配置时，相关字段注明合计范围。
- 型号在同一限量版下有多种明确的车身或动力时可以各占一行。检索名保留原厂基础车型名和版本名；官方新闻和原厂 PDF 保留原文命名。多家市场销售的同名车可能在库中出现多次。
- 部分旧 PressClub 公告的原网址现会跳转到新版 BMW 新闻主页。已从公开索引确认的具体资料保留原发布网址。在文件字段缺失的地方，可使用 source_access 和随附原国别站链接判断资料层级。日本公告页及 PDF 地址均收在日本专表中，网页链接与已成功落盘的附件数量分别统计。
- 经销商、车会或活动执行方自述均通过 source_type 标出。澳大利亚 R50 收藏者档案的部分照片来自历史售车广告，摄影署名以原站给出的信息为准。BMW、MINI、进口商及收藏者图片使用各来源的原有权利声明。
- 采集日期为 2026-11-25（中国标准时间）。
