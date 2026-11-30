# MiniCPM 端侧推理优化 · 课程资料

计算机组成原理课程项目，研究量化、KV Cache 与批处理对单机推理延迟、吞吐及内存的影响，并解释计算量、访存和存储容量之间的关系。

**当前状态：仓库初始化。尚未选定模型版本、推理后端或完成性能实验。** 初步计划中的 0.5B/1B、INT4/INT8 是待验证选项；显存占用、速度和成绩均不作保证。

实验安排采用“各自完成实验，按机器分组汇报”：每组优化前后在同一台机器上运行，统一测法，不跨机器混算收益。已登记 `local-laptop-01` 的配置见 [环境记录](docs/environment.md)；其他成员使用 [机器记录模板](templates/environment.md) 新建各自记录。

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

组员先阅读 **[成员分工与协作指南](docs/member-guide.md)**：包含个人职责、各自实验与同机对照规则、实验交接和 Git 合并步骤。

组长分派任务可使用 **[模型选型与具体分工方案](docs/selection-and-assignments.md)**：推荐 MiniCPM5-1B + Transformers/PyTorch + bitsandbytes 单后端主线，组合量化、缓存和批处理；尚待 M0 验证，不代表已完成部署。A 彭丽诚（组长）负责加载/量化与协调，B 童晓涵负责推理优化，C 张抒唱负责统一评测与报告。

1. 阅读 [任务与验收](docs/requirements.md)，确认课程交付物。
2. 填写 [环境记录](docs/environment.md) 和 [来源登记](references/sources.md)，固定模型 ID、revision、后端版本和硬件。
3. 按 [分工与里程碑](docs/team-plan.md) 认领任务。
4. 按 [实验方案](docs/experiment-plan.md) 先完成可重复的基线，再一次改变一个变量。
5. 每次实验复制 [日志模板](templates/experiment-log.md)，保存原始测量值，并关联核心仓库 commit。
6. 依据 [复现说明](docs/reproduction.md) 补全命令，最后整理 [项目报告](report/outline.md) 和 [答辩材料](slides/outline.md)。

## 协作约定

每人使用自己的 Git 身份；在 `feat/<topic>`、`experiment/<topic>` 或 `docs/<topic>` 分支工作，通过 PR 审阅。提交说明写清做了什么，例如 `docs: define baseline measurement protocol`。贡献以实际代码、数据、实验和文档证据核定，计划比例不等于最终贡献。

讨论结论也需记录进仓库。不要提交模型权重、缓存、虚拟环境、访问令牌或个人敏感数据。大数据记录存储位置、版本、校验值和访问方式；不能只保留截图或平均值。

本仓库现有 [LICENSE](LICENSE) 保留；外部论文、数据、模型和上游代码各自适用原许可，不能因被引用或登记而视为 MIT 授权。
