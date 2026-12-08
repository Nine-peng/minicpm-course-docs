# M1 A：基线准备与执行记录

2026-12-08最新补充：完成运行目录准备工具及独立性能/质量配置草案，4项针对性测试和一次无模型准备演练通过，见[记录](m1-a-run-preparation/20261208/README.md)。未新增GPU运行，B/C尚无新提交；正式E00仍待输入、质量集与事件口径冻结。

更新：2026-12-08（Asia/Shanghai）。负责人 A 彭丽诚，Codex 协助执行。状态：**M0 已通过，M1 统一 validation 已通过；正式 E00 性能/质量尚未执行**。下文旧日期段落保留历史过程，以本页最新状态与末节为准。

## 已完成的本机准备

- 复用 M0 三种精度与九组证据，不重跑模型或 GPU 运算检查。
- 核对核心仓库未跟踪的两个原始 JSONL 与资料归档副本：SHA256 分别完全一致，保留本地原件，不重复归档。
- 逐项读取现有虚拟环境的安装元数据，与 requirements-m0-lock.txt 对比，全部锁定版本一致；未安装、升级或重建环境。原有 pip check 与 GPU 运算证据仍引用 M0 记录。
- 读取当次电源和 GPU 快照：已接电、平衡方案。GPU 利用率、温度和显存见原始快照；没有变更电源方案、终止进程或进行性能测量。
- 核心仓库新增 E00 配置草案与 A→B/C 交接说明。正式输入、质量评分、计时、重复单位及线程策略尚未冻结。

原始核对记录：[preparation.json](m1-a-preparation/20261204/preparation.json)。这只是准备快照，不是 E00 原始样本。安装元数据一致不等于验证了新的安装过程。

## C 核验 M0 的入口

| 材料 | 位置与范围 |
| --- | --- |
| 环境及原始 FP16 加载 | [M0 A 日志](M0-A-loader.md)，保留实际 HEAD 加未提交文件的历史说明 |
| B 的早期 FP16 三组及适配 | [FP16 借机记录](m0-b-local-validation/20261202-fp16/README.md)，实际 commit 3360671c53e03c5ea2c0f30b9196f1a189b78d75 |
| 完整三种精度九组 | [九组记录](m0-ab-nine-configs/20261202/README.md)，实际 commit 429527cd6a19521336b51d4bece847f307e4cd9b；目录含终端、JSONL、退出码、源码及逐项核验 |
| 环境与量化详情 | [environment-A.md](../docs/environment-A.md) |
| 整体评审 | [评审模板](../templates/m0-review.md)，待 C 核验、三人形成真实结论，不代签 |

实现归属：A 负责 loader，B 负责 inference/smoke_inference，A 借机执行；原先接口/GPU 输入/EOS 等适配由 A 在 Codex 协助下完成，历史日志保留。过去的执行 SHA 不替换成当前准备分支或未来合并 SHA。

## 分支与交付

- 核心准备分支：prep/m1-a-baseline，起点 bcf9eb103bd99f0dc30aa70d56d3bfe097a92881。
- 资料分支：docs/m1-a-baseline，起点 520c70b32ec08ebd09e40dce034c96f5c2519fc3。
- 核心交付：course/configs/m1-e00.draft.json、course/m1-a-handoff.md。草案不可作为正式命令输入，状态为 draft_not_runnable。
- 当前分支尚非 B/C 完整集成版本；本记录不宣称已合并或远端发布。

## 待完成（按依赖顺序）

- [x] C 核验 M0，三人确认通过；2026-12-08 A 转述 B/C 结论后补记。
- [ ] C 统一驱动已接入；仍需正式输入/质量集、事件及指标口径、正式轮次和线程策略冻结。
- [x] A 提供驱动实际接受的 validation 配置。正式性能/质量配置仍待输入和测法冻结。
- [ ] 另一成员进行一次独立环境安装与运行复现。
- [x] 一次真实 validation 通过，加载/探测在请求计时外、预热排除，内存采样范围已有说明。
- [ ] 本机正式 E00 原始性能/质量数据归档并通过 C 校验。
- [ ] A 审 B、C 审 A，另一成员复现，M1 评审完成。

在上述依赖满足前不运行重复冒烟或编造正式基准命令；没有修改加载器，因此本次不追加模型回归。

## 2026-12-04 C 交付后的继续推进

