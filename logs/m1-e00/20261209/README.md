# local-laptop-01 E00：2026-12-09

执行人：A 彭丽诚（Codex 协助）。加载/配置：A；推理与 CUDA 事件：B；测量、数据和评分：C。A 按组长决定统一审阅。状态：**性能有限指标 E00 完成；质量运行完成但 520/520 输出格式无效，质量基线待修订。M1 未整体验收。**

## 版本与冻结范围

实际执行核心 commit：`9fd1b778cf1e8698bea916a2d4e3e99ae63f3c6c`，分支 `run/m1-e00`。接入 C `ac80548e6b61e135b2757a53b769c5ccbaf1044c` 与 B `fac81a0834cce73d6cb91674772ee87e8fa2c7b4`；A 集成修复事件序列化、计时边界说明、NFKC 评分归一化和逐题 subject。已有 11 项评分/契约测试与新增 1 项 NFKC 测试通过，不重复 M0 或旧 validation。

本轮冻结说明见核心 `course/m1-e00-freeze.md`。性能采用 C 实际交付的 WikiText-2 raw **train** 96 条，自然长度、英文续写，非早期拟议的 test/128、512、1024 分桶。固定 tokenizer 实际长度 72–523。质量为 C-Eval test 52 学科各 10 题，共 520 题，长度 65–329；这是固定子集成绩，不是官方全量 C-Eval 成绩。来源版本、许可、预处理、字节哈希见归档 manifest；数据许可与代码许可分别保留。

两类运行均 FP16、cuda:0、batch=1、use_cache=True、seed=42、非思考、确定性生成，模型/tokenizer revision `ac83f813ba7da263c51a9f3ec37c2072597e54af`。性能上限 64 新 tokens，2 轮全数据预热 + 5 轮全数据测量（192 + 480 请求）；质量上限 8 新 tokens，0 预热 + 1 轮（520 请求）。EOS 正常停止，含终止 token 计数，输入不截断。

质量先 NFKC，再严格提取单一 A/B/C/D 或“答案：A”“最终答案：A”；解释、冲突和其他不匹配文本无效。推理失败与无效答案均记 0 分，分母固定 520，不人工改输出。

## 环境与指标边界

用户确认接电后，启动前实测 ACLineStatus=1，Windows 平衡电源方案；RTX 5060 Laptop GPU，驱动 591.44，GPU 启动前空闲。torch CPU 线程 1，RSS 采样间隔 10ms。复用既有虚拟环境/权重缓存，离线运行；未关闭桌面后台程序，没有宣称实现严格恒温或固定 GPU 时钟。性能与质量串行，不并发占用 GPU。

正式统计 `call_wall_ms`（同步 B 调用，包含 B 内分词、生成及输出解码）、实际 tokens / 调用时间、进程 RSS 采样峰值、CUDA allocated/reserved 峰值。排除模型加载、loader 探测和显式预热；峰值包含驻留权重。轮次吞吐为该轮总 tokens / 总调用时间，不是各请求吞吐的算术平均，也不是整段脚本端到端吞吐。

B 的 token 写入后 CUDA Event、事件来源及 `sync_total_ms` 保留为诊断数据。正式 `ttft_ms`、`request_latency_ms`、`decode_tokens_per_s` 仍为 null；`sync_total_ms` 只表示 B 末尾同步等待，不等于全部观测开销。此次属于有限指标的 E00，不能据此认定 M1 全部验收。

## 执行与复核

核心仓库根目录运行，Python 为 `D:\Homework\COA project\.venv-m0\Scripts\python.exe`。缓存 `D:\Homework\COA project\.hf-cache`，`HF_HUB_OFFLINE=1`；临时目录 `.m0-setup/tmp`。先使用 `prepare_m1_run` 将正式模板、原字节输入、当前 HEAD 和实际条件绑定到两个新目录：

```powershell
$python = '..\.venv-m0\Scripts\python.exe'
$root = 'course/results/m1-e00-ac-20261209'
# performance 完成后才执行 quality；已经执行的命令不需要再跑。
& $python -X utf8 -m course.scripts.run_experiment "$root/performance/config.json" --output "$root/performance/records.jsonl"
& $python -X utf8 -m course.scripts.validate_m1_records "$root/performance/records.jsonl"
& $python -X utf8 -m course.scripts.summarize_m1_records "$root/performance/records.jsonl"
& $python -X utf8 -m course.scripts.run_experiment "$root/quality/config.json" --output "$root/quality/records.jsonl"
& $python -X utf8 -m course.scripts.validate_m1_records "$root/quality/records.jsonl"
& $python -X utf8 -m course.scripts.summarize_m1_records "$root/quality/records.jsonl"
```

