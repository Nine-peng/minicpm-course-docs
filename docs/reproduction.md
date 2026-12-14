# 复现说明与证据使用

更新：2026-12-10。按组长“时间有限，不做重复实验”的要求，**独立环境安装及另一成员独立复现暂缓，不作为M1阻塞项；实际状态为未执行**。保留可复现材料，不虚称已经独立验证。

## 1. 范围与依据

[课程要求摘录](https://github.com/Nine-peng/minicpm-course-docs/blob/06044ebd5b65a8acd2c30d0d26d9c84e95139a74/docs/requirements.md)要求构建/运行脚本、测试、README和版本记录；现有摘录没有列出M1必须由另一成员重装环境并复跑。独立复现原为本组额外安排，本次调整不声称修改教师要求。若教师另有明确要求、出现无法解释的环境问题，或新机器加入正式比较，再补对应验证；不自动给M4安排一次全量重跑。

以下内容保持齐备：固定模型/tokenizer revision、精确依赖、安装说明、实际命令、输入与配置哈希、代码SHA、原始JSONL、校验结果和可重建统计。安装说明见核心 `course/environment-setup.md` 和 `course/requirements-m0-lock.txt`，本机环境见 [environment-A.md](https://github.com/Nine-peng/minicpm-course-docs/blob/06044ebd5b65a8acd2c30d0d26d9c84e95139a74/docs/environment-A.md)。复用现有环境及缓存，不因进入M1重新安装或升级。

## 2. 已有证据入口

| 证据 | 入口 | 如何使用 |
| --- | --- | --- |
| M0兼容性与评审 | [M0评审](https://github.com/Nine-peng/minicpm-course-docs/blob/06044ebd5b65a8acd2c30d0d26d9c84e95139a74/meetings/M0-selection-review.md) | 不重跑九组 |
| M1真实联调 | [validation](https://github.com/Nine-peng/minicpm-course-docs/blob/06044ebd5b65a8acd2c30d0d26d9c84e95139a74/logs/m1-validation/20261208/README.md) | 接口未变直接复用 |
| 正式性能与质量失败记录 | [E00记录](https://github.com/Nine-peng/minicpm-course-docs/blob/06044ebd5b65a8acd2c30d0d26d9c84e95139a74/logs/m1-e00/20261209/README.md) | 历史性能记录及旧协议 0/520 记录 |
| B自测/CUDA审阅 | [审阅记录](https://github.com/Nine-peng/minicpm-course-docs/blob/06044ebd5b65a8acd2c30d0d26d9c84e95139a74/logs/m1-b-selftest-review/20261209/README.md) | 新增3项CPU通过；1192条旧CUDA记录核对通过，无需新GPU验证 |

历史E00实际执行SHA是 `9fd1b778cf1e8698bea916a2d4e3e99ae63f3c6c`；后续集成B的1a9fd3e和文档提交不改变这个事实。原始目录内 `preparation.json` 的 model_executed=false 只描述准备阶段，运行结果以JSONL与退出码为准。

## 3. 离线重建，不运行模型

原始数据、C汇总和紧凑汇总已经保存，阅读结果不需要再执行校验。确需修改统计或重建时，在资料仓库根目录可执行：

```powershell
python data/processed/m1-e00/20261209/rebuild.py
```

该脚本只读取归档JSONL，不需要CUDA或模型权重；结果写入同目录compact-summary.json。逐请求C汇总已随原始目录保存，当前5轮性能数据无需重新生成。若派生新的token指标，保存到新的文件并说明规则，不覆盖历史原始记录。离线重建不冒充独立环境/模型复现。


## 4. M4 读取和复算

M1 的旧质量协议已由 v3 受限单 token 协议替代，正式基线为 133/520。两版记录均保留用于追溯。M2 单项与 M3 组合正式结果已归档。

- [M2 结果与证据](https://github.com/Nine-peng/minicpm-course-docs/blob/docs/m4-tasks/docs/m2-results-and-metrics.md)
- [M3 E06 配置、JSONL、退出码与比较输出](https://github.com/Nine-peng/minicpm-course-docs/tree/c0c12af/logs/m3-e06/20261213)

在与记录兼容的核心仓库中读取已有记录。以下命令只做离线复算，变量指向归档中的实际文件。

```powershell
python -B -m course.scripts.summarize_m1_records $record
python -B -m course.scripts.compare_m2 $baseline $m2Record
python -B -m course.scripts.compare_e06 $e06Record --docs-root $docsRoot
```

需要新测量时使用实际执行版本及冻结快照，在新输出目录运行。同机比较需核对工作负载、设备、计时和事件口径。现成结果的读取和复算无需加载模型。
