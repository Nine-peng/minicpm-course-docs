# M3-B 联合推理路径与消融说明（E06：NF4 / cache on / batch=2 / original）

- 日期 / 实现人：2026-12-12 / 童晓涵（B）；CPU自测执行：B；差异审阅与集成：A；GPU执行：计划由A承担，尚未运行
- 起点：核心 main `dd75d6b`，分支 `feat/m3-b-combination`，提交 `81c4037`
- 结论：**组合路径可直接复用现有 `run_inference` 与批规划，不改推理代码**；只补了 3 个针对新连接点的 CPU 用例
- 本页不包含任何实测数值；正式结果由 A 执行、C 汇总

## 1. 组合路径（谁调用谁）

```text
C: measurement/m2.execute（E06 由 C 扩展后复用同一执行器）
   → prepare(): measure_prompt_lengths() → plan_batches(order="original", batch_size=2)
   → 每个物理批次: run_inference(model_nf4, tokenizer, [req1, req2],
                                 cfg, cache_enabled=True, batch_size=2,
                                 batch_plan=[[id1, id2]])
   → A: load_model 提供 NF4 模型（int4 权重、fp16 计算、cuda:0）
   → B: 返回 results（按输入顺序）+ batches（该批 members/padding/耗时/吞吐）
   → C: unpack 校验成员、padding、batch_id，写记录并评分
```

要点：

| 环节 | 现有实现 | E06 是否要改 |
| --- | --- | --- |
| NF4 模型 | A 的 `model_loader`（M0 已验，量化元信息在 metadata） | 否 |
| 缓存开启 | `run_inference(cache_enabled=True)`，拒绝 `use_cache` 即失败 | 否 |
| batch=2 | `batch_plan` + `batch_size=2`，左 padding、mask、逐请求映射 | 否 |
| 原顺序组批 | `plan_batches(order="original")` | 否 |
| 质量约束 | `allowed_option_token_ids` → `prefix_allowed_tokens_fn` | 否 |
| 批次记录 | `payload["batches"]`（每批一次耗时/吞吐，失败批 `tokens_per_s=None`） | 否 |

## 2. 参数与消融对应表

| 行 | 配置 | 数据来源 | 作用 |
| --- | --- | --- | --- |
| 正常起点 | E00：FP16 / cache on / batch=1 | 已验收 `87b8c48a…` | 组合相对默认起点的观测变化 |
| 去批处理 | E01：NF4 / cache on / batch=1 | 已验收 `8a074bd8…`（性能）、`7e6994bf…`（质量 127/520） | 量化单独作用 |
| 去量化 | E04：FP16 / cache on / batch=2 | 已验收 `0f417212…` | 批处理单独作用，性能主参考 |
| **完整组合** | **E06：NF4 / cache on / batch=2 / original** | **本次新增** | 组合实际效果 |

- 不把单项加速倍数相乘作为组合预测；三项的交互只有 E06 实测能回答。
- 质量参考：FP16/batch=1 = 133/520；NF4/batch=1 = 127/520；组合质量单独跑 520 题，不能借用 127 当作组合结果。
- 组合与质量参考之间相差 batch 维度（FP16 没有 batch=2 全量质量），差异不能全部归因于量化。

## 3. 新连接点与 v3 选项约束

1. **一次调用两条请求**：`batch_plan=[[id1,id2]]`，`run_inference` 校验 id 存在、不重复、不超 `batch_size`，结果仍按输入顺序返回。
2. **左 padding / attention mask**：`tokenizer.padding_side="left"`，`batch_checks` 记录 `padding_tokens`、`input_shape`；`batches` 的 `padded_length` 等于该批最大输入长度，与 C 的 `unpack` 计算一致。
3. **逐请求顺序与归属**：`Result.batch_id` 标记所属批；失败批也写 `batch_id` 与成员，质量分母不会丢样本。
4. **停止与计数**：质量模式 1 个新 token，停因为 `max_new_tokens`；生成数含终止 token、不含 padding；提前 EOS 与尾批用例沿用 M1/M2 自测。
5. **质量 A/B/C/D 约束**：`option_token_ids()` 产出**一组全局选项 token**（A/B/C/D 各一个），`prefix_allowed_tokens_fn(batch_id, input_ids)` 对批内每行都返回同一列表。v3 协议每题选项集固定为 A–D，因此批内共享同一约束是正确语义，不需要逐行配置。
6. **EOS 与选项互斥**：runner 在加载后检查选项 token 与 EOS 不重叠，避免约束把 EOS 放进来导致空输出。

