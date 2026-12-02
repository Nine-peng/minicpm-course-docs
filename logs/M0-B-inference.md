# 实验日志：M0-B-cache-batch-smoke

- 日期 / 操作者 / machine_id：2026-12-02 / 实现人：童晓涵（B）；执行人：彭丽诚（A）；适配：A（Codex 协助）/ 实现环境 `personal-laptop-02`，执行环境 `local-laptop-01`
- 问题与假设：同一推理入口能否接收 A 返回的模型对象，并正确执行缓存开/关与 batch=2；假设 batch 输出与 request_id 一一对应，关闭缓存的路径可执行、无异常
- 核心仓库 commit / 资料仓库版本：`3360671c53e03c5ea2c0f30b9196f1a189b78d75`（A 本地分支 `test/m0-b-local-validation`，尚未推送）/ 本文件所在分支
- 模型、后端及环境记录链接：[environment-B](../docs/environment-B.md)、[environment-A](../docs/environment-A.md)；`openbmb/MiniCPM5-1B` revision `ac83f813ba7da263c51a9f3ec37c2072597e54af`（model 与 tokenizer 同 revision）
- 配置路径 / 配置 SHA256 / 数据 source_id：`course/configs/m0-fp16.json` / `37ffecf4b9295da9d93d63221f0a0fa4455cffa23d3bd415380543e6aa31b8a2` / 输入 `course/benchmarks/prompts.smoke.jsonl`（smoke-001/002/003）
- 完整命令与工作目录：见第 3 节
- 同机 baseline_run_id / 唯一变化变量：M0 冒烟不适用（不进入正式性能汇总）
- 基线与优化的机器及控制条件一致性检查：不适用；本阶段只验证可执行性与输出正确性
- 预热 / 重复数 / 计时与内存采样口径：M0 不预热、不重复、不做性能计时；`elapsed_ms` 为原模块诊断计时，不是正式性能数据，不计算加速比
- 原始数据、输出、错误日志路径及校验值：`logs/m0-b-smoke.jsonl`，SHA256 `1a58917f0d35be8a7b10f6ee254c88fcf2219388fc3d575e75398980e3e56943`；终端输出 `terminal-output.log`（随交付包回传）
- 结果摘要（含单位、样本数、离散程度）：FP16 3/3 组通过，单次运行，无重复测量，不做离散统计（见第 4 节）
- 正确性与质量检查：见第 5 节，FP16 已逐项核对；INT8/NF4 未测
- 失败、OOM、异常和排除原因：原版首次运行 `KeyError: 'device'`；INT8/NF4 未实现，6 个组合未测
- 解释、局限与下一步：见第 7 节；**整体 M0 尚未通过，不能记为九组全部通过**
- 审阅人 / 对应 PR：彭丽诚 / 核心 `feat/m0-inference-smoke`、资料 `docs/m0-b-evidence`

## 1. 目的与范围

M0-B 要证明三件事，不证明“优化更快”：

1. 同一个 `run_inference` 能接住 A 返回的模型对象；
2. 缓存开关确实传入后端（未生效要记录 warning，不能当作已关闭）；
3. batch=2 时 padding、attention mask、EOS、输出数量与 request_id 映射正确，不丢请求、不错配。

范围外：吞吐对比、batch=4、长度分桶、静态/改进缓存、端到端联合性能。

## 2. 接口与加载器前提

```text
load_model(config) -> model, tokenizer, meta            # A 实现
run_inference(model, tokenizer, requests, config,
              cache_enabled=bool, batch_size=int)       # B 实现
```

实测发现 A 的加载器**不是**只吃 `{"precision": ...}`：它要求完整配置，缺 `device` 直接抛 `KeyError`，并且只支持 `fp16`（其他精度显式 `ValueError`）、要求显式 CUDA 设备、拒绝 CPU 回退、会校验实际参数设备与浮点 dtype。因此 B 的冒烟脚本改为读取 `course/configs/m0-fp16.json`，在完整配置上覆盖 `precision`，未修改 A 的加载器。

## 3. 执行命令

工作目录 `D:\Homework\COA project\MiniCPM`，Python 为 `.venv-m0\Scripts\python.exe`，仅使用已缓存权重，无额外下载：

```powershell
$env:HF_HOME = "D:\Homework\COA project\.hf-cache"
$env:HF_HUB_OFFLINE = "1"
..\.venv-m0\Scripts\python.exe -X utf8 -u -m course.scripts.smoke_inference `
  --precisions fp16 `
  --prompts course/benchmarks/prompts.smoke.jsonl `
  --max-new-tokens 32 `
  --out logs/m0-b-smoke.jsonl
```

