# M2首批自动汇总（待A最终审阅）

执行提交：`861b625f42270c82cd1b99696a46f5b81782750b`。队列全部完成：False。

此文件由已有记录派生，不启动任何模型实验。原始JSONL和配置保留，M2仍有E04/E05待办。

| 配置 | 执行状态 |
| --- | --- |
| e01-int8-performance | completed |
| e01-int8-quality | not_started |
| e01-nf4-performance | not_started |
| e01-nf4-quality | not_started |
| e02-fp16-cache-off | not_started |

## e01-int8-performance

run_id：`67adff1e308440eeb2cda5133093bf08`。记录SHA256：`3a86df1bf598a97ea389661200fa8e74baa5571efd908ba181ac2402b8af69e0`。
失败0，与参考文本不同180/480条。
[原始记录](e01-int8-performance/records.jsonl) · [配置](e01-int8-performance/config.json) · [完整分析](e01-int8-performance/analysis.json)
5轮调用吞吐均值5.807 token/s，样本标准差0.953。
参考吞吐均值17.048 token/s，观测变化-65.94%。
正式轮总生成token数30470；峰值内存（MiB）：{'peak_rss_mib': 469.13671875, 'peak_cuda_allocated_mib': 1502.9248046875, 'peak_cuda_reserved_mib': 1586.0}。

同步调用耗时包含编码、生成、解码；TTFT、纯解码吞吐和独立请求延迟未作为正式指标。没有因低收益或低分自动重复实验。

## 19:21增量更新：INT8质量已完成

INT8质量133/520（25.58%），FP16参考133/520，差0个百分点。有效答错387、无效0、失败0；输出A/B/C/D=495/10/8/7，14题选项与FP16不同。达到预先规定的质量候选阈值，强A偏向仍限制解释。

[完整质量分析](e01-int8-quality/analysis.json) · [质量原始记录](e01-int8-quality/records.jsonl)。NF4性能运行中，后两项排队；上方自动表格为暂停时快照，整批结束后会重新生成。
