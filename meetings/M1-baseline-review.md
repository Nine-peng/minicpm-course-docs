# M1 基线验收记录

更新：2026-12-10。记录人：A（Codex协助整理）。**状态：A技术验收通过（按已说明的质量与指标限制）；代码和证据已发布到任务分支，PR合并待完成。** A统一审阅，不要求B/C再交叉审阅或各跑一套。

## 已有证据

| 项目 | 结论 | 证据 |
| --- | --- | --- |
| M0 | 已通过 | [M0评审](M0-selection-review.md) |
| 本机E00性能 | 192预热+480正式请求成功；5轮吞吐17.048±0.165 tokens/s（均值±样本标准差） | [运行归档](../logs/m1-e00/20261209/README.md) |
| B本次行为交付 | 新增3项CPU自测经A接入后通过；既有1192条CUDA检查步数一致，无新GPU运行 | [审阅记录](../logs/m1-b-selftest-review/20261209/README.md) |
| 质量首次运行 | 520题推理成功，但520个回答格式无效，严格评分0/520；不可用作学科质量基线 | 同上E00归档，旧记录完整保留 |
| 计时范围 | 已有同步调用耗时、调用吞吐与内存峰值；正式token指标仍为空 | [实验方案](../docs/experiment-plan.md) |
| 独立环境复现 | 暂缓、未执行，不作为M1阻塞项 | 组长2026-12-10时间约束；[复现说明](../docs/reproduction.md) |

实际E00执行SHA：`9fd1b778cf1e8698bea916a2d4e3e99ae63f3c6c`。性能run_id：`87b8c48aa1c64bd38db2787d44bfaa70`；质量run_id：`8b359a907c1b4d028957fa47010c110b`。后续集成SHA不得替换历史执行SHA。

## 收口清单

- [x] A已完成C的v3四题试跑：smoke_passed=true、合法4/4、准确率1/4（25%），见[v3结果](../logs/m1-quality-v3-smoke4/20261210/README.md)；C已确认并授权一次全量。
- [x] 按C授权完成一次v3全量520题：133/520（25.58%），有效答错387、无效0、失败0；输出A/B/C/D=487/14/14/5，见[全量结果](../logs/m1-quality-v3-full/20261210/README.md)。C已提交结果和A偏向说明，A对照原始记录确认。
- [x] C交付质量结论及指标限制，A接受；见[正式说明](../docs/m1-results-and-metrics.md)。不新增实验。
- [x] 代码与原始证据已推送：核心run/m1-e00=`b4c0e81ec22e24a9ec5a0adc5d809d603440c38f`；资料docs/m1-e00-results已含全量证据与M2清单。
- [ ] 处理核心PR #7及资料PR #9合并，登记最终main集成版本；2026-12-10本次查询两者仍open，核心仍draft。
- [x] A确认M1技术完成：性能、质量与B交付已有证据，指标及质量限制明确。独立复现未执行，正式token指标未完成，不计作通过项。

质量修复run_id：`3112b529a7104fe28505e4b22574ca70`，实际执行commit`b4c0e81ec22e24a9ec5a0adc5d809d603440c38f`。指标处理结论：C已提交、A已确认，按上述正式说明使用。最终main集成版本：待PR实际合并后登记，不将任务分支SHA冒充main。

当前交付PR：[核心#7](https://github.com/Nine-peng/MiniCPM/pull/7)、[资料#9](https://github.com/Nine-peng/minicpm-course-docs/pull/9)。技术验收通过不表示PR已合并。M2可从上述已审阅提交开发；正式测量仍需单项冻结。
