# MiniCPM 端侧推理优化 · 课程资料

计算机组成原理课程项目，研究量化、KV Cache 与批处理对单机推理延迟、吞吐及内存的影响，并解释计算量、访存和存储容量之间的关系。

**当前阶段：M0 已通过；M1 集成推进中，正式 E00 尚未完成。** 加载、推理、记录校验及真实证据已集成，见 [M0 评审记录](meetings/M0-selection-review.md)。已有九组无需重跑；正式 E00 尚未测量。

当前按 [M1 任务清单](docs/m1-tasks.md) 推进。C 统一入口已交付，A 对接配置与真实 validation；正式 E00 仍须确认测法、性能输入和质量集。

2026-12-08 的一次真实联调已通过，见 [证据](logs/m1-validation/20261208/README.md)。M1 代码发布于 [C PR #3](https://github.com/Nine-peng/MiniCPM/pull/3) 和后续 [A PR #4](https://github.com/Nine-peng/MiniCPM/pull/4)，尚待组内审阅合入；不要在仅包含 M0 的核心 main 上直接运行 M1 命令。

实验安排采用“各自完成实验，按机器分组汇报”：每组优化前后在同一台机器上运行，统一测法，不跨机器混算收益。已登记 `local-laptop-01` 的配置见 [环境记录](docs/environment-A.md)；其他成员使用 [机器记录模板](templates/environment.md) 新建各自记录。

## 两个仓库

| 仓库 | 职责 |
| --- | --- |
| [MiniCPM 核心仓库](https://github.com/Nine-peng/MiniCPM) | 保留上游代码；在 `course/` 管理实验配置、适配代码、测试和复现脚本 |
| [本资料仓库](https://github.com/Nine-peng/minicpm-course-docs) | 方案、资料、讨论、日志、原始数据索引、报告及答辩材料 |

## 目录导航

```text
docs/               需求、实验方案、分工、环境与复现说明
references/         模型、数据、代码与引用资料的来源和许可
meetings/           讨论记录与决策
logs/               实验日志
data/raw/           小型原始测量数据及大文件索引
data/processed/     派生统计结果
figures/            报告图表及生成方式
report/             报告提纲与最终 PDF
slides/             答辩提纲与演示材料
templates/          日志、会议、结果表等可复制模板
```

## 从这里开始

阅读顺序：**全项目分工 → M1 当前任务 → 技术选型**；提交时查协作指南，进入正式测量后查实验方案。

| 文件 | 唯一主要作用 | 什么时候看/更新 |
| --- | --- | --- |
| [docs/team-plan.md](docs/team-plan.md) | 谁负责什么、M0–M4 阶段与进度、贡献登记 | 全程项目总览；职责和状态只在这里维护 |
| **[docs/m0-tasks.md](docs/m0-tasks.md)** | **M0 每人要做、交什么、不必做什么及验收条件** | 已验收，保留要求与证据索引 |
| [docs/m1-tasks.md](docs/m1-tasks.md) | M1 三人任务、交付、依赖和基线验收条件 | 当前执行；正式测量须冻结输入与测法 |
| [docs/selection-and-assignments.md](docs/selection-and-assignments.md) | 技术选型理由、候选参数与模块接口；保留历史文件名 | 选型或接口变化时；不再列个人工作清单 |
| [docs/member-guide.md](docs/member-guide.md) | 日常协作、Git 分支/PR、冲突和借机交接 | 各阶段通用操作手册 |
| [docs/experiment-plan.md](docs/experiment-plan.md) | E00–E06 正式对照、指标、同机配对和质量口径 | M1–M3；不是 M0 待办表 |
| [docs/requirements.md](docs/requirements.md) | 课程要求与本组交付边界 | 检查是否满足课程要求 |
| [docs/environment-A.md](docs/environment-A.md) | local-laptop-01 的实际环境记录 | 该机器环境变化时；其他机器独立建记录 |
| [docs/reproduction.md](docs/reproduction.md) | 安装说明、M1 validation 运行与汇总步骤 | M1 起逐步完善，M4 按它复现 |
| [references/sources.md](references/sources.md) | 模型、数据、代码来源与许可 | 获取或更换资源时 |
| [templates/m0-review.md](templates/m0-review.md) | M0 选型评审填空模板 | 复制到 meetings，再依据真实证据填写 |
| [report/outline.md](report/outline.md)、[slides/outline.md](slides/outline.md) | 最终报告与答辩提纲 | 各模块补章节，M4 整合 |

运行过程记录在 `logs/`，原始数据及派生结果按 `data/README.md` 归档；讨论与评审放 `meetings/`。同一规则只在对应主文档维护，其他文件通过链接引用。

## 协作约定

每人使用自己的 Git 身份；在 `feat/<topic>`、`experiment/<topic>` 或 `docs/<topic>` 分支工作，通过 PR 审阅。提交说明写清做了什么，例如 `docs: define baseline measurement protocol`。贡献以实际代码、数据、实验和文档证据核定，计划比例不等于最终贡献。

讨论结论也需记录进仓库。不要提交模型权重、缓存、虚拟环境、访问令牌或个人敏感数据。大数据记录存储位置、版本、校验值和访问方式；不能只保留截图或平均值。

本仓库现有 [LICENSE](LICENSE) 保留；外部论文、数据、模型和上游代码各自适用原许可，不能因被引用或登记而视为 MIT 授权。
