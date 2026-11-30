# 美国 MINI 车主手册尺寸补录

[MINI USA 车主手册目录](https://www.miniusa.com/owners/tools-support/legacy-owner-manuals.html)按年款和车型列出原厂手册。此目录补录 2002–2025 年之间的 21 个年款，共 144 条车型年款或车身系列年款记录。美国手册已有的 45 条记录保存在 [modern/records.jsonl](../modern/records.jsonl)。2005、2013、2024 年款本次没有新增记录。年款以官方网站的目录条目为准。手册中列举的车款表明原厂手册给出了这个版本的尺寸，不能据此确定某天的库存或交付量。

- [records.jsonl](records.jsonl) 给出车长、车高、轴距、含镜车宽及不含镜车宽，单位均为毫米。144 条中有 16 条至少一项为原厂给出的范围，以字符串保留两端。其余 128 条的五项均是整数。
- [tables.jsonl](tables.jsonl) 收录 136 处尺寸表或尺寸图。108 份本地原始 PDF 支持这批数据。每条车型的 observations 保存对应的 MINI USA 目录名称、原件 URL、PDF 物理页、手册印刷页和文件路径。同一车型年款出现在多份普通版或 MINI Connected 版手册时，保留在同一条记录的证据列表中，共 237 项。PDF 文件的哈希见[原件索引](../manuals/files.jsonl)。
- [images.jsonl](images.jsonl) 为 14 张在原厂 PDF 中内嵌的工程尺寸图建立索引。[figures](figures/) 中的 PNG 可离线查看。它们在 30 个原厂页面出现，支撑 38 条早期车型年款记录。尺寸图的前视外侧箭头指到后视镜，后视外侧箭头指到车身，侧视图标注轴距和整车长。工程图版权归属依据见手册页脚。
- 美国目录的 Hardtop 2 Door 与 Hardtop 4 Door 分别对应车型表中的 3 Door 与 5 Door，后一种车门计数包括尾门。原厂只给出车身系列数值时，以系列为单位。2002 和 2003 车主手册各给出一组整车尺寸，保留为各自年款的 MINI 3 Door。Cooper 与 Cooper S 共享尺寸图而某一数值分列时，按图注的顺序分别转录。图表的车高有些测到车顶，有些明示是否包含天线，请依相应原页解释。
- 2012 款 Clubman 手册在含镜与不含镜两行均印为 75.3 英寸／1,913 毫米。三条对应版本保留了原刊值，并加有 source_anomaly 标记。个别年款的原厂表格给 Cooper S 的选装空气动力保险杠单列车长，对应数据见 optional_dimensions_mm。

文件中的相对路径以本目录为起点。source_url 的 #page 指向从 1 开始计数的 PDF 物理页，多页表通过 pdf_pages 和 printed_pages 列出。表格横跨分页时请查看完整页组。
