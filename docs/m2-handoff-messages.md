# M2收尾交接（可直接转发）

## 给B

M2的E02/E04/E05已由A在同机跑完并审阅。batch=2原顺序调用吞吐约38.03 token/s，参考batch=1约17.05；分桶padding从3616降到314，但含准备成本吞吐约低1.10%，如实记录无加速。少量续写差异已保留，不能宣称逐token等价或逐请求延迟降低。此前测长计费/失败批次归属两处缺口已由A在集成提交9c832a0补齐，不用再重复修复或跑旧测试。同步最终集成版本后，后续按M3最小组合方案推进；现在不用新增GPU实验。

## 给C

M2七项已全部完成，A统一评审通过（保留限制）。原始证据在logs/m2-first-batch/20261211和logs/m2-batch-experiments/20261211；A已补齐data/processed/m2的离线重建脚本及figures/m2的三张PNG/SVG图，可直接用于报告，无需再重跑模型或另做一套重复统计。报告按docs/m2-results-and-metrics.md解释：量化省显存但此轮未加速，batch=2吞吐较高，分桶少padding但未加速，质量A偏向和未测延迟指标必须保留。M3组合尚未运行，不将单项收益相乘。

Git交付分支/PR/main以[评审记录](../meetings/M2-optimization-review.md)为准，历史实际执行SHA不改写。上述消息由A转发，本文件不表示已经自动发送给B/C。
