# 实验日志：M2-B 缓存开关、真实批处理与长度分桶

- 日期 / 操作者 / machine_id：2026-12-10 / 实施人：童晓涵（B）/ 实现环境 `personal-laptop-02`（无 CUDA）；正式运行由 A 在 `local-laptop-01` 执行
- 范围：E02（cache off 对 cache on）、E04（batch=2 对 batch=1）、E05（原顺序组批对长度分桶）
- 核心分支 / commit：`feat/m2-batching` / `7d2c69b`（基于 `2102248`，A 审阅后补两处）
- 当前状态：实现与离线自测完成；E02/E04/E05 的正式测量未执行，需 C 的 runner 支持真实批次后由 A 运行

## 0. 审阅修订（2026-12-12）

1. **准备成本补全**：`prepare_plan(tokenizer, prompts, batch_size, order)` 一次完成测长与组批；`BatchPlan` 拆出 `measure_ms`（tokenizer + 模板测长）、`plan_ms`（排序切批），`prepare_ms` 为两者之和；`summarize_plan()` 三个字段都给 C，便于求和或分开核对。
2. **失败批次保留记录**：生成失败时 `payload["batches"]` 仍写入该批 `batch_id`、`request_ids`、`size`、`batch_elapsed_ms`、`status="error"`、`error`，`tokens_per_s=None`；同批请求的 `Result.batch_id` 仍标记归属，不再出现 `batches` 为空、`batch_id=None`。

新增 CPU 用例：准备成本字段与求和、单批失败时的批次记录与 `batch_id`、部分失败时两条批次记录并存。

## 1. 本阶段做了什么

| 实验 | 代码位置 | 说明 |
| --- | --- | --- |
| E02 | `course/src/inference.py` 的 `cache_enabled` | 同一入口传开/关；后端拒绝 `use_cache` 时**明确失败**，不回退成无缓存运行（M1 已测） |
| E04 | `run_inference(batch_plan=...)` + `payload["batches"]` | 显式批次划分，批内 padding、批耗时、批吞吐各记一次，不复制给每条请求 |
| E05 | `course/src/batching/planner.py` | 按实际 token 长度稳定排序组批、恢复输出顺序、完整记录测长与排序成本 |

关键字段（给 C 的记录契约）：

```text
run_inference(..., batch_size=2, batch_plan=[[request_id, ...], ...])
  → Result.batch_id                       每个请求所属批次（失败批也保留）
  → payload["batches"] = [{batch_id, request_ids, size, padded_length,
                           padding_tokens, generated_tokens,
                           batch_elapsed_ms, tokens_per_s,
                           status, error}, ...]     # 失败批 status=error、tokens_per_s=None
prepare_plan(tokenizer, prompts, batch_size, order)
  → measure_ms（测长）+ plan_ms（排序切批）= prepare_ms
  → batches（原始下标分组）、padding_tokens、padding_ratio
```

批次耗时只记在 `payload["batches"]`，**不给每条请求复制**；`Result.elapsed_ms` 仍是累计诊断值，不用于统计。

## 2. 命令与自测

```powershell
# 离线自测（CPU 假模型，不需要 GPU）
python -m unittest course.tests.test_batching_plan course.tests.test_inference_events -v
```

结果：24/24 通过。覆盖原顺序/长度分桶的批次划分与 padding 统计、准备成本两段拆分与求和、显式 `batch_plan` 的结果顺序与 `batch_id`、失败批次的记录与归属、缺请求/重复/未知 id/空批次/超 batch_size 的明确报错，以及 M1 的事件与停止行为回归。

## 3. 需要 C 配合的部分（接口说明，不是验收）

`course/src/measurement/runner.py` 目前逐题传入单元素请求列表，只支持 E00。M2 需要：

1. 支持 `batch_size > 1` 与 `order`（original/length），用同一 tokenizer 与模板调用 `prepare_plan`；
2. 把 `batch_plan` 传给 `run_inference`，并记录 `Result.batch_id` 与 `payload["batches"]`；
3. 批吞吐 = 本批生成 token 总数 / 本批同步调用时间；整轮吞吐 = 整轮 token 总数 / 不重复累计的时间；E05 另记 `prepare_ms`（含 `measure_ms`）；
4. 失败批次映射回具体请求，不删样本；独立请求延迟无可靠边界时留空。

## 4. 正式测量前仍需确认

- E02 是机制消融，需在输出一致的前提下比较耗时/吞吐/内存；若确定性输出出现差异，先保留并定位，不改写为成功。
- E04 的参考是 E00（cache on、batch=1）；E05 的参考是 E04 原顺序同 batch=2，两组必须是同一请求全集、同一批大小。
- 输入沿用已冻结的 96 条自然长度与 64 新 token 上限（以 A 的配置为准，不自行改）。
- 观测开销与事件口径沿用 M1 结论；`sync_total_ms` 只是末尾同步，不代表全部开销。

## 5. 限制与风险

1. 分桶排序改变执行顺序，输出必须按原 request_id 还原；`run_inference` 已按输入顺序返回，测试覆盖了这一点。
2. 长度分桶的收益取决于输入长度分布；96 条自然长度下的 padding 减少量需实测，不能先验宣称加速。
3. 本机无 GPU，E02/E04/E05 的真实数值全部待 A 执行；B 不重复跑 M0/E00，也不做 520 题质量复测（新路径不改变生成语义时不重复）。
