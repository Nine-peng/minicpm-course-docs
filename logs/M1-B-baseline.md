# 实验日志：M1-B 默认推理入口与生成事件

最新状态（2026-12-09，A统一审阅补记）：B交付核心1a9fd3e、资料60f0894已接收，核心接入run/m1-e00。B报告11/11 CPU假模型测试通过；A只补新增3项，3/3通过。既有E00的1192条CUDA请求逐条event_steps==generated_steps，sync_total_ms中位数0.082–0.083ms。事件记录与同步组件未变，本次复用旧执行版本证据，没有新GPU运行。详见[本轮审阅与数据](m1-b-selftest-review/20261209/README.md)。下文旧“待A重跑”已被此结果替代；正式token指标契约仍未完成，观测总开销未做on/off量化，不能声称可以忽略。A统一审阅，B不再承担审阅C的任务。

最新状态（2026-12-08，A/Codex借机补记）：真实GPU回调兼容性验证已通过，6/6请求、294事件、事件数与生成数一致。正式TTFT/解码计时仍待B/C修正确认，不能将本次成功解释为计时口径通过。见[借机证据和问题](m1-b-events-validation/20261208/README.md)。以下B原日志保留交付时状态，最新结果以末节为准。

- 日期 / 操作者 / machine_id：2026-12-08 / 实现人：童晓涵（B）/ 实现环境 `personal-laptop-02`（无 CUDA）；真实 GPU 验证待借 `local-laptop-01`
- 问题与假设：E00 需要一个稳定的单请求入口，并给 C 提供可复核的 TTFT / 解码吞吐事件；假设在 `generate` 上挂只读 `logits_processor` 不会改变输出与停止行为
- 核心仓库 commit / 资料仓库版本：分支 `feat/m1-inference-baseline`（本地，待推送）；基线包含 M0 适配版 `inference.py`
- 模型、后端及环境记录链接：`openbmb/MiniCPM5-1B` revision `ac83f813ba7da263c51a9f3ec37c2072597e54af`；执行环境同 A 的 [environment-A](../docs/environment-A.md)
- 配置路径 / 配置 SHA256 / 数据 source_id：复用 `course/configs/m1-e00.validation.json`（A 提供）；本日志只新增事件开关，不改生成参数
- 完整命令与工作目录：见第 3 节
- 同机 baseline_run_id / 唯一变化变量：M1 validation 阶段，不适用；不产生正式性能数据
- 基线与优化的机器及控制条件一致性检查：不适用（未做正式测量）
- 预热 / 重复数 / 计时与内存采样口径：见第 4 节；本阶段不做正式重复
- 原始数据、输出、错误日志路径及校验值：单元测试输出随终端保留；真实 run 待执行后补
- 结果摘要（含单位、样本数、离散程度）：CPU 单元测试 6/6 通过；真实 GPU validation 未执行
- 正确性与质量检查：见第 5 节
- 失败、OOM、异常和排除原因：无失败；事件回调后端兼容性未在 transformers 5.24.1 上实测，见第 7 节
- 解释、局限与下一步：见第 8 节
- 审阅人 / 对应 PR：彭丽诚 / 核心 `feat/m1-inference-baseline`、资料 `docs/m1-b-baseline`；同时审阅 C 的 PR #3

## 1. 目的与范围

M1-B 要做三件事：固化 E00 默认路径（FP16、默认缓存开启、batch=1、确定性）、给 C 提供首/末 token 事件与 token 数、明确停止原因。不涉及吞吐优化、静态缓存、长度分桶（M2/M3）。

## 2. 默认路径与接口

```text
run_inference(model, tokenizer, requests, config,
              cache_enabled=True, batch_size=1, capture_events=True)
```

- 直接接收 `load_model()` 返回的 model/tokenizer；不复制加载、量化代码。
- 默认 `cache_enabled=True`、`batch_size=1`、`do_sample=False`、非思考 chat template。
- 后端不接受 `use_cache` 或 `logits_processor` 时，逐项退回并把原因写入 `warnings`；不会一边回退一边声称执行了目标配置。
- `capture_events=False` 时不装回调，`ttft/decode/request_latency` 全为 `None`，`event_source="none"`。

每请求返回：

| 字段 | 说明 |
| --- | --- |
| `request_id` / `status` / `text` | 映射与输出，`status=ok/error/missing` |
| `prompt_tokens` | 输入真实 token 数（不含 padding） |
| `generated_tokens` | 生成 token 数，含终止 EOS，不含输入与 EOS 后补齐 |
| `stop_reason` | `eos` / `max_new_tokens` / `empty` / `error` / `unknown` |
| `ttft_ms` | 首 token 被选定时刻 − 进入函数时刻（含分词） |
| `request_latency_ms` | 末 token 被选定时刻 − 进入函数时刻 |
| `decode_tokens_per_s` | `(生成数-1)*1000/(末-首)`；单 token 为 `None` |
| `event_source` | `logits_processor` 或 `none` |
| `token_events` | 每 token 的选定时刻（`index`, `time_ms`） |
| `tokenize_ms` | 编码耗时，单独给出，便于 C 决定是否扣除 |

