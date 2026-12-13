# M3 C 组交接

E06 使用 NF4、cache on、batch=2、original。性能沿用 96 条、64 token、2 轮预热和 5 轮正式，开启诊断事件并使用 auto。质量沿用固定 520 题和 v3 单 token 受限单选，关闭事件。A 的配置草案保留，冻结时记录实际执行 SHA、设备、环境和输出路径。

在 A 的准备分支导入 C 补丁，集成 B 的组合验证后，在核心仓库根目录操作。以下变量由 A 填写为实际路径。先将两份草案复制到各自配置所在目录，冻结副本并将路径存入 `$perf` 和 `$quality`。冻结副本使用 `status=frozen`、空 `pending_agreement` 及当前 HEAD 完整 SHA。沿用主参考绑定，质量门槛为至少 123/520、无效和失败均为 0。

```powershell
python -B -m unittest course.tests.test_e06_measurement
python -B -m course.scripts.run_experiment $perf --check-config
python -B -m course.scripts.run_experiment $quality --check-config
python -B -m course.scripts.prepare_e06_smoke $perf $quality $smokeDir
python -B -m course.scripts.run_experiment (Join-Path $smokeDir 'performance.json') --output (Join-Path $smokeDir 'performance.records.jsonl')
python -B -m course.scripts.run_experiment (Join-Path $smokeDir 'quality.json') --output (Join-Path $smokeDir 'quality.records.jsonl')
python -B -m course.scripts.summarize_m1_records (Join-Path $smokeDir 'performance.records.jsonl')
python -B -m course.scripts.summarize_m1_records (Join-Path $smokeDir 'quality.records.jsonl')
```

由 A 检查性能批大小为 2 和 1、成员和 token 对齐，质量 4/4 为合法单 token、失败为 0。抽查准确率仅报告。A 确认后才运行下段，使用两个新的输出路径。

```powershell
python -B -m course.scripts.run_experiment $perf --output $perfRecord
python -B -m course.scripts.run_experiment $quality --output $qualityRecord
python -B -m course.scripts.compare_e06 $perfRecord --docs-root $docsRoot
python -B -m course.scripts.compare_e06 $qualityRecord --docs-root $docsRoot
```

正式性能主参考是 E04，另列 NF4 E01、E00。质量主参考是 NF4 E01，另列 FP16 v3。参考身份按索引核查原始 SHA256、run_id、执行 SHA 和实验字段。记录同步批吞吐及含准备成本吞吐，完整准备耗时只计一次。B 的分段耗时为诊断。TTFT、纯解码吞吐及独立请求延迟留空。质量报告同时列准确率、分布、失败和逐题变化。E06 实际结果、统计图表和最终结论等 A 回传正式档案后生成。
