# M3 派生材料

`m3-e06-statistics.json`为C在2026-12-13交付的逐轮统计与比较索引，原字节保留。A核对其中run_id、候选指标、比较、逐轮值及原始哈希与已归档结果一致。来源与最终评审见[评审记录](../../../meetings/M3-combination-review.md)。

数值来源为`logs/m3-e06/20261213/{performance,quality}/compare_e06.json`及对应`summary.json`。在包含执行版本f5fa6ea的核心仓库，可用以下命令离线重新生成比较输出（不会加载模型）：

```powershell
python -B -m course.scripts.compare_e06 ../minicpm-course-docs/logs/m3-e06/20261213/performance/records.jsonl --docs-root ../minicpm-course-docs --index ../minicpm-course-docs/logs/m3-e06/20261213/references.json
python -B -m course.scripts.compare_e06 ../minicpm-course-docs/logs/m3-e06/20261213/quality/records.jsonl --docs-root ../minicpm-course-docs --index ../minicpm-course-docs/logs/m3-e06/20261213/references.json
```

C提供的两张SVG保存在`figures/m3/`，吞吐图横条按均值线性缩放，误差线为五轮样本标准差；选项图使用520题的A/B/C/D计数。图表没有新增实验。
