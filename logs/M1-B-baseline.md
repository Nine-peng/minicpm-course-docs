# 实验日志：M1-B 默认推理入口与生成事件

- 日期 / 操作者 / machine_id：2026-12-08 / 实现人：童晓涵（B）/ 实现环境 `personal-laptop-02`（无 CUDA）；GPU 验证由 A 在 `local-laptop-01` 借机执行
- 问题与假设：E00 需要稳定的单请求入口，并给 C 提供可复核的 TTFT / 解码吞吐事件；假设在 `generate` 上挂只读事件回调不改变输出与停止行为
- 核心仓库 commit / 资料仓库版本：`fac81a0`（`feat/m1-inference-baseline`）；上一版 `3ed7508` 的 CPU 时钟事件已按 A 的审阅意见替换
- 模型、后端及环境记录链接：`openbmb/MiniCPM5-1B` revision `ac83f813ba7da263c51a9f3ec37c2072597e54af`；执行环境 [environment-A](../docs/environment-A.md)
- 配置路径 / 配置 SHA256 / 数据 source_id：`course/configs/m1-e00.validation.json`（A 提供）；本日志只新增事件参数，不改生成参数
- 完整命令与工作目录：见第 3 节
- 同机 baseline_run_id / 唯一变化变量：validation 阶段，不适用；不产生正式性能数据
- 基线与优化的机器及控制条件一致性检查：不适用（未做正式测量）
- 预热 / 重复数 / 计时与内存采样口径：见第 4 节
- 原始数据、输出、错误日志路径及校验值：A 的 validation 证据在资料仓库 `logs/m1-b-events-validation/20261208/`（6 条请求、294 个事件）；该次为旧版 CPU 时钟事件，不能作为正式 TTFT
- 结果摘要（含单位、样本数、离散程度）：CPU 单元测试 11/11；A 复用 E00 证据核对 1192 条请求，事件步数与生成步数全部一致、无 CPU 回退；`sync_total_ms` 中位数 0.082–0.083 ms（范围 0.050–0.578 ms）
- 正确性与质量检查：见第 5 节
- 失败、OOM、异常和排除原因：无失败；事件时点问题已修订，见第 4、7 节
- 解释、局限与下一步：见第 8 节
- 审阅人 / 对应 PR：彭丽诚 / 核心 `feat/m1-inference-baseline`、资料 `docs/m1-b-baseline`；同时审阅 C 的 PR #3

## 1. 目的与范围

M1-B 固化 E00 默认路径（FP16、默认缓存开启、batch=1、确定性），并给 C 提供首/末 token 事件与 token 数、明确停止原因。不涉及吞吐优化、静态缓存、长度分桶（M2/M3）。

## 2. 默认路径与事件实现（2026-12-08 修订）

```text
run_inference(model, tokenizer, requests, config,
              cache_enabled=True, batch_size=1,
              capture_events=True, event_mode="auto")
```

`event_mode`：`auto`（有 CUDA 用 CUDA Event，否则 CPU 时钟）/ `cuda` / `cpu` / `off`。

**时点**：改用 `StoppingCriteria`——它在 token 已写入 `input_ids` 之后被调用，即“该 token 已选定”；不再是 `logits_processor` 的“选 token 之前”。

**同步**：GPU 上每步只 `cuda.Event(enable_timing=True).record()`，**不做逐步 synchronize**；生成结束后 `torch.cuda.synchronize()` 一次，再用 `elapsed_time` 反算各步毫秒。这样时间戳落在 GPU 时间线上，避免 CPU 时钟测到“入队时刻”的问题，也不引入逐步停顿。

**退回**：后端不接受 `stopping_criteria` 时，退回 `logits_processor` 记录 CPU 时钟，`event_source="cpu_clock_unsynchronized"` 并在 `warnings` 说明——该模式不能当作正式 TTFT/解码吞吐。

每请求返回：

