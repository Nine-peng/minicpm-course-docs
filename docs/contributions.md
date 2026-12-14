# 实际贡献与证据

更新：2026-12-13，A依据已有交接和归档整理，供C纳入最终报告。此表记录已完成工作，不按计划比例分配分数；M4尚未交付的内容不列为完成。补丁应用者、GPU执行者与原实现者分别登记，Git提交姓名不单独作为实现归属依据。

| 成员 | 已完成的主要工作 | 可追溯证据 |
| --- | --- | --- |
| A 彭丽诚 | 本机环境、共享三精度加载器、实际量化模块/设备/dtype及KV证据；量化和组合加载门禁；跨模块集成与针对性修复 | [M0加载](https://github.com/Nine-peng/minicpm-course-docs/blob/06044ebd5b65a8acd2c30d0d26d9c84e95139a74/logs/M0-A-loader.md)、[M2量化](https://github.com/Nine-peng/minicpm-course-docs/blob/06044ebd5b65a8acd2c30d0d26d9c84e95139a74/logs/M2-A-quantization.md)、[M3集成](https://github.com/Nine-peng/minicpm-course-docs/blob/06044ebd5b65a8acd2c30d0d26d9c84e95139a74/logs/M3-A-integration.md) |
| A 彭丽诚 | 在local-laptop-01执行正式GPU性能/质量实验，冻结配置和实际SHA，归档原始记录；统一技术审阅与方案选择 | [M1基线](https://github.com/Nine-peng/minicpm-course-docs/blob/06044ebd5b65a8acd2c30d0d26d9c84e95139a74/logs/M1-A-baseline.md)、[M2结果](https://github.com/Nine-peng/minicpm-course-docs/blob/06044ebd5b65a8acd2c30d0d26d9c84e95139a74/docs/m2-results-and-metrics.md)、[M3执行证据](https://github.com/Nine-peng/minicpm-course-docs/blob/06044ebd5b65a8acd2c30d0d26d9c84e95139a74/logs/m3-e06/20261213/README.md)、[M3最终评审](https://github.com/Nine-peng/minicpm-course-docs/blob/06044ebd5b65a8acd2c30d0d26d9c84e95139a74/meetings/M3-combination-review.md) |
| B 童晓涵 | 共享推理、缓存开关、token事件、批次与请求映射、长度分桶及准备成本接口；相应CPU用例；M3复用路径的组合连接测试 | [M2集成与执行日志](https://github.com/Nine-peng/minicpm-course-docs/blob/06044ebd5b65a8acd2c30d0d26d9c84e95139a74/logs/M2-A-quantization.md)、[M3组合日志](https://github.com/Nine-peng/minicpm-course-docs/blob/06044ebd5b65a8acd2c30d0d26d9c84e95139a74/logs/M3-B-combination.md)；核心源提交`1a9fd3e`、`2102248`、`81c4037` |
| C 张抒唱 | runner与记录契约、同步计时/内存采样、性能及质量数据准备、v3受限单选协议、评分与比较；M2/M3测量适配；联合统计/图表和结果分析 | 核心源提交`ac80548`、`f2e1ed6847089c255977ed976fc218329272515d`、`edbcd9e`、`8e9591ad71a5c10287c3843b69f978c6ff4cb708`；[M3最终报告](https://github.com/Nine-peng/minicpm-course-docs/blob/06044ebd5b65a8acd2c30d0d26d9c84e95139a74/docs/m3-results-and-metrics.md)及[原报告归档](https://github.com/Nine-peng/minicpm-course-docs/blob/06044ebd5b65a8acd2c30d0d26d9c84e95139a74/logs/m3-c-report/20261213/M3-E06-results.source.md) |
| A 彭丽诚（M4已完成部分） | 背景环境、量化方法及结果、方案取舍三份章节；贡献证据与核心运行入口整理 | [背景](https://github.com/Nine-peng/minicpm-course-docs/blob/06044ebd5b65a8acd2c30d0d26d9c84e95139a74/report/sections/system-background.md)、[量化](https://github.com/Nine-peng/minicpm-course-docs/blob/06044ebd5b65a8acd2c30d0d26d9c84e95139a74/report/sections/model-quantization.md)、[方案](https://github.com/Nine-peng/minicpm-course-docs/blob/06044ebd5b65a8acd2c30d0d26d9c84e95139a74/report/sections/configuration-selection.md)、[本轮日志](https://github.com/Nine-peng/minicpm-course-docs/blob/06044ebd5b65a8acd2c30d0d26d9c84e95139a74/logs/M4-A-writing.md) |

B的M4[推理章节](https://github.com/Nine-peng/minicpm-course-docs/blob/06044ebd5b65a8acd2c30d0d26d9c84e95139a74/report/sections/inference-optimization.md)及[上游候选原提案](https://github.com/Nine-peng/minicpm-course-docs/blob/06044ebd5b65a8acd2c30d0d26d9c84e95139a74/docs/upstream-candidate-B.md)已接收，源提交`636a8bdff144b6c629633106825f788b08980d1a`；A修正机制解释的证据边界并明确图表复用，见[接收日志](https://github.com/Nine-peng/minicpm-course-docs/blob/06044ebd5b65a8acd2c30d0d26d9c84e95139a74/logs/M4-B-acceptance.md)。章节数值未变，无新实验。上游候选选择不是上游PR已提交。

## 补丁与实际执行版本

| 内容 | 原实现来源 | 集成/实际执行说明 |
| --- | --- | --- |
| v3质量协议 | C源提交`f2e1ed6847089c255977ed976fc218329272515d` | A应用并执行于`b4c0e81ec22e24a9ec5a0adc5d809d603440c38f`；不因此把协议实现归为A |
| M3组合CPU用例 | B源提交`81c4037c644a780ded952949852f715a200b8f8c` | A接入提交`72b6d84`；B未执行本机正式GPU实验 |
| M3测量与比较 | C源提交`8e9591ad71a5c10287c3843b69f978c6ff4cb708` | A应用为`c136cad0554767ce2aef3f1bc3580a7b93d80b05`，再修复组合smoke公共轮数门槛；正式执行为`f5fa6eaf2ee9d145c706b4a795582ace7067e5f9` |
| M3最终分析 | C提供报告、统计JSON和两张SVG | A核对来源、数字、口径与图面，保留C原件；无额外GPU实验或独立环境复现 |

M2中B后续`7d2c69b`与A已接入修复存在重叠，不将该源提交直接列作已合并版本；采用范围以M2集成日志和实际执行版本为准。

## 尚未计入完成的M4交付

C整合报告/PPT及最终来源/复现索引、A最终成品审阅及上游/课程提交，按[M4任务](https://github.com/Nine-peng/minicpm-course-docs/blob/06044ebd5b65a8acd2c30d0d26d9c84e95139a74/docs/m4-tasks.md)继续。C整合时可补充实际交付链接，不能提前写“已提交课程平台”或“已向上游提交”。使用的模型、量化后端及公开数据来源另见[来源表](https://github.com/Nine-peng/minicpm-course-docs/blob/06044ebd5b65a8acd2c30d0d26d9c84e95139a74/references/sources.md)，不计为本组自行实现或采集。

B上游批量推理原片段已交付，A完成说明修订、补丁整理和一次真实生成及离线token复核，见[记录](https://github.com/Nine-peng/minicpm-course-docs/blob/06044ebd5b65a8acd2c30d0d26d9c84e95139a74/logs/upstream-batching/20261213/README.md)。没有把课程既有E04/E06当作独立片段验证；实际上游PR尚未提交。
