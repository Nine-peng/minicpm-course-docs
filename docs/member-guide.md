# 日常协作与 Git 操作指南

更新时间：2026-12-10。**本文件只说明“怎样协作、交接、提交和合并”，适用于 M0–M4。** 不在这里重复成员职责、技术选型或实验矩阵。

- 谁负责什么、目前在哪个阶段：[team-plan.md](team-plan.md)
- 现在具体做什么：[M1任务清单](m1-tasks.md)；M0已完成，历史见[m0-tasks.md](m0-tasks.md)
- 用什么模型/后端、接口如何衔接：[selection-and-assignments.md](selection-and-assignments.md)
- 正式测量与同机配对：[experiment-plan.md](experiment-plan.md)

## 1. 两仓库和工作目录

| 仓库 | 提交内容 |
| --- | --- |
| [核心仓库](https://github.com/Nine-peng/MiniCPM) | `course/` 中的实现、配置、测试和复现脚本 |
| [资料仓库](https://github.com/Nine-peng/minicpm-course-docs) | 环境、来源、讨论、日志、数据、图表、报告和 PPT |

每人在自己的电脑克隆仓库，使用自己的 Git 身份。仓库所有者配置协作者权限；没有写权限时通过个人 fork 发 PR。若共用一台电脑写代码，各自使用独立 clone 或 worktree，不在同一工作目录来回切分支。

不要提交模型权重、缓存、虚拟环境、令牌或敏感数据。大型文件记录来源、版本、许可、存储位置与校验值。

## 2. 从任务分支开始

开始前先保存或提交已有修改。在目标仓库根目录执行，例如 A 的 M0 任务：

```powershell
git switch main
git pull --ff-only origin main
git switch -c feat/m0-model-loader
```

完成一个可审阅的小任务就提交，不等全部模块结束。下面的占位路径需要替换为实际文件：

```powershell
git status --short
git diff
git add <本次修改的文件路径>
git diff --cached --check
git commit -m "feat: add model loading smoke check"
git push -u origin feat/m0-model-loader
```

核心仓库和资料仓库分别建分支、提交和推送；它们不会自动一起更新。

## 3. PR 与合并

在 GitHub 创建 PR，目标选自己的组内仓库和 `main`：

- 核心：`Nine-peng/MiniCPM`。
- 资料：`Nine-peng/minicpm-course-docs`。

核心仓库是 fork，确认目标不是误选 OpenBMB 上游。课程最终上游 PR 另行提炼适合上游的改动。

PR 描述写明：

```text
对应阶段和任务：
解决的问题/改动：
完整验证命令与结果：
相关日志、数据或环境记录：
对应另一仓库 PR：
已知限制或待完成项：
```

审阅安排（2026-12-09）：A 统一负责代码、公共接口、实验口径和 PR 审阅及合并协调；B/C 不再相互审阅，只交付各自实现、自测结果并修复 A 提出的问题。审阅以最新实际 commit 和已有证据为准，无改动不重复验证。详见 team-plan。审阅通过后可统一使用 Squash and merge，保留实际贡献者和共同作者归属。M0 的日志描述“生成成功/失败”即可，不需要伪造性能结果。

Squash 会产生新的 commit。日志保留实际执行 commit，并补记合并后版本；若合并或解决冲突改变执行代码，重新验证，不能把旧结果直接归到新版本。

## 4. 主线更新和冲突

将最新主线合入自己的任务分支：

```powershell
git fetch origin
git switch feat/m0-model-loader
git merge origin/main
```

遇到冲突，与文件修改者确定保留内容，解决后暂存、完成提交、验证并推送。拿不准可先 `git merge --abort`，不要整份覆盖别人文件，也不需要强制推送。

PR 合并后更新自己的主线：

```powershell
git switch main
git pull --ff-only origin main
```

## 5. 借机执行和结果归档

当前M1只借机执行质量协议修复的3–5题验证及通过后一次质量全量；不重新申请已完成的M0、旧validation、B CUDA核对或5轮性能。独立环境复跑暂缓、不作为M1阻塞项；保留说明及原始证据，不把未做写成通过。A统一审阅，B/C只处理本模块具体问题。详见[M1清单](m1-tasks.md)和[复现说明](reproduction.md)。

开发、统计和文档可在各自电脑完成；设备不支持的运行检查可交给其他成员执行。不同机器可以同时运行，同一机器性能测量避免并行重负载。正式同机基线和联合验证规则以 experiment-plan 为准。

先推送代码，再提供以下交接信息：

```text
阶段/任务；实现负责人/执行人：
machine_id / 环境记录：
核心分支与实际 commit：
配置、模型 revision、输入位置：
运行目录和完整命令：
检查项与输出位置：
失败时保留的日志：
正式对照的 baseline_run_id（M0 冒烟不适用）：
```

执行人确认工作区干净、检出指定版本；不能临时改代码却不记录。成功和失败均保存日志，借机完成不改变实现负责人的职责。

| 资料 | 位置 |
| --- | --- |
| 每台机器环境 | `docs/environment*.md`，从 [模板](../templates/environment.md) 创建 |
| 运行日志 | `logs/`，从 [实验日志模板](../templates/experiment-log.md) 创建 |
| 正式小型原始数据 | `data/raw/` |
| 派生统计与图表 | `data/processed/`、`figures/` |
| 选型/讨论结论 | `meetings/` |
| M0 评审 | 复制 [M0 评审模板](../templates/m0-review.md)，按任务清单填写 |

M0 冒烟日志标注 `phase=M0`、`purpose=smoke`，不放进正式性能汇总。人工构造样例标注 synthetic，不当作真实测量。

## 6. 日常更新原则

- 职责和进度改 team-plan，技术决策改 selection-and-assignments，测法改 experiment-plan；其他文件用链接引用。
- 每人完成自己的实现说明和报告章节，报告整合不代替成员贡献。
- 讨论结论要提交 Git；证据不足的结果、失败与无收益情况如实保留。
- 本阶段未完成的项目在清单中保持未勾选，不把文档初始化或文件存在视为任务通过。
