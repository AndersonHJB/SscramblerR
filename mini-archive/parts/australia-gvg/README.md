# 澳大利亚政府 Green Vehicle Guide

共 205 条 MINI 车型配置来源记录。[公开车辆查询](https://greenvehicleguide.gov.au/Vehicle/Search) 与[旧车资料页](https://greenvehicleguide.gov.au/pages/ToolsAndCalculators/SearchOlderVehicles)由澳大利亚政府维护。

- 现行查询页面选择 Make = MINI，其余条件保持默认，年份上下限均为空。页面显示 199 项、8 页。原样保存全部 199 行 × 32 列的官方导出为 MINI-GVG-export.csv。随后读取全部 8 页，将每个车名与 CSV 中的品牌、底盘代号、车型和版本逐行对齐，199 个官方详情链接各不相同。部分车型名称和数值完全相同，仍保留独立的政府车型编号。
- 现行库所列车型发布年份为 2004 至 2025。IsCurrentModel 原字段有 28 条 Yes、171 条 No。它反映该批政府数据的状态；判断某辆车能否购买仍需以销售市场为准。
- 老数据库原表有 10,062 行，覆盖 1986 至 2003 年。按 MANUFACTURER 的精确值 Mini 取出 6 行，均为 2002 或 2003 年的 Cooper 三门手动、Cooper 三门 CVT 和 Cooper S 三门手动。[政府原始 CSV](https://greenvehicleguide.gov.au/Content/OlderModels/FuelConsumptionGuide1986-2003.csv)
- records.jsonl 的 source_values 保留每个原字段及原值，包含变速箱、驱动轮数、座位数、动力形式、油耗、排放、电耗、续航和噪音等。source_csv_line 从 1 开始计数，表头是第一行。有些测试字段为空。政府说明新旧数据库分别使用不同的油耗测试方法。
- 两份 txt.gz 为公开查询结果页与老数据库页的可访问性文本快照。历史全表采用 gzip 无损保存。sha256.json 列出下载和导出文件的 SHA-256。

采集日期为 2026-11-25（中国标准时间）。新库原下载文件由网站命名为 GVG-SearchResults-20261126013244.csv。