| 字段 | 说明 |
| --- | --- |
| `request_id` / `status` / `text` | 映射与输出，`status=ok/error/missing` |
| `prompt_tokens` | 输入真实 token 数（不含 padding） |
| `generated_tokens` | 生成 token 数，含终止 EOS，不含输入与 EOS 后补齐 |
| `stop_reason` | `eos` / `max_new_tokens` / `empty` / `error` / `unknown` |
| `ttft_ms` | 首 token 选定完成（GPU 侧）− 输入已就绪；不含分词与加载 |
| `request_latency_ms` | 末 token 选定完成 − 输入已就绪 |
| `decode_tokens_per_s` | `(生成数-1)*1000/(末-首)`；单 token 为 `None` |
| `event_source` | `cuda_event` / `cpu_clock_unsynchronized` / `none` |
| `token_events` | 每 token 时点（`index`, `time_ms`） |
| `tokenize_ms` | 编码耗时，单独给出 |

返回体另有 `event_source`、`sync_total_ms`（一次同步的耗时）与 `batch_checks[].event_steps / generated_steps`，用于核对“事件数 = 生成步数”。

## 3. 命令

```powershell
# 单元测试（CPU、假模型，不需要 GPU）
python -m unittest course.tests.test_inference_events -v

# 真实 validation（A 在 local-laptop-01 借机执行；实现人 B / 执行人 A）
python -m course.scripts.run_experiment course/configs/m1-e00.validation.json `
  --output logs/m1-b-events-2.jsonl
