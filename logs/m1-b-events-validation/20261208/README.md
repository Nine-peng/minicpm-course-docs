# M1 B token 事件：真实模型借机验证

日期：2026-12-08（Asia/Shanghai）。实现人 B 童晓涵，统一测量入口实现人 C 张抒唱，执行人 A 彭丽诚（Codex 协助），机器 local-laptop-01。用户转来 B 的借机请求后执行。本次针对新增事件代码，不是重复 M0 或上次未改代码的联调。

**回传文件：[m1-b-events-validation.jsonl](m1-b-events-validation.jsonl)。回调兼容性与事件计数验证通过；正式 token 计时口径尚未通过验收。**

## 代码与配置

- B 原始提交：`3ed7508f5da4b19f350f751237f18d5c26d62f53`，分支 `feat/m1-inference-baseline`。本次 inference.py 和 B 的事件测试与该提交一致，没有替 B 改事件实现。原分支基于旧 M0；只移入其 M1 提交，保留已有 loader、C 驱动和已测 smoke 适配。
- C 入口来源：`9b71a91a90a07ed023e1dc4a2240deb2aae99e9d`，[PR #3](https://github.com/Nine-peng/MiniCPM/pull/3)。本次查询时仍是此版本。
- A 集成及原始事件保存后的实际运行代码：`d2d9abca9656aa4c3cf15ed39dd67eb186988900`。C 原 runner 丢弃 token 事件；A 仅增加 `b_token_diagnostics`、warnings 序列化及说明，不把原始时间戳提升为正式指标。
- 集成交付见 [核心草稿 PR #5](https://github.com/Nine-peng/MiniCPM/pull/5)，基于 A 配置 PR #4；没有直接合并 B/C 尚待确认的正式计时实现。
- 使用核心 `course/configs/m1-e00.validation.json`，执行快照见 [config.executed.json](config.executed.json)。绑定实际代码 SHA，显式 capture_events=true；保留 FP16/cache on/batch=1、seed42、非思考、确定性生成、上限128、线程1和10 ms RSS间隔。该配置在运行时尚未提交，后续提交不追改实际运行 SHA。
- 三条 smoke 输入、1轮warmup+1轮validation，非正式性能/质量实验；依赖与缓存复用现有环境。

## 结果

run_id：`0b25844b30cb407caa0b1b78f82bb527`。运行退出码0，6/6请求成功，失败0；C字段校验通过、汇总排除预热。B的6项测试、C原5项测试和新增1项事件保存测试，共12项通过。

| 请求 | 每轮生成 tokens | 每轮保存事件 | 停止原因 | 与上次无事件输出比较 |
| --- | --- | --- | --- | --- |
| smoke-001 | 28 | 28 | eos | 一致 |
| smoke-002 | 2 | 2 | eos | 一致，输出42 |
| smoke-003 | 117 | 117 | eos | 一致 |

两轮共294个事件。事件来源均为 logits_processor，索引连续、时间非负且单调，B返回的端点和吞吐公式与事件列表一致，未出现回调跳过/参数回退警告。原始控制台的库弃用提示另行保留。

比较依据为上次 [无事件 validation](../../m1-validation/20261208/README.md) 的文本、输入/输出token数和停止原因；上次使用较早的推理代码。这是输出回归证据，不是同一代码开关事件的性能实验，也未比较完整 token ID 序列。没有再加载模型执行额外对照。

## B/C 需要对齐的问题

本机安装的 transformers 5.24.1，`generation/utils.py` 第3251行调用 logits_processor，第3279行才执行确定性 token 选择 argmax。B 的 TokenEventRecorder 在回调入口使用 CPU perf_counter，未显式同步该步 CUDA。因此事件表示 **token 选择前的主机回调时刻**，不应写成“token 已选定/已生成”的可靠时刻；C 在整个 B 调用末尾同步，不能补正先前每条事件的时间戳。

JSONL 顶层 `ttft_ms`、`request_latency_ms`、`decode_tokens_per_s` 保持null并解释原因。B原始数值与事件完整保存在 `b_token_diagnostics`，其 measurement_status=diagnostic_only、per_event_cuda_synchronized=false。不能因原始字段名称相同，就把嵌套数值当正式性能结果。call_wall_ms仍为完整同步B调用耗时。

下一步由 B/C 确认真正的首/末token事件时点和GPU同步方案、明确观测开销，更新记录契约与汇总后，再对受影响事件做一次针对性实测；或者共同明确这些正式指标暂不测。不需要重跑M0九组。C还需提供正式性能输入和独立质量集/评分；本次三条输入不能替代它们。

## 证据和复核

- [console.log](console.log)、[exit-code.txt](exit-code.txt)：完整运行输出及退出码。
- [environment.txt](environment.txt)：运行前GPU/电源快照；平衡方案、接电状态未核实，后台负载未控制，不能用于正式性能比较。
- [tests.log](tests.log)：12项针对性测试。
- [validation.log](validation.log)、[summary.json](summary.json)：C校验与汇总。
- [event-audit.json](event-audit.json)：事件数、索引、时间、原始公式及历史输出对照。
- [hashes.json](hashes.json)：执行配置、输入与原始证据哈希，Git按原字节保存。

工作目录为核心仓库根目录；解释器 `..\.venv-m0\Scripts\python.exe`；HF_HOME指向项目 `.hf-cache`，HF_HUB_OFFLINE=1，TEMP/TMP指向 `.m0-setup\tmp`。实际入口：

```powershell
..\.venv-m0\Scripts\python.exe -X utf8 -m course.scripts.run_experiment course/configs/m1-e00.validation.json --output "..\minicpm-course-docs\logs\m1-b-events-validation\20261208\m1-b-events-validation.jsonl"
```

以上是已执行命令，不要覆盖原记录。无需重跑模型即可重建复核报告：

```powershell
# 核心仓库根目录
$evidence = "..\minicpm-course-docs\logs\m1-b-events-validation\20261208"
..\.venv-m0\Scripts\python.exe -X utf8 -m course.scripts.validate_m1_records "$evidence/m1-b-events-validation.jsonl"
..\.venv-m0\Scripts\python.exe -X utf8 -m course.scripts.summarize_m1_records "$evidence/m1-b-events-validation.jsonl"
..\.venv-m0\Scripts\python.exe -X utf8 "$evidence/audit_events.py" "$evidence/m1-b-events-validation.jsonl" "..\minicpm-course-docs\logs\m1-validation\20261208\records.jsonl"
```

归档 config.executed.json 保留执行时的相对输入路径；重放时放回核心 configs 目录并使用新输出位置。
