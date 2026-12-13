# MiniCPM 端侧推理优化 · 课程资料

**2026-12-13最新状态：M3冻结范围已完成最终技术审阅，报告、统计和两张图已归档；M3的PR/main交付待完成，尚未启动M4最终制作。** 当前入口：[M3最终报告](docs/m3-results-and-metrics.md)、[M3评审及Git状态](meetings/M3-combination-review.md)。下方较早阶段说明保留为历史，不安排重复实验或验收。

计算机组成原理课程项目，研究量化、KV Cache 与批处理对单机推理延迟、吞吐及内存的影响，并解释计算量、访存和存储容量之间的关系。

**当前阶段（2026-12-12）：M0/M1/M2已完成并合入main；M3进入开发准备，A配置草案、参考索引与量化门禁已完成，尚未运行M3 GPU。** 当前任务见[M3清单](docs/m3-tasks.md)，交付见[M3 A日志](logs/M3-A-integration.md)。已有M0、旧validation和正式参考不重跑。

M3最小组合为NF4/cache on/batch=2/original，复用[M2结果](docs/m2-results-and-metrics.md)和M1参考。B负责组合路径，C接入E06测量，A统一审阅与GPU执行；独立环境复跑仍暂缓。可转发给B/C的文字见[M3交接消息](docs/m3-handoff-messages.md)。

统一交付位于核心 `run/m1-e00` / [PR #7](https://github.com/Nine-peng/MiniCPM/pull/7) 与资料 `docs/m1-e00-results` / [PR #9](https://github.com/Nine-peng/minicpm-course-docs/pull/9)。实际运行SHA、后续集成SHA与main状态分别记录，不能混用；最终结论见[M1评审记录](meetings/M1-baseline-review.md)。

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

阅读顺序：**全项目分工 → M3任务 → M2实测结论**；提交时查协作指南，进入正式测量后查实验方案。

| 文件 | 唯一主要作用 | 什么时候看/更新 |
| --- | --- | --- |
| [docs/team-plan.md](docs/team-plan.md) | 谁负责什么、M0–M4 阶段与进度、贡献登记 | 全程项目总览；职责和状态只在这里维护 |
| **[docs/m0-tasks.md](docs/m0-tasks.md)** | **M0 每人要做、交什么、不必做什么及验收条件** | 已验收，保留要求与证据索引 |
| [docs/m1-tasks.md](docs/m1-tasks.md) | M1 三人任务、交付、依赖和基线验收条件 | 当前执行；正式测量须冻结输入与测法 |
| [docs/m2-tasks.md](docs/m2-tasks.md) | M2单项优化分工、公共入口改造、执行顺序与验收 | 现在可开发；正式测量须满足进入条件 |
| [docs/m3-tasks.md](docs/m3-tasks.md) | M3联合验证分工、参考复用、最小运行范围与验收 | 当前执行；A准备完成，等待B/C接入 |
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
