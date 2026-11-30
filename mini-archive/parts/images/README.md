# Mini 车型图片资料

本次归档 **6,647 张 JPEG**，共 283,382,401 字节。472 张精选图以 960 像素为目标宽度，其余 6,175 张以 330 像素为目标宽度。较小的源图保持其实际像素。每张图片均有关联署名和许可。2026 年 11 月 25 日已逐一核对 SHA-256、图像尺寸，并用 ImageMagick 完整解码全部文件。结果见 `verification.json`。

`records.jsonl` 每行对应一张已保存的实车或概念车照片。按 `category_labels` 查找代号、车身形式或车型，再用 `local_path` 打开 JPEG。照片来自经典 Mini 的品牌和车型分类，以及 BMW 时代 MINI 的代号和配置分类。也采集了部分赛车、原型车、地区衍生车型和特别版。

| 字段 | 内容 |
| --- | --- |
| `name`、`description` | 摄影文件的原名和 Commons 文件页上的说明 |
| `source_url`、`commons_pageid` | 可核对修订、作者、版权及说明的原始文件页 |
| `category_labels`、`category_source_urls` | 本次遍历到、且直接收录该文件的车型分类 |
| `original_url`、`original_width_px`、`original_height_px` | 原始分辨率媒体地址及像素尺寸 |
| `local_path`、`download_url`、`local_width_px`、`local_height_px` | 相对于本目录的文件路径、实际下载地址及像素尺寸。下载时向 Commons 请求 960 像素宽的预览图 |
| `creator`、`credit`、`attribution`、`license`、`license_url` | 摄影者、来源和许可。部分作者以用户名署名。转载时请查阅相应文件的许可和署名要求 |
| `source_credit_urls` | 原始 Credit 字段列出的摄影网站、档案机构、原始文件等链接。作者若需从文件页正文找回，会同时标记 `creator_source` |
| `rights_metadata` | 文件页提供的署名和许可原始字段，保留 HTML 中的作者及权利说明链接 |
| `image_subject_note` | 抽查发现的局部特写或展品说明。有特写的分类会再选取一张候选照片（如有） |
| `date_as_reported` | 文件页的 DateTimeOriginal，通常是拍摄时间。车型年款请另查车型资料 |
| `sha256`、`local_bytes` | 本地预览图的 SHA-256 校验值与字节数 |

`categories.jsonl` 记录已查询的每个分类、初步筛选后的直接文件数及本地照片编号。上层分类可能只包含子分类。`eras` 表示采集入口的谱系，`transition` 表示经典与现代之间的 ACV30 概念车，不能用作年款。`file_metadata.jsonl` 是更广的候选照片目录，含文件页、原图、说明、像素和来源本身列出的许可。`file_index.jsonl` 提供轻量的逐文件索引。使用 `commons_pageid` 关联三个文件。本地精选大图在 `photos/`。完整预览索引 `preview_files.jsonl` 为每个候选文件记录下载状态、实际本地路径、SHA-256、实际像素及文件页。该索引复用精选图，并把其余可用 JPEG 的标准 330 像素预览保存在 `previews/`。进行中的下载使用增量文件 `preview_progress.jsonl`，完成后生成完整索引。社区分类偶尔包含改装、车模、局部特写或活动现场等资料。地区、年代和配置应结合原图说明核实。

如需更新，在此目录依次运行 `python3 collect.py` 、`python3 enrich.py` 和 `python3 archive_all.py`。运行 `python3 verify.py` 可重做校验；验证环境中有 ImageMagick 时还会解码全部 JPEG。采集器使用 Python 标准库和公开的 MediaWiki Action API，从明确的车型分类起步并跟进相关子分类。在每个有照片的分类中优先选择正面及后面照片，另取一些文件名明确标出版本的照片，按文件页编号去重。精选阶段的未收录原因列在 `collection_issues.json`。例如仅标为 Attribution 的照片会按文件页原有许可进入完整预览索引，仍保留文件页及完整署名。完整预览采集只同时下载两张图，遇到 429 会按 Retry-After 暂停，重复运行可复用已完成文件。临时 API 缓存位于系统临时目录的 `brclio-mini-commons-v2` 子目录，重新运行会复用缓存。

分类和源字段可在 [经典 Mini 分类](https://commons.wikimedia.org/wiki/Category:Mini_vehicles)、[现代 MINI 车型代号](https://commons.wikimedia.org/wiki/Category:Mini_automobiles_by_model_code) 和 [Commons 文件信息 API](https://commons.wikimedia.org/w/api.php?action=help&modules=query%2Bimageinfo) 核实。
