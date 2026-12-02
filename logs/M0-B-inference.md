# 实验日志：M0-B-cache-batch-smoke

- 日期 / 操作者 / machine_id：2026-12-02 / 实现人：童晓涵（B）；执行人：彭丽诚（A）；适配与量化分支：A（Codex 协助）/ 实现环境 `personal-laptop-02`，执行环境 `local-laptop-01`
- 问题与假设：同一推理入口能否接收 A 返回的三种精度模型对象，并正确执行缓存开/关与 batch=2；假设 batch 输出与 request_id 一一对应，关闭缓存的路径可执行、无异常
- 核心仓库 commit / 资料仓库版本：执行 commit `429527cd6a19521336b51d4bece847f307e4cd9b`（分支 `test/m0-b-local-validation`，已发布；包含 B 代码提交 `3360671`），加载器对应 `feat/m0-model-loader` 的 `bcf9eb103bd99f0dc30aa70d56d3bfe097a92881` / 本文件所在分支
- 模型、后端及环境记录链接：[environment-B](../docs/environment-B.md)、[environment-A](../docs/environment-A.md)；`openbmb/MiniCPM5-1B`，model 与 tokenizer revision 均为 `ac83f813ba7da263c51a9f3ec37c2072597e54af`
- 配置路径 / 配置 SHA256 / 数据 source_id：`course/configs/m0-fp16.json`、`m0-int8.json`、`m0-nf4.json`（FP16 配置 SHA256 `37ffecf4…b8a2`）/ 输入 `course/benchmarks/prompts.smoke.jsonl`（smoke-001/002/003）
- 完整命令与工作目录：见第 3 节
- 同机 baseline_run_id / 唯一变化变量：M0 冒烟不适用（不进入正式性能汇总）
- 基线与优化的机器及控制条件一致性检查：不适用；本阶段只验证可执行性与输出正确性
- 预热 / 重复数 / 计时与内存采样口径：M0 不预热、不重复、不做性能计时；`elapsed_ms` 为原模块诊断数据，不得用于计算加速比。每次加载额外做一次单 token forward 探测实际 KV Cache（功能检查，不是预热）
- 原始数据、输出、错误日志路径及校验值：`logs/m0-b-smoke-2.jsonl`（24 条请求结果，随交付包回传）；终端输出 `terminal-output.log`；归档校验见交付包 `sha256.json`
- 结果摘要（含单位、样本数、离散程度）：**9/9 组通过**，24 条请求结果，单次运行，无重复测量，不做离散统计（见第 4 节）
- 正确性与质量检查：见第 5 节，全部通过，质量项单列且不据此判通过
- 失败、OOM、异常和排除原因：本次无失败、无 OOM、无 fallback warning；仅有一条 transformers 弃用提示（`past_key_values`/`cache_params` → `cache`），不影响结果
- 解释、局限与下一步：见第 7 节；九组证据满足 B 的最小运行链路检查，整体 M0 仍待三人评审与配置冻结
- 审阅人 / 对应 PR：彭丽诚 / 核心 `feat/m0-inference-smoke`、资料 `docs/m0-b-evidence`

## 1. 目的与范围

M0-B 要证明三件事，不证明“优化更快”：

1. 同一个 `run_inference` 能接住 A 返回的三种精度模型对象；
2. 缓存开关确实传入后端（未生效要记录 warning，不能当作已关闭）；
3. batch=2 时 padding、attention mask、EOS、输出数量与 request_id 映射正确，不丢请求、不错配。

范围外：吞吐对比、batch=4、长度分桶、静态/改进缓存、端到端联合性能。

## 2. 接口与加载器前提

```text
load_model(config) -> model, tokenizer, meta            # A 实现
run_inference(model, tokenizer, requests, config,
              cache_enabled=bool, batch_size=int)       # B 实现
```

A 的加载器要求完整配置（`device`、`model_id`、`model_revision`、`tokenizer_revision` 等），缺 `device` 会直接 `KeyError`；要求显式 CUDA 设备并拒绝 CPU 回退，加载后校验实际参数设备与浮点 dtype。因此 B 的冒烟脚本读取 `course/configs/m0-*.json`，在完整配置上覆盖 `precision`，未修改 A 的加载器。

代码一致性：本轮执行的 `inference.py` / `smoke_inference.py` 与 B 提交 `3360671` 中的适配版逐字节相同，A 未再修改，因此“实际运行的代码 = 仓库中的代码”。

## 3. 执行命令

工作目录 `D:\Homework\COA project\MiniCPM`，使用 `.venv-m0`，仅用已缓存权重，无额外下载：

```powershell
$env:HF_HOME = "D:\Homework\COA project\.hf-cache"
$env:HF_HUB_OFFLINE = "1"
$env:TEMP = "D:\Homework\COA project\.m0-setup\tmp"
$env:TMP = $env:TEMP
..\.venv-m0\Scripts\python.exe -X utf8 -u -m course.scripts.smoke_inference `
  --precisions fp16,int8,nf4 `
  --out logs/m0-b-smoke-2.jsonl
```

运行环境：torch 2.10.0+cu128、transformers 5.24.1、bitsandbytes 0.50.2、accelerate 1.16.0、CUDA runtime 12.8、NVIDIA GeForce RTX 5060 Laptop GPU、模型类 `LlamaForCausalLM`、输入设备 `cuda:0`、浮点参数 `torch.float16`。生成上限 32、`do_sample=false`、非思考 chat template。

