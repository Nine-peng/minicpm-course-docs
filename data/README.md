# 数据约定

`raw/` 保存小型、可追溯的原始测量数据，`processed/` 保存由脚本产生的汇总。已有M1参考记录及M2派生统计；M2原始运行归档于`logs/m2-first-batch/20261211`和`logs/m2-batch-experiments/20261211`，完整索引见[结果说明](../docs/m2-results-and-metrics.md)。离线重建见[统计入口](processed/m2/README.md)。

- 从 `../templates/results.csv` 复制表头开始记录；每行是一轮配置测量，不能用汇总值覆盖原始重复样本。
- `run_id` 建议用 `YYYYMMDD-HHMM-machine-experiment`；`repeat_index` 标识正式测量轮次，预热另存。
- 时间用 ms，吞吐用 token/s，容量用 MiB；空值表示未测或不适用，不能填 0 代替缺失。
- `status` 使用 `ok`、`oom` 或 `error`；失败轮次保留错误原因。
- 单请求 TTFT/延迟适用于 batch=1；批量实验若记录逐请求延迟，另存带 request_id 的明细，不把批墙钟时间当作每个请求的延迟。
- token 总数按本轮所有请求求和。质量评估可另表保存，通过 run_id 与数据集版本关联。
- config_sha256 对应冻结配置文件；日志还应记录采样工具、采样间隔和测量边界。
- `baseline_run_id` 指向同机、相同控制条件的参考实验；参考基线自身留空。按 machine_id、模型/后端、输入和生成配置等对照条件分组计算收益，不跨机器配对、混合平均或相乘加速比。环境或控制条件变化时重新测量基线。
- 大文件在下表登记外部存储及校验值；敏感输入不得直接提交。

| 数据 ID / run_id | 路径或存储 URL | 大小 | SHA256 | source_id / 许可 | 获取方式 |
| --- | --- | --- | --- | --- | --- |
| 待填 | 待填 | 待填 | 待填 | 待填 | 待填 |