## 4. 本次新增的定向用例（3 个）

`course/tests/test_m3_combination.py`：

| 用例 | 覆盖 |
| --- | --- |
| `test_batch2_quality_rows_emit_one_option_token_each` | batch=2、每题 1 token、停因 `max_new_tokens`、左 padding=1、批合计=2、输出顺序 A/B 与请求对应 |
| `test_option_constraint_applies_to_every_row` | `prefix_allowed_tokens_fn` 对批内两行都被调用，返回同一组选项 id |
| `test_failed_combination_batch_keeps_members_for_denominator` | 组合批失败时批次记录 `status=error`、`tokens_per_s=None`，两条请求都带 `batch_id=0` 且各有错误 |

运行：`python -m unittest course.tests.test_m3_combination` → 3/3 通过（CPU 假模型）。

已复用的既有用例（不重复写）：提前 EOS 与事件计数、batch=2 事件截断、尾批与显式 `batch_plan` 校验、cache 被拒绝即失败。

## 5. 给 C / A 的接口说明（不是验收）

- C 扩展 E06 时，质量路径需要 `expected_samples=520`、`max_new_tokens=1`、`batch_size=2`、`order=original`，并沿用 `allowed_option_token_ids`（runner 已对 v3 协议自动注入，不依赖 phase）。
- 每个物理批次只调用一次 `run_inference`；成员、padding、生成token合计等从 `payload["batches"]` 核对。**正式耗时取 C 在调用边界同步测得的 `metrics["call_wall_ms"]`，正式批吞吐以本批实际生成token总数除以该耗时计算。** B payload的 `batch_elapsed_ms` / `tokens_per_s` 只作诊断，不替代正式指标；逐请求行不得复制批指标。此句由A在接收时修正，以保持与M2实测相同口径。
- 准备成本沿用 main 的 `plan_batches` + C 外层计时；B 的 `prepare_plan`/`measure_ms` 分段字段不在 main，不在 M3 重新引入，避免与外层计时重复求和。
- 失败批的 `batch_elapsed_ms` 在 main 中为 `None`，只作诊断，不作为正式吞吐。

## 6. 限制与风险

1. 选项约束是**全局列表**，只适用于 v3 这种每行选项集相同的协议；若后续出现逐行不同选项，需要按 `batch_id` 分别返回，属新接口缺口。
2. 质量批大小固定 2；若显存不足需回退 batch=1，必须由 A 重新冻结配置并标记为范围调整，不能与批 2 数据混算。
3. 组合可能比单项更慢或更省显存，结论以 A 的实测为准；本页不预设方向。
4. 未做 profiler，关于量化反量化开销、batching padding 利用率对吞吐的影响只能作为假设，需 A 的数据支持。

## 7. A接收记录（2026-12-12）

源代码提交 `81c4037c644a780ded952949852f715a200b8f8c` 仅新增测试文件，源资料提交 `df07211f5cfc5d4d31ef61b4a4a0800c0ec087d2`。A通过GitHub读取精确diff，对照当前main及A准备分支的推理/测量路径；未发现需要修改B推理实现的缺口。3/3为B自报CPU自测，本轮A未重复运行，不作为真实NF4/GPU或C runner评分已通过的证据。每行选项约束用例验证回调接线与返回列表，实际后端受限解码仍由一次新增GPU联通覆盖。

Git fetch网络失败，未执行cherry-pick；A按固定提交的完整新增文件diff接入并保留上述来源，未带入B旧M2分支改动。第5节正式计时来源已由A纠正，代码不变。C仍需扩展M3/E06分派、接入A量化门禁、执行批次评分及记录校验。B开发交接已接收，M3正式联通和实验尚未完成。
