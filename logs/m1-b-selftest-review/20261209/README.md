# B 自测交付审阅与 CUDA 证据复用

A 彭丽诚统一审阅，Codex 协助；2026-12-09 开始，跨日于 2026-12-10 整理完成，目录按原始 E00 证据日期命名。B 核心交付 [1a9fd3e](https://github.com/Nine-peng/MiniCPM/commit/1a9fd3e8a0722fe99996ca3e0ca66f4e4a88f7b2)，资料说明 [60f0894](https://github.com/Nine-peng/minicpm-course-docs/commit/60f0894523dda461e7c977d6a3ed5d17747dd6b2)。B 报告 CPU 假模型全套 11/11 通过；A 接入后仅运行新增的 3 项，3/3 通过，不重复其他 8 项。

## 接入与审阅结论

核心 `run/m1-e00` 已 cherry-pick B 提交，集成提交 `1212a197684c45f5d6b9b197bc518892c75c9271`，保留 B 作者。新增内容包括：提前 EOS 时逐行事件截断测试；后端拒绝 use_cache 时统一报错、不移除参数重试；累计 elapsed_ms 与本批 batch_elapsed_ms 的说明。事件按行截断逻辑原先已有，本次新增测试，不将其误写成新 GPU 实现。

对照 fac81a0 与 1a9fd3e，`_StopRecorder`、`_LogitsFallbackRecorder`、编码与 EOS 规则 AST 相同；事件记录、末尾同步、逐行截取路径未改。`_generate` 增加调用包装及 use_cache 错误转换，成功路径仍传原参数；新增本批诊断计时，不宣称整个文件字节相同或零开销。

本次接受 CPU 行为交付，并复用已有 batch=1 的 CUDA 证据，**没有重新运行 GPU**。这不等于 1a9fd3e 已做新 GPU 实测，也不等于 batch=2 不同 EOS 的真实 GPU 行为已验证。历史性能执行版本保持 9fd1b77，不能追改成此次集成 SHA。

## B 所需的 CUDA 核对结果

来源：[E00 原始记录与哈希](../../m1-e00/20261209/README.md)，实际执行 commit `9fd1b778cf1e8698bea916a2d4e3e99ae63f3c6c`，其中 B 来源 fac81a0。

| 范围 | batch 检查数 | event_steps / generated_steps 合计 | sync_total_ms 中位数 | 范围 | 合计 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 性能含预热 | 672 | 42658 / 42658 | 0.082 ms | 0.059–0.578 ms | 59.513 ms |
| 性能正式部分 | 480 | 包含在上一行 | 0.082 ms | 0.059–0.578 ms | 43.178 ms |
| 质量运行 | 520 | 4160 / 4160 | 0.083 ms | 0.050–0.277 ms | 46.098 ms |

所有1192条记录逐条满足 event_steps == generated_steps；CUDA来源、request_id对应、逐请求事件数与生成数均一致，无CPU事件回退。首事件时刻中位数：性能70.452ms、质量72.191ms；两者与同步等待测量的是不同阶段，不将其比值当作观测开销。

同步等待约为十至数百微秒，仅代表 B 末尾 synchronize 的等待时间，**不能证明全部事件记录开销可以忽略**。没有额外做 on/off 性能实验。正式TTFT/解码吞吐/独立请求延迟仍按 C 当前契约置空，原始事件保留诊断用途。质量题回答格式无效不影响本次事件数量核对，但质量基线仍未通过。

## 可重建证据

- [audit.json](audit.json)：逐类统计、实际执行 SHA、JSONL SHA256、代码组件一致性及零不匹配结果。
- [audit.py](audit.py)：只读现有 JSONL 与 Git 历史，可离线重建；不加载模型。
- [cpu-tests.log](cpu-tests.log)：A 在当前集成分支运行新增3项测试的输出，CPU假模型。

测试命令（核心根目录，现有 .venv-m0）：

```powershell
..\.venv-m0\Scripts\python.exe -X utf8 -m unittest -v course.tests.test_inference_events.EventAndStopTests.test_batch_early_eos_maps_events_per_request course.tests.test_inference_events.EventAndStopTests.test_use_cache_rejected_fails_explicitly course.tests.test_inference_events.EventAndStopTests.test_elapsed_ms_is_cumulative_across_batches
```

B 此次要求的两项 CUDA 核对已有证据，无需再借 GPU。后续 C 完成 token 指标契约时，B 只需配合具体接口变更；A 统一审阅。2026-12-10按组长时间约束，独立安装/独立复现暂缓，不作为M1阻塞项。M1尚需质量协议修复、指标处理结论和Git/评审收尾，不安排互相审阅或重复M0/E00。