python -m course.scripts.validate_m1_records logs/m1-b-events-2.jsonl
```

配置需允许 `event_mode`（本版默认 `auto` 即 CUDA Event）。若 C 的 contract 尚未放行事件字段，先用第 8 节的对齐表协商，不绕过校验。

## 4. 计时口径（需 C 确认）

- 起点：输入张量就绪、进入 `generate` 之前（CUDA start event），**不含分词、模型加载、C 的调用前开销**；分词耗时由 `tokenize_ms` 单独给出。
- 首 token：首个 token 写入 `input_ids` 之后（stopping criteria 触发点）在 GPU 时间线上的时刻，含 prefill。
- 末 token：末个 token 选定完成；不含之后的 decode 与字符串拼接，因此会比 C 的 `call_wall_ms` 略小，属预期。
- 单 token 输出没有首到末间隔，解码吞吐为 `None`，不除以 1 硬算。
- 观测开销：每个生成步一次 `cudaEventRecord`（微秒级、非阻塞），生成结束后一次 `synchronize`（其耗时记入 `sync_total_ms`）。相对 128 token、数十毫秒级生成可以忽略，但 A 的重跑需记录 `sync_total_ms`；如需量化，可另跑一次 `event_mode=off` 对照，只比较 `call_wall_ms`，不混入正式样本。
- 诊断字段边界：`Result.elapsed_ms` 从**进入 `run_inference`** 起累计，batch>1 时包含之前批次，因此不是单请求耗时；`Result.batch_elapsed_ms` 只覆盖本批（编码+生成）。两者仅供排查，不得作为 E00 的请求延迟或吞吐来源；正式值只用 `request_latency_ms` / `ttft_ms` / `decode_tokens_per_s`。

## 5. 正确性检查

- [x] EOS 提前结束：生成数含终止 token（`5,6,2` → 3），`stop_reason=eos`
- [x] 达到上限：`stop_reason=max_new_tokens`，生成数等于上限
- [x] 单 token：解码吞吐为 `None`，不伪造
- [x] batch=2：左 padding、`padding_tokens=1`、两条 request_id 与输出一一对应
- [x] 空输出：`status=error`，错误信息非空
- [x] 事件不改变输出、生成数与停止原因；关闭事件时无回调
- [x] 事件步数与生成步数一致（`event_steps == generated_steps`）
- [x] 后端拒绝 `stopping_criteria` 时退回并被标记，不冒充正式计时
- [x] batch=2 两行 EOS 提前程度不同：事件按本行长度截断（2 条 vs 4 条），首 token 时点一致、末 token 时点不同
- [x] 后端拒绝 `use_cache` 时明确失败：`status=error`、错误含 `use_cache`，不静默回退成无缓存运行
- [x] 诊断计时边界：`elapsed_ms` 自进入 `run_inference` 累计（batch>1 含之前批次），`batch_elapsed_ms` 只含本批；都不是正式计时来源
- [x] 真实模型上 CUDA Event 可用、事件计数与生成步数一致；`sync_total_ms` 量级见第 6.1 节

## 6. 已完成的 GPU validation（旧版事件）

A 于 2026-12-08 在 `local-laptop-01` 跑通一次：6 条请求全部成功，294 个事件，事件数与生成 token 数一致，输出与停止原因同此前一致。证据在 `logs/m1-b-events-validation/20261208/`。

**该次使用的是旧版 `logits_processor` CPU 时钟**，时间戳取在选 token 之前且没有 GPU 同步，因此其中的 TTFT/解码吞吐不能作为正式数据。

## 6.1 集成后核对（2026-12-10，复用 E00 证据）

A 已接入 `1a9fd3e`；CUDA 记录与同步逻辑未变，因此复用已有 E00 证据，没有新增 GPU 实测：

- 1192 条请求全部满足 `event_steps == generated_steps`；
- 无 CPU 回退（`event_source` 均为 `cuda_event`）；
- `sync_total_ms` 中位数 0.082–0.083 ms，范围 0.050–0.578 ms。

**解释边界**：`sync_total_ms` 只是生成结束后一次 `synchronize` 的等待时间，**不代表全部观测开销**；每步一次 `cudaEventRecord` 的入队开销没有单独测量。因此不能据此宣称“观测开销可忽略”，只能说末尾同步在亚毫秒级；如需完整开销，须另跑 `event_mode=off` 对照（比较 `call_wall_ms`），且不进正式样本。

## 7. 失败与限制

1. 本机无 CUDA、无 transformers/bitsandbytes，真实模型只能借 A 的机器验证。
2. CUDA Event 记录的是 GPU 时间线，但 stopping criteria 的调用本身在 CPU 侧；若后端把采样与 criteria 调用错位（例如异步采样），时间点会有偏差。现有 1192 条证据中事件步数均与生成步数一致，未暴露该问题。
3. 事件仍不是 kernel 级计时，不能用于 profiler 级分析；E00 只要求请求级 TTFT/解码吞吐。
4. 观测开销只测得末尾同步段（亚毫秒级），逐步 `cudaEventRecord` 的入队成本未单独量化。

## 8. 与 C 的字段与统计对齐

| B（Result） | C 记录字段 | 说明 |
| --- | --- | --- |
| `ttft_ms` | `ttft_ms` | 无事件时 `None` + reason |
| `request_latency_ms` | `request_latency_ms` | 同上 |
| `decode_tokens_per_s` | `decode_tokens_per_s` | 单 token 为 `None`，不计入均值 |
| `stop_reason` | `finish_reason` | 建议直接存 `stop_reason` 原名 |
| `event_source` | `token_timing_reason` | `cuda_event` / `cpu_clock_unsynchronized` / `none` |

统计：三项指标随每请求重复样本进入 `mean/median/stdev/n`；`decode_tokens_per_s` 为 `None` 的样本不参与该指标统计但保留行；轮级吞吐用 `sum(generated_tokens)/sum(latency)` 并注明是聚合值，不与单请求字段同名混用。

## 9. 下一步

M1-B 的实现与自测已完成，不需要再占用 GPU。剩余事项：

1. C 的 `records.py` 放行事件数值、`METRICS` 纳入 TTFT/解码吞吐后，用这次 E00 证据重新校验（不需要重跑模型）。
2. C 冻结正式输入/质量集与测法后，A 跑正式 E00；B 不再参与重复验证。
3. 若后续要量化观测开销，另跑一次 `event_mode=off` 对照，并在日志中单列，不混入正式样本。
