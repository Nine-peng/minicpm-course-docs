# MiniCPM 端侧推理优化 · 课程资料

**2026-12-13：M0–M3已完成并合入两仓库main，当前进行[M4最终交付](docs/m4-tasks.md)。** A背景/量化/取舍章节已完成，见[M4 A日志](logs/M4-A-writing.md)；B[推理章节已接收](logs/M4-B-acceptance.md)，继续整理选定的上游文档示例；C整合报告/PPT及复现、来源、交付索引，A统一最终审阅。默认复用已有记录，不新增实验或重复互审。

项目研究固定MiniCPM文本模型的量化、KV Cache与批处理，比较同步调用吞吐、内存和固定协议质量；正式TTFT、纯解码吞吐及独立请求延迟未测。结果见[M2报告](docs/m2-results-and-metrics.md)、[M3报告](docs/m3-results-and-metrics.md)。

M3合并提交：核心`d4bd4ade5e90e181946f18fa31cede8e7390aba4`，资料`e8ff838f443acf58868bc93d8e295a67178c85b4`；历史实际执行SHA仍为`f5fa6eaf2ee9d145c706b4a795582ace7067e5f9`，不改写原始记录。历史日志保留当时状态，当前待办以M4清单为准。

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

阅读顺序：**全项目分工 → M4任务 → M2/M3实测结论**；提交时查协作指南，进入正式测量后查实验方案。

| 文件 | 唯一主要作用 | 什么时候看/更新 |
| --- | --- | --- |
| [docs/team-plan.md](docs/team-plan.md) | 谁负责什么、M0–M4 阶段与进度、贡献登记 | 全程项目总览；职责和状态只在这里维护 |
| **[docs/m0-tasks.md](docs/m0-tasks.md)** | **M0 每人要做、交什么、不必做什么及验收条件** | 已验收，保留要求与证据索引 |
| [docs/m1-tasks.md](docs/m1-tasks.md) | M1 三人任务、交付、依赖和基线验收条件 | 已完成，保留基线要求与证据 |
| [docs/m2-tasks.md](docs/m2-tasks.md) | M2单项优化分工、公共入口改造、执行顺序与验收 | 已完成，保留单项对照与证据 |
| [docs/m3-tasks.md](docs/m3-tasks.md) | M3联合验证分工、参考复用、最小运行范围与验收 | 已完成，保留组合结果与证据 |
| [docs/m4-tasks.md](docs/m4-tasks.md) | 最终报告、PPT、上游贡献和课程提交分工 | 当前执行；A统一最终审阅 |
| [docs/selection-and-assignments.md](docs/selection-and-assignments.md) | 技术选型理由、候选参数与模块接口；保留历史文件名 | 选型或接口变化时；不再列个人工作清单 |
| [docs/member-guide.md](docs/member-guide.md) | 日常协作、Git 分支/PR、冲突和借机交接 | 各阶段通用操作手册 |
| [docs/experiment-plan.md](docs/experiment-plan.md) | E00–E06 正式对照、指标、同机配对和质量口径 | M1–M3；不是 M0 待办表 |
| [docs/requirements.md](docs/requirements.md) | 课程要求与本组交付边界 | 检查是否满足课程要求 |
| [docs/environment-A.md](docs/environment-A.md) | local-laptop-01 的实际环境记录 | 该机器环境变化时；其他机器独立建记录 |
| [docs/reproduction.md](docs/reproduction.md) | 安装说明、M1 validation 运行与汇总步骤 | C在M4更新历史任务；独立环境复跑暂缓 |
| [references/sources.md](references/sources.md) | 模型、数据、代码来源与许可 | 获取或更换资源时 |
| [templates/m0-review.md](templates/m0-review.md) | M0 选型评审填空模板 | 复制到 meetings，再依据真实证据填写 |
| [report/outline.md](report/outline.md)、[slides/outline.md](slides/outline.md) | 最终报告与答辩提纲 | 各模块补章节，M4 整合 |

运行过程记录在 `logs/`，原始数据及派生结果按 `data/README.md` 归档；讨论与评审放 `meetings/`。同一规则只在对应主文档维护，其他文件通过链接引用。

## 协作约定

每人使用自己的 Git 身份；在 `feat/<topic>`、`experiment/<topic>` 或 `docs/<topic>` 分支工作，通过 PR 审阅。提交说明写清做了什么，例如 `docs: define baseline measurement protocol`。贡献以实际代码、数据、实验和文档证据核定，计划比例不等于最终贡献。

讨论结论也需记录进仓库。不要提交模型权重、缓存、虚拟环境、访问令牌或个人敏感数据。大数据记录存储位置、版本、校验值和访问方式；不能只保留截图或平均值。

本仓库现有 [LICENSE](LICENSE) 保留；外部论文、数据、模型和上游代码各自适用原许可，不能因被引用或登记而视为 MIT 授权。
