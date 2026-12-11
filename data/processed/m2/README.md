# M2离线统计

`summarize_m2.py`只读取两个已归档M1参考及七个M2运行的JSONL，不导入模型、torch或bitsandbytes，不执行GPU实验。

在资料仓库根目录运行：

```powershell
python -B data/processed/m2/summarize_m2.py
python -B data/processed/m2/summarize_m2.py --plots
```

第一条仅需Python标准库，输出`summary.json`与`output-differences.json`。第二条额外需要Matplotlib，生成`figures/m2`的PNG与SVG。本次绘图使用系统Python的现有Matplotlib，未改动实验用`.venv-m0`。

逐轮统计从原始批次重新计算，并与运行时已保存的汇总对照。E04对E00比较同步调用吞吐；E05对E04比较包含完整准备成本的吞吐。均值和误差条为5轮均值及样本标准差，不是置信区间。质量每精度一轮520题，没有跨轮误差条。

脚本不会改写原始证据或其SHA256。完整解释见[结果说明](../../../docs/m2-results-and-metrics.md)。