用户确认 C 交付位于 feat/m0-result-contract 与 docs/m0-review。已接入 C 校验器及 B 的实测适配版，本地核心集成 commit：59d7b2be518199ba7ffc3537ee9c08781335a130。仅为本地准备分支集成，不代表远端 main 已包含 B/C。

原九组证据转换为 C 接受的 21 个批次（24 请求），21/21 字段与日志存在性校验通过；不重跑模型、不改历史执行 commit。来源与结果见 [交接记录](m0-abc-contract/20261204/README.md)。已补齐 [M0 评审记录](../meetings/M0-selection-review.md) 的技术部分，最终三人确认保持待办。前述待办中的真实证据交接已完成，不再要求 C 重跑相同检查。

B 远端分支仍有早期实现，缺少 GPU 输入、非思考模板及 EOS 计数修正，因此采用已测适配版，不机械覆盖。C 当前只提供 M0 字段校验（固定 M0/32 tokens），尚非 M1 测量入口；当前远端分支清单未见 M1 实现。

后续执行精简为：一次集成 validation → 正式 E00 → 一次独立安装与运行复现。A/B/C 审阅按职责分工，不各自重跑整套。最终输入/质量集和测量契约明确后再解除 E00 草案标记。

本机 Git fetch/gh 网络因 github.com 与 api.github.com 解析失败，使用 GitHub 连接器读取固定 SHA 的文件；没有强制覆盖本地分支、合并远端 PR 或伪称已推送。新增本地集成等待网络恢复后发布。

## 2026-12-08：M0 验收登记与 M1 真实联调

A 在对话中确认 B、C 均已通过 M0，授权 Codex 补记；[M0 评审](../meetings/M0-selection-review.md) 已登记来源与日期，没有伪造本人签名。M0 全部收尾，九组不重跑。

接入 C 的 `feat/m1-measurement-baseline`（9b71a91a90a07ed023e1dc4a2240deb2aae99e9d），复用主线 A/B 实现，无运行代码修改。A 新增 `course/configs/m1-e00.validation.json` 并使用现有 .venv-m0/缓存执行一次统一联调；C 的5项契约测试通过。

真实 run_id：d63570a9063e4e89a11dcb91974f593c，运行退出0，3条warmup+3条validation全部成功，C校验通过，汇总排除预热。证据、配置、SHA256、完整终端和指标边界见 [运行归档](m1-validation/20261208/README.md)。本轮尚无 token 事件，TTFT/纯解码吞吐/独立请求延迟为空；没有把调用耗时冒充这些指标。

A 已完成当前能独立推进的加载/配置对接、一次统一 validation、证据归档与可执行复现说明。后续具体顺序：

1. C 固定正式性能输入与独立质量集，提交来源、许可、版本/哈希、预处理与评分；B/C 明确事件和同步调用的指标口径，三人冻结正式方法。
2. A 据此写独立 performance/quality 配置，绑定实际代码与输入；确认本机接电、电源模式、线程与后台负载后执行正式 E00。
3. C 校验和统计，另一成员在独立环境完成一次安装与运行复现，按分工完成 PR 审阅和 M1 验收。

不重复本次联调，除非后续接口/计时实现发生变化或出现异常。核心配置提交 b4a1fc4，已推送到 `feat/m1-a-integration`，见 [A 配置 PR #4](https://github.com/Nine-peng/MiniCPM/pull/4)，基于 [C 测量 PR #3](https://github.com/Nine-peng/MiniCPM/pull/3)。按分工 B 审 #3、C 审 #4；#3 合入后把 #4 的目标改为 main，再合入 A 配置。资料分支 `docs/m0-accepted-m1-start` 保存验收与实测证据，不把分支交付误写成 M1 已验收，也不声称这两个 M1 PR 已在 main。

## 2026-12-08：B 新增事件后的针对性借机验证

收到B的借机请求后，基于已有A/C集成接入B提交3ed7508；保留其推理实现，只补C runner原始事件的序列化。实际执行代码d2d9abca9656aa4c3cf15ed39dd67eb186988900。新validation 6/6请求成功，共294事件，原始事件数量与生成token数量一致；输出/停止与上一轮记录一致，未重跑M0。

[新JSONL及证据](m1-b-events-validation/20261208/README.md)已归档。审阅确认B使用的是token选择前、未逐步同步GPU的主机回调时间戳，不能直接当正式TTFT。B/C尚需确认并落实事件口径，当前原始值保留为diagnostic_only；正式指标为空。C的PR #3本次查询仍为9b71a91，没有新的正式数据集交付。本次未修改docs/m1-tasks.md。
