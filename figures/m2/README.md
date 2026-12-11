# M2图表

由[data/processed/m2/summarize_m2.py](../../data/processed/m2/summarize_m2.py)从原始JSONL离线生成。每张图同时保存可缩放SVG和PNG，标注为英文以避免跨机器字体缺失；中文解释见[M2结果](../../docs/m2-results-and-metrics.md)。

- `performance-memory`：同口径调用吞吐（5轮均值±样本SD）与CUDA allocated峰值，所有配置保留，包括无加速项。
- `bucketing-cost`：E04/E05含准备成本的吞吐、padding和完整准备耗时；不把少padding直接等同于更快。
- `quality-options`：固定520题单次准确率与ABCD输出分布，显示始终选A参考，明确选项偏向。

不是逐请求延迟图，不提供未经测量的TTFT。输出差异、低RSS/轮间波动和非独立复现等限制必须与图一起说明。
