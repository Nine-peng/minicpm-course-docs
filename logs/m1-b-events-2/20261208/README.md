# B fac81a0：一次真实 CUDA 事件 validation

2026-12-08，local-laptop-01；实现人B童晓涵，执行人A彭丽诚（Codex协助），测量入口来源C。按B请求只执行一次run_experiment：1轮预热+1轮验证，共6请求；不重跑M0。

回传：[m1-b-events-2.jsonl](m1-b-events-2.jsonl)。运行退出0，6/6成功；实际event_source全部为cuda_event，未回退CPU时钟，无B警告。事件数28/2/117每轮，总294；索引连续、时间非负单调，端点对应原始TTFT/延迟。文本、输入/输出token数及停止原因与前一轮记录一致。

| 阶段 | smoke-001 sync_total_ms | smoke-002 | smoke-003 | 合计 |
| --- | --- | --- | --- | --- |
| warmup | 0.076 | 0.065 | 0.276 | 0.417 |
| validation | 0.109 | 0.095 | 0.065 | 0.269 |

6次B调用合计0.686 ms。数值已由B四舍五入到0.001 ms。sync_total_ms只表示B结束时CUDA synchronize的主机等待耗时，不包含全部事件记录开销，也不包含C调用前后的同步。不能据此宣称观测总开销只有0.686 ms。

## 版本和原始计时边界

- B源码：fac81a0834cce73d6cb91674772ee87e8fa2c7b4。原样接入其inference.py和测试，未改事件实现。
- 实际执行集成代码：d3e60ca7e499b90fef1e24bab5944b006767b5ba。A只调整runner的序列化，保存sync_total_ms、event_source、batch_checks和正确的新时钟说明。
- run_id：b7acab0100d04353b554a2e77d081ed4。
- config.executed.json为执行快照，当时配置尚未提交；后续提交不追改原始代码SHA。FP16/cache on/batch=1，capture_events=true，event_mode=auto，其余生成条件沿用现有validation配置。
- CUDA事件从generate前start event到token写入后的StoppingCriteria；原始数值不含分词，不能与早期主机回调时刻直接比较。tokenize_ms另存。正式指标定义与C契约仍待共同确认。

## C校验器的实际结果

旧C校验器实际退出0，见validator.log；并未出现预期的拒绝。原因是本次沿用A已有保存方式：顶层ttft_ms/request_latency_ms/decode_tokens_per_s仍为null，B原始数值及完整事件在b_token_diagnostics，且标注正式契约待更新。event_source和sync_total_ms也在每请求顶层保存。没有修改C校验器来强行通过。

因此校验通过仅说明旧字段契约满足，不代表C已接受带数值的新正式指标。原始CUDA事件可供C开发新校验/汇总；不能以本轮回调成功宣布M1已完成。

## 文件与命令

同目录包含完整console.log、运行退出码、C校验输出/退出码、audit.json、执行配置、输入和hashes.json。证据按原字节保存。

实际工作目录：核心仓库根目录。使用既有.venv-m0，HF_HOME指向项目.hf-cache，HF_HUB_OFFLINE=1，TEMP/TMP指向.m0-setup/tmp；未升级依赖。仅用于功能验证，未控制后台负载及电源条件。

```powershell
..\.venv-m0\Scripts\python.exe -X utf8 -m course.scripts.run_experiment course/configs/m1-e00.validation.json --output logs/m1-b-events-2.jsonl
..\.venv-m0\Scripts\python.exe -X utf8 -m course.scripts.validate_m1_records logs/m1-b-events-2.jsonl
```

没有运行额外GPU对照或M0测试。audit.json来自现有两份结果的离线比较，不是第二次模型运行。下一步交给B/C核对计时起点、观测开销及新记录契约。
