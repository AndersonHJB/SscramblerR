# 经典 Mini 资料

采集日期为 2026 年 11 月 25 日。主表记录 1959 年至 2000 年的经典 Mini，以及来源明确标记的近亲和衍生车型。数值以来源原单位保存。相同车名可能分别涉及不同型式、底盘编码、年份、国家或来源。

| 文件 | 内容 |
|---|---|
| records.jsonl | 614 条车型证据。包括 52 张 BMW Group Classic 历史车型卡、英国和澳大利亚识别表、出版社选列的型号、特别版、地区宣传册、实物馆藏及赛事认证。46 条含结构化车身尺寸。 |
| related-vehicles.jsonl | 212 条 Mini 衍生车资料线索，包括套件车、改装车、小型制造商和第三方底盘衍生物。 |
| sources.jsonl、sources/ | 文献与页面快照清单，含获取日期、地址和 SHA-256。网页存为 gzip 压缩 HTML。维基百科附历史、当时修订链接和文本授权。 |
| bmw-classic.jsonl | 52 张官方车型卡的生产期间、排量、功率、极速及当年价格等可读字段。 |
| brochures.jsonl、brochure-images/ | 丹麦收藏站 Autoarkiv 的 45 个含图经典 Mini 相册。1,730 条图版出现记录对应 901 个不同图像。含相册、原图、缩略图地址、标题及本地文件。 |
| images.jsonl、images/ | 93 张 Wikimedia Commons 照片，含作者与许可元数据、图片页、下载网址、校验和及车型文章中的图注。 |
| museum.jsonl、museum/ | British Motor Museum 的 23 台实物，每台有馆藏网页及图片，21 台刊有尺寸，以藏品为适用对象。 |
| fia.jsonl、homologations/ | 38 条 FIA 车辆认证及 40 份可读 PDF 表单。所列日期对应赛事认证。 |
| fia-images.jsonl、fia-images/ | 69 张 FIA 图版，兼有车辆外观和零部件。 |

source_url 是本条数据所在的原页。source_local_path、local_path 和 photo_paths 均相对于本目录。宝马车型卡的 source_local_path 指向本地字段摘录。year 的含义以类别和来源为准，图版年份单独存为 brochure_date。比荷卢表格沿用车会市场简写 B、L 和 NL，分别表示比利时、卢森堡和荷兰。

Autoarkiv 在车型及国家相册中会重复编排同一张图版。下载后按 SHA-256 去重。537 处复用同一目录文件标识的已下载图像，representative_download_url 记录实际下载地址。图版涉及封面、折页、内页或实车照片。各图保留原厂印刷名称，图版日期与市场依照收藏者目录。Commons 各图采用各自的作者和许可，博物馆注明 © BMIHT。其他厂家、车会、FIA 及宣传册是否授权再发布需查原站。

## 地区核对

- 委内瑞拉有 1994 年 Mini Cord 当年宣传册、英国馆藏 1992 年 Cord Plastic FA 及关于 FA、SB、Cooper 套装的历史条目。智利 2007 年当地汽车遗产刊物第 2 页描述玻璃纤维车身及 998 cc、1275 cc Cooper 两种动力。以上材料没有确认巴西生产 Mini Cord。
- 南非 1969 年 Mini Mark 3 有比勒陀利亚老爷车俱乐部实车记录。Wolseley 1000 和 1300 GTS 均有当年图版。出版物也收录了 1275E、HLE、Rebel、Panda 等版本。
- 葡萄牙 Moke 有 BMW Group Classic 官方规格，列为 1980–1993 年、998 cc、39 hp。葡萄牙生产项目参与者的回忆还列出 1984 年 Std 及 Californian 两种规格。
- 意大利 Innocenti 有 BMC 时代的 Mini-Minor、Mini-Cooper、Mini T 及 Bertone 各版。后来的 Daihatsu 动力继任系列标为 related_successor。西班牙 Authi 有 850、1000、1000 E、1000 LS、1275-C、GT、Van 和 Cooper 1300 等当年宣传图版及 FIA 原始认证。
- 比荷卢 Mini Cooper Register 2025 年第 3 期第 7 页列有 11 款当地特别版，包括 Sporty、Holland Casino 及 Polynesian。德国 2000 年 Rover 原厂手册第 41 页给出包括 Knightsbridge 在内的四款尺寸。日本 ERA Mini Turbo 有 1990 年日文图版 CM-160 和 ZMCM-160。另有新西兰、南非、丹麦、日本和葡萄牙等地区的车型与型录日期。

车厂回顾、车型手册和博物馆实车记录可能采用不同测量口径。例如初代车厂回顾与馆藏首车的尺寸各按原出处保留。FIA 5013 网页标题含“1300”，表单首页写的是 998 cm³ 的 Austin/Morris Mini Cooper，主表保留了差异及尺寸出处。同一台 Moke 在不同维基图注中出现了不同年份，可回查 Commons 文件页。

经典 Mini 出版社公开的是选列目录。私人改装、经销商特别版、未数字化宣传品及所有市场的逐年配置尚未穷尽，614 条证据和 212 条衍生线索不可直接视作去重车型总数。