实际执行完整 stdout/stderr 重定向至各自 `console.log`，立即保存退出码；校验输出保存 `validation.log`，汇总保存 `summary.json`。每类运行前保存电源方案和 GPU 快照，运行后保存 GPU 快照；另存接电状态记录。原始目录内 `preparation.json` 的 `model_executed=false` 描述准备阶段，不是实际运行结论。执行结论依据 `records.jsonl` 和退出码。

## 结果

两类运行退出码与校验退出码均为 0。性能 192 条预热 + 480 条正式请求、质量 520 题全部推理成功，所有 1192 条请求的事件来源均为 cuda_event，事件数与生成 token 数逐条一致，无 CPU 事件回退。性能 96 个请求在 5 轮中的输出、token 数和停止原因相同。

| 项目 | 结果 |
| --- | --- |
| 性能 run_id | `87b8c48aa1c64bd38db2787d44bfaa70` |
| 质量 run_id | `8b359a907c1b4d028957fa47010c110b` |
| 每轮吞吐均值 / 中位数 / 样本标准差 | 17.048 / 17.033 / 0.165 tokens/s，5 轮 |
| 每轮平均调用耗时的均值 / 中位数 / 标准差 | 3723.83 / 3726.74 / 36.00 ms，5 轮；含分词、生成、解码 |
| 正式请求数 / 实际生成 tokens | 480 / 30470 |
| 正式请求停止原因 | 465 次达到 64 tokens 上限，15 次 EOS |
| 正式阶段最大 RSS / CUDA allocated / reserved | 1860.28 / 2144.91 / 2180.00 MiB |
| 质量正确数 / 固定分母 | 0 / 520（严格格式评分） |
| 质量有效 / 无效 / 推理失败 | 0 / 520 / 0 |

质量所有输出均达到 8 tokens 上限。例：`ceval-accountant-22` 输出“这道题考察的是关于非上市公众”。这说明本轮回答协议不可用，**不是模型的学科知识准确率为零的证据**。程序/数据契约校验通过不等于质量基线合格。逐题答案和判定原样保留，没有放宽旧评分或选择性删题。

检查 B 编码与实际缓存模板，enable_thinking=False 已传入且有相应模板分支；目前不能归因于非思考参数被丢弃。当前质量模板退回 draft_not_runnable，既有静态配置校验已确认拒绝它（未加载模型）。仅增加输出长度仍不能保证解释文本符合严格 fullmatch；下一步修订协议后做少量题验证，再补全量质量。性能不因质量格式问题重复执行。

`sync_total_ms`：性能含预热合计 59.513ms，其中正式部分 43.178ms；质量 46.098ms。仅为 B 末尾同步等待，不是全部观测开销。

### 原始交付与离线重建

- [性能 JSONL](../../../data/raw/m1-e00/20261209/performance/records.jsonl)、[质量 JSONL](../../../data/raw/m1-e00/20261209/quality/records.jsonl)：C 可直接接收。
- [原始归档目录](../../../data/raw/m1-e00/20261209/)：包括实际配置、输入、完整终端、退出码、校验输出、C 汇总、环境、manifest、长度表、历史冻结说明和 SHA256 清单。preflight-before-AC.json 是此前电池阶段的 tokenizer 检查，power-status.json 是本轮接电记录，不混淆时间。
- [紧凑汇总](../../../data/processed/m1-e00/20261209/compact-summary.json)：每轮、逐学科、无效数及事件审计；[rebuild.py](../../../data/processed/m1-e00/20261209/rebuild.py) 可离线重建，无需 GPU。
- 性能 JSONL SHA256：`2f386bcc3b94a2fd8d4c30ea76e3bf244b57a40134624e747f824ebcfb1f2b90`。
- 质量 JSONL SHA256：`18c01bee970c5bdaa96f83856388a66bdfedbe14dc3461f4ac851209569fbd05`。
- [核心 PR #7](https://github.com/Nine-peng/MiniCPM/pull/7)：集成及当前质量模板阻止重跑的修订。实际执行 SHA 始终为上面的 9fd1b77，不替换为后续文档/防误跑提交。

## 后续最少工作

1. C 先修订质量回答/评分协议，少量固定题确认可解析后交 A 补质量全量；本轮失败证据保留。另落实正式 token 指标契约，复用原始 CUDA 事件可重建的部分，只有实现或计时边界改变才补相应实测。
2. B 行为测试交付已完成并接入：1a9fd3e，A仅补新增3项CPU测试，复用原始CUDA记录核对事件与同步等待，见[审阅结果](../../m1-b-selftest-review/20261209/README.md)。无需B再借GPU或重复本次实验。
3. 2026-12-10更新：独立环境安装/另一成员独立复现暂缓，未执行，不作为M1阻塞项；保留复现材料，已有5轮性能不重复。仅因教师另有要求、新机器或运行行为变化、异常/证据缺口才补受影响部分。
4. A 汇总未测指标的影响与 PR 集成状态，完成 M1 验收后再进入需要正式比较的优化实验。