## 4. 结果

| # | precision | cache | batch | 请求 | prompt token | 新生成 token | 停止原因 | 结论 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | fp16 | on | 1 | 001 / 002 / 003 | 23 / 24 / 21 | 28 / 2 / 32 | eos / eos / max_new_tokens | 通过 |
| 2 | fp16 | off | 1 | 001 / 002 / 003 | 23 / 24 / 21 | 28 / 2 / 32 | eos / eos / max_new_tokens | 通过 |
| 3 | fp16 | on | 2 | 001 / 002 | 23 / 24 | 28 / 2 | eos / eos | 通过 |
| 4 | int8 | on | 1 | 001 / 002 / 003 | 23 / 24 / 21 | 24 / 2 / 32 | eos / eos / max_new_tokens | 通过 |
| 5 | int8 | off | 1 | 001 / 002 / 003 | 23 / 24 / 21 | 24 / 2 / 32 | eos / eos / max_new_tokens | 通过 |
| 6 | int8 | on | 2 | 001 / 002 | 23 / 24 | 24 / 2 | eos / eos | 通过 |
| 7 | nf4 | on | 1 | 001 / 002 / 003 | 23 / 24 / 21 | 32 / 2 / 32 | max_new_tokens / eos / max_new_tokens | 通过 |
| 8 | nf4 | off | 1 | 001 / 002 / 003 | 23 / 24 / 21 | 32 / 2 / 32 | max_new_tokens / eos / max_new_tokens | 通过 |
| 9 | nf4 | on | 2 | 001 / 002 | 23 / 24 | 32 / 2 | max_new_tokens / eos | 通过 |

`cache=off` 且 `batch=2` 按 M0 范围跳过（3 个组合），脚本打印 skip 并记录。所有组合输出非空、ID 映射一致、无 error 或 fallback warning。batch=2 每组均有 1 个真实左 padding token，第二条均回答 `42`、生成 2 token 后 EOS，padding 未计入生成长度。

量化核验（来自 `meta`）：INT8 与 NF4 各有 **168 个** bitsandbytes 量化线性层；INT8 为 `Linear8bitLt`、权重 `torch.int8`、`llm_int8_threshold=6.0`、CPU offload false、`has_fp16_weight=false`；NF4 为 `Linear4bit`、存储 `uint8`、`quant_type=nf4`、`compute_dtype=torch.float16`、`double_quant=false`。非量化模块（Embedding、RMSNorm 等）仍为 FP16、位于 `cuda:0`。三种精度探测到的 KV Cache 均为 `torch.float16`、`cuda:0`。

## 5. 正确性检查清单

- [x] 同一 `run_inference` 接收 A 的 model/tokenizer，未重复实现加载或量化
- [x] 输出条数 = 输入条数；`request_id` 集合与输入一致
- [x] batch=2 两条输出分别对应各自 prompt（001 为缓存解释，002 为 `42`）
- [x] `padding_side == "left"`，batch=2 的 attention mask 中存在 0（每组 1 个 padding token）
- [x] 提前 EOS 记为 `eos`，达到上限记为 `max_new_tokens`
- [x] 缓存关闭路径可执行；三种精度的 cache=on/off 输出、token 数、停止原因完全一致
- [x] 单条与批量共有的请求（001/002）输出、token 数、停止原因完全一致
- [x] 未把补齐 token 计入生成长度（batch=2 的 002 均为 2 token）
- [x] 跨精度输出差异如实保留，不要求逐字相同
- [ ] 质量未评测：FP16 第一条仍含中英混杂“较 soon”，NF4 第一条达到 32-token 上限而截断；功能通过不等于质量通过，留待 M1 质量评测

## 6. 失败与限制

1. 本次运行无失败、无 OOM、无异常回退。加载器对 `int8`/`nf4` 的显式支持已补齐，未再出现 `ValueError`。
2. 终端出现一条 transformers 弃用提示：`past_key_values`/`cache_params` 已弃用，应改用 `cache`。它来自库内部调用，不是 B 的 `use_cache` 参数未生效；缓存开/关的输出差异已证明开关确实生效。后续升级 transformers 时需复查该接口。
3. `elapsed_ms` 为诊断计时，单次运行，不能作为性能数据，不计算加速比。
4. 证据链：执行 commit `429527c` 已发布到 `test/m0-b-local-validation`；本轮 JSONL 原样保留了运行开始时“仅有未跟踪 logs/ 旧结果”的工作区状态。
5. 早前一次 FP16-only 运行（commit `3360671`）因加载器当时只实现 FP16 而只覆盖 3 组，该次结果与本轮不混用。

## 7. 结论与下一步

**M0-B 结论：九组全部通过。** 三种精度可共用同一推理入口；缓存开关在三种精度下均生效且输出一致；batch=2 的 padding、attention mask、EOS、输出数量与 request_id 映射均正确。

这不等于整体 M0 通过。剩余事项：

1. 三人评审：A 审 B、B 审 C、C 审 A；B 需评审 A 的加载器分支与本轮证据。
2. 配置冻结：模型/tokenizer revision、依赖版本、量化参数、提示模板、设备分配写入 M0 评审记录（`meetings/M0-selection-review.md`）。
3. M1 范围确认：预热 2 次、至少 5 次重复、TTFT 与内存采样口径、正式输入长度 128/512/1024。
4. 质量风险登记：FP16 的“soon”混杂、NF4 的 32-token 截断，进入 M1 质量评测观察项。