实际运行时环境：torch 2.10.0+cu128、transformers 5.24.1、accelerate 1.16.0、bitsandbytes 0.50.2、CUDA runtime 12.8、NVIDIA GeForce RTX 5060 Laptop GPU、模型类 `LlamaForCausalLM`、输入设备 `cuda:0`、模型浮点参数 `torch.float16`。

## 4. 结果

| # | precision | cache | batch | 请求 | prompt token | 新生成 token | 停止原因 | 结论 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | fp16 | on | 1 | 001 / 002 / 003 | 23 / 24 / 21 | 28 / 2 / 32 | eos / eos / max_new_tokens | 通过 |
| 2 | fp16 | off | 1 | 001 / 002 / 003 | 23 / 24 / 21 | 28 / 2 / 32 | eos / eos / max_new_tokens | 通过 |
| 3 | fp16 | on | 2 | 001 / 002 | 23 / 24 | 28 / 2 | eos / eos | 通过 |
| 4–9 | int8 / nf4 | on/off | 1/2 | — | — | — | — | **未测：加载器仅实现 FP16** |

batch=2 的输入形状为 `[2, 24]`，第一条左 padding 1 token、第二条无 padding，attention mask 首列为 0；输出条数与输入一致，request_id 无缺失或错配。缓存开/关两组的三条输出、token 数与停止原因完全一致；单条与批量共有的两条输出也完全一致。`cache=off` 且 `batch=2` 按 M0 范围跳过。

缓存参数确实传入 `generate`，后端未产生 fallback warning；未进行性能或内部缓存分配测量。

## 5. 正确性检查清单（FP16）

- [x] `run_inference` 直接接收 A 的 model/tokenizer，未重复实现加载
- [x] 输出条数 = 输入条数；`request_id` 集合与输入一致
- [x] batch=2 两条输出分别对应各自 prompt（001 为缓存解释，002 为 `42`）
- [x] `padding_side == "left"`，batch=2 的 attention mask 中存在 0
- [x] 提前 EOS 记为 `eos`，达到上限记为 `max_new_tokens`（003 为 32 token 截断）
- [x] 缓存关闭路径可执行且无 warning；开/关输出一致
- [x] 同精度 cache=on/off 已人工比对；不同精度不要求逐字相同
- [ ] INT8 / NF4 六组未测，无法勾选
- [ ] 输出质量未评估：smoke-001 出现中英混杂“较 soon 访问”，属质量信号，M0 不据此判失败但需在 M1 质量评测中复查

## 6. 失败与限制

1. **原版首次运行失败**：`KeyError: 'device'`（`model_loader.py:20`，`config["device"]`）。原因是 B 原脚本只传 `{"precision": ...}`；已改为读取完整配置，属于 B 侧接口适配，不是 A 的加载器缺陷。
2. **适配内容**（A 完成，B 审阅后纳入）：输入张量搬到 `model.device`；启用非思考 chat template 且不再重复加特殊 token；同精度复用模型；按实际 EOS 列表截取新 token 并修正停止原因；记录 padding/attention/device/use_cache；拒绝覆盖已有证据文件；补充输出数量与 ID 检查。
3. **未完成的量化路径**：A 的加载器目前只支持 FP16，`int8`/`nf4` 显式报错。因此“三种精度共用同一入口”这条 M0 完成标准尚未证明。
4. **提交未推送**：`3360671` 仅在 A 本地分支 `test/m0-b-local-validation`，需要 A 推送或由 B 在自己的分支提交同一版本代码后重跑。
5. 输出被 32 token 上限截断（003），属配置预期，不是故障；001 的中英混杂为模型输出问题，不属于接口错误。

## 7. 结论与下一步

**M0-B 结论：FP16 路径通过，整体 M0 未通过。** 九组中实测 3 组，6 组因量化未实现而未测，不能记为全部通过。

下一步（按顺序）：

1. A 补齐 `int8` / `nf4` 加载分支并推送 `feat/m0-model-loader`；
2. B 在自有分支提交同一版 `inference.py` / `smoke_inference.py`（含本次适配），保持“实际运行的代码 = 仓库里的代码”；
3. 由 A 在 `local-laptop-01` 重跑 `--precisions fp16,int8,nf4`，输出到新文件名（脚本拒绝覆盖旧证据）；
4. 六组补齐后由 C 汇总进 M0 评审记录，再判断 M0 是否通过。

M1 起才补预热 2 次、至少 5 次重复、TTFT 与内存采样口径；本日志的 `elapsed_ms` 不用于任何加速比。
