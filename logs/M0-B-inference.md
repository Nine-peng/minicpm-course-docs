# 实验日志：M0-B-cache-batch-smoke

- 日期 / 操作者 / machine_id：2026-12-01 / 实现人：童晓涵（B）；执行人：彭丽诚（A）/ 实现环境 `personal-laptop-02`，执行环境 `local-laptop-01`
- 问题与假设：同一推理入口能否接收 A 的三种精度模型对象，并正确执行缓存开/关与 batch=2；假设 batch 输出与 request_id 一一对应，且关闭缓存的路径可执行、无异常
- 核心仓库 commit / 资料仓库版本：`待执行后填`（执行时记录实际检出 commit）/ 本文件所在分支
- 模型、后端及环境记录链接：[environment-B](../docs/environment-B.md)、[environment-A](../docs/environment-A.md)、`openbmb/MiniCPM5-1B`（revision 待 A 冻结）
- 配置路径 / 配置 SHA256 / 数据 source_id：无独立配置文件；参数见下方命令；输入 `course/benchmarks/prompts.smoke.jsonl`（smoke-001/002/003）
- 完整命令与工作目录：见下节
- 同机 baseline_run_id / 唯一变化变量：M0 冒烟不适用（不进入正式性能汇总）
- 基线与优化的机器及控制条件一致性检查：不适用；本阶段只验证可执行性与输出正确性
- 预热 / 重复数 / 计时与内存采样口径：M0 不预热、不重复、不做性能计时；仅记录单次结果的生成 token 数与停止原因
- 原始数据、输出、错误日志路径及校验值：`logs/m0-b-smoke.jsonl`（执行后生成，待补 SHA256）
- 结果摘要（含单位、样本数、离散程度）：待实测
- 正确性与质量检查：见下方清单，待执行后逐项勾选
- 失败、OOM、异常和排除原因：待实测；任何失败保留原始报错，不静默跳过
- 解释、局限与下一步：M0 只证明链路可运行；吞吐、TTFT、内存与质量评测在 M1 之后
- 审阅人 / 对应 PR：彭丽诚 / 核心 `feat/m0-inference-smoke`、资料 `docs/m0-b-evidence`

## 1. 目的与范围

M0-B 要证明三件事，不证明“优化更快”：

1. 同一个 `run_inference` 能接住 A 返回的 FP16 / INT8 / NF4 模型对象；
2. 缓存开关确实传入后端（未生效要记录 warning，不能当作已关闭）；
3. batch=2 时 padding、attention mask、EOS、输出数量与 request_id 映射正确，不丢请求、不错配。

范围外：吞吐对比、batch=4、长度分桶、静态/改进缓存、端到端联合性能。

## 2. 接口约定

```text
load_model(config) -> model, tokenizer, meta            # A 实现
run_inference(model, tokenizer, requests, config,
              cache_enabled=bool, batch_size=int)       # B 实现
  requests: [{"request_id": str, "prompt": str}]
  返回: {"config": {...}, "cache_enabled": bool, "batch_size": int,
         "warnings": [...], "results": [
            {"request_id", "status", "text", "prompt_tokens",
             "generated_tokens", "finish_reason", "error"}]}
```

单一职责：`run_inference` 只做生成与映射，不复制 A 的量化加载代码，不写文件、不做评分。

## 3. 执行命令

在核心仓库根目录、A 的 `local-laptop-01`（FP16 已验证环境）执行：

```powershell
git switch feat/m0-inference-smoke
git log -1 --format=%H          # 记录实际 commit
python -m course.scripts.smoke_inference `
  --prompts course/benchmarks/prompts.smoke.jsonl `
  --max-new-tokens 32 `
  --out logs/m0-b-smoke.jsonl
```

单组重跑用于排查：

```powershell
python -m course.scripts.smoke_inference --single `
  --precision fp16 --cache-flag on --batch-size 2 `
  --out logs/m0-b-smoke-fp16-b2.jsonl
```

说明：脚本会跳过 cache=off 且 batch=2（M0 不要求），共执行 3 精度 × {cache=on/batch=1, cache=off/batch=1, cache=on/batch=2} = 9 组。

## 4. 配置矩阵与结果

| # | precision | cache | batch | status | 生成 token 数（各请求） | finish_reason | 备注 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | fp16 | on | 1 | 待测 | 待测 | 待测 | |
| 2 | fp16 | off | 1 | 待测 | 待测 | 待测 | 须有“关闭路径可执行”的证据 |
| 3 | fp16 | on | 2 | 待测 | 待测 | 待测 | |
| 4 | int8 | on | 1 | 待测 | 待测 | 待测 | |
| 5 | int8 | off | 1 | 待测 | 待测 | 待测 | |
| 6 | int8 | on | 2 | 待测 | 待测 | 待测 | |
| 7 | nf4 | on | 1 | 待测 | 待测 | 待测 | |
| 8 | nf4 | off | 1 | 待测 | 待测 | 待测 | |
| 9 | nf4 | on | 2 | 待测 | 待测 | 待测 | |

## 5. 正确性检查清单

- [ ] 每种精度下 `run_inference` 都能直接接收 A 的 model/tokenizer，未重复实现加载
- [ ] 输出条数 = 输入条数；`request_id` 集合与输入一致，无重复、无缺失
- [ ] batch=2 时两条输出内容不同且分别对应各自的 prompt（不是同一条被复制）
- [ ] `tokenizer.padding_side == "left"`，attention mask 中存在 0（确实发生 padding）
- [ ] 提前 EOS 的请求 `finish_reason=eos`，达到上限的为 `max_new_tokens`；不把短输出当失败
- [ ] 缓存关闭时后端接受该参数；不接受时记录 warning 并说明“未生效”，不冒充已关闭
- [ ] 同精度的 cache=on 与 cache=off 输出已人工比对；不同精度不要求逐字相同
- [ ] 明显异常（乱码、空输出、截断、OOM）已在“失败”节记录原因与处理

## 6. 结果与局限

待执行后填写：9 组通过情况、失败组的完整报错、与 A 加载配置的衔接问题、M1 需要补的项（预热 2 次、至少 5 次重复、TTFT 与内存口径）。

本阶段结果不进入正式性能汇总，也不用于计算加速比。
