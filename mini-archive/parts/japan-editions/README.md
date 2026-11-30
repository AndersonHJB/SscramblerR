# MINI 日本市场特别版与原版图册

收录 BMW Group Japan 与 MINI Japan 自 2004 年至 2026 年 11 月 5 日公开的特别版资料，另附日本市场普通款图册规格。采集日期为 2026 年 11 月 25 日。主要入口为 [MINI Japan 新闻档案](https://www.mini.jp/ja_JP/home/press_release.html)及[早期公告档案](https://www.mini.jp/ja_JP/home/press_release/archive/2015.html)。

| 文件 | 内容 |
| --- | --- |
| records.jsonl | 130 行特别版配置，来自 53 个官方发布或图册。121 行有日本发布时含税指导价，另 1 行有日文图册标示的当期价格。各行有原始网址。 |
| brochure-specs.jsonl | 从 3 本普通款官方日文图册规格表录入的 11 行，含长、宽、高、轴距、整备质量与资料有效日期。 |
| brochures.jsonl、brochures/ | 9 份官方原版日文 PDF 的文件、出处、页数、字节数、SHA-256 及权利说明。含 Sidewalk、Piccadilly、Paddy Hopkirk、Boardwalk、Savile Row、F56 GP Inspired 及 3 本系列图册。 |
| images.jsonl、brochure-images/ | 从 9 本图册原样提取并去重的 157 幅内嵌图片，含 104 幅 JPEG 和 53 幅 JPEG 2000。每行标有册名、原始 PDF 地址、PDF 页码、尺寸、SHA-256 与权利说明。 |

日本汽车销售公告会分别给出三门、五门、动力和变速箱等差别，主表按官方可辨认的配置分行。日本在售的国际特别版和日本独占款均予保留。只有厂方明确说明地区独占时才记录相关表述。2024 年 Camden 四款明确为日本独有，2010 年 SAKURA 的三种基础车型明确限日本市场。2017 年 ICE BLUE 的限定说明针对内饰。日本市场称为 Crossover 的车型，以日本资料原名入表。

多数车型采用公告日，2004 和 2005 年的纪念车有相关活动公告可查，日期对应实际引用的文件。2021 年 F56 GP Inspired 的规格日期来自产品册。47 个不同的官方新闻 PDF 地址见主表中的 source_pdf_url。官网部分 PDF 能在线追溯但未从原站下载到本地。9 份离线 PDF 取自厂方公开的 cp.mini.jp 图册服务。

尺寸以毫米计，整备质量以千克计，含税指导价以日元计。japan_edition_units_all_variants 与 global_edition_units 表示整个版本的数量，在同一版本的多个配置上可以重复。japan_variant_units 为明确分给该配置的数量。japan_allocation_detail 收录原文披露的颜色分额。未披露世界配额的记录仅保留日本市场事实。2006 年部分自动变速箱的原表合并为 CVT / AT，按原表保留。

图像保留原始压缩编码，收录尺寸至少为 600 × 400 的 JPEG 或 JPEG 2000 彩图。图册同时含车辆外观、内饰、装备、人物或环境图。可按页码回到 PDF 确认具体图像。手册和照片版权归各权利人，源文件未标明开放许可。

早期日本经销商独立推出的改装版本、未公开留档的特别款和买家逐车定制仍可能缺项。