## 3. 命令

```powershell
# 单元测试（CPU 即可，不需要 GPU/真实模型）
python -m unittest course.tests.test_inference_events -v

# 真实 validation（由 A 在 local-laptop-01 借机执行，实现人 B / 执行人 A）
python -m course.scripts.run_experiment course/configs/m1-e00.validation.json `
  --output logs/m1-b-events-validation.jsonl
python -m course.scripts.validate_m1_records logs/m1-b-events-validation.jsonl
python -m course.scripts.summarize_m1_records logs/m1-b-events-validation.jsonl
```

## 4. 计时口径（需 C 确认）

- 起点：进入 `run_inference`（含分词），不含进程启动、模型加载、C 的调用前开销。
- 首 token：首个生成 token 被选定（logits 已算出、即将采样）的时刻，不是首个可见字符串片段。
- 末 token：末个生成 token 被选定的时刻；不含之后的 decode 与拼接开销，因此会比 C 的 `call_wall_ms` 略小。
- 单 token 输出没有“首到末”的间隔，解码吞吐为 `None`，不除以 1 硬算。
- 现有限制：事件是 CPU 侧时间戳，未读取 CUDA event；E00 为 batch=1 同步调用，够用，但不宣称是 GPU kernel 级计时。

## 5. 正确性检查

- [x] EOS 提前结束：生成数含终止 token（`5,6,2` → 3），`stop_reason=eos`
- [x] 达到上限：`stop_reason=max_new_tokens`，生成数等于上限
- [x] 单 token：解码吞吐为 `None`，不伪造
- [x] batch=2：左 padding、`padding_tokens=1`、两条 request_id 与输出一一对应
- [x] 空输出：`status=error`，错误信息非空
- [x] 事件回调不改变输出、生成数与停止原因；关闭事件时无回调调用
- [ ] 真实模型上事件是否被 transformers 5.24.1 接受、事件数是否等于生成 token 数：待借机验证

## 6. 验证结果

`python -m unittest course.tests.test_inference_events`：6/6 通过（CPU、假模型，不涉及 GPU 与真实权重）。测试覆盖停止行为、计数、batch 映射、空输出与事件纯读性。

## 7. 失败与限制

1. 本机无 CUDA、无 transformers/bitsandbytes，无法本地跑真实模型；真实 validation 必须借 A 的 `local-laptop-01`。
2. 事件依赖 `model.generate(logits_processor=[...])`。若该版本不接受，代码会退回并在 `warnings` 中说明，`event_source` 变 `none`；此时 TTFT/解码吞吐按缺失处理，不伪造。
3. 未测 CUDA event 级计时；事件是 CPU 时间戳，适合 token 级粗粒度，不适合 kernel 级分析。

## 8. 下一步

1. 推送 `feat/m1-inference-baseline`，请 A 在其机器上用 `m1-e00.validation.json` 跑一次带事件的 validation，回传 JSONL。
2. 与 C 对齐：确认 `records.py` 允许事件数值、`timing_boundary` 支持 token 事件、`METRICS` 纳入 TTFT/解码吞吐（审阅意见见 PR #3）。
3. 真实 validation 通过后，把 `event_source`、事件数与 token 数的对照补进本日志，供 C 冻结正式测法。

## 9. A 借机执行补记（2026-12-08）

实现人 B 童晓涵，执行人 A 彭丽诚，Codex 协助。B原始提交3ed7508f5da4b19f350f751237f18d5c26d62f53已推送；本次保留其inference.py和测试，C原始入口来源9b71a91，A只补原始事件保存。实际运行代码d2d9abca9656aa4c3cf15ed39dd67eb186988900，run_id 0b25844b30cb407caa0b1b78f82bb527。

[回传JSONL](m1-b-events-validation/20261208/m1-b-events-validation.jsonl)包含3条预热+3条验证，全成功、退出0；每轮事件数28/2/117，与生成数一致，未出现回调跳过/参数回退。C校验和汇总通过，12项相关测试通过；与上一轮无事件记录的文本、token数和停止原因一致。完整命令、环境、哈希、回归范围见[证据README](m1-b-events-validation/20261208/README.md)。

审阅发现：原第4节“token被选定”的描述需要修正。已安装transformers先调用logits_processor、后argmax；B在回调入口记录主机时间，没有逐事件GPU同步。当前值只证明回调触发，不能据此验收正式TTFT/解码吞吐。原始数值存于b_token_diagnostics，顶层正式指标保留null。B/C需落实可靠事件时点/同步口径并更新记录统计，或明确暂不测这些指标。

本补记是A执行和代码审阅结果，不代替B/C对新计时口径的确认。无需重复M0九组。
