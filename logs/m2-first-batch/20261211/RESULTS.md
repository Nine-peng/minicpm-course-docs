# M2首批自动汇总（待A最终审阅）

执行提交：`861b625f42270c82cd1b99696a46f5b81782750b`。队列全部完成：True。

此文件由已有记录派生，不启动任何模型实验。原始JSONL和配置保留，M2仍有E04/E05待办。

| 配置 | 执行状态 |
| --- | --- |
| e01-int8-performance | completed |
| e01-int8-quality | completed |
| e01-nf4-performance | completed |
| e01-nf4-quality | completed |
| e02-fp16-cache-off | completed |

## e01-int8-performance

run_id：`67adff1e308440eeb2cda5133093bf08`。记录SHA256：`3a86df1bf598a97ea389661200fa8e74baa5571efd908ba181ac2402b8af69e0`。
失败0，与参考文本不同180/480条。
[原始记录](e01-int8-performance/records.jsonl) · [配置](e01-int8-performance/config.json) · [完整分析](e01-int8-performance/analysis.json)
5轮调用吞吐均值5.807 token/s，样本标准差0.953。
参考吞吐均值17.048 token/s，观测变化-65.94%。
正式轮总生成token数30470；峰值内存（MiB）：{'peak_rss_mib': 469.13671875, 'peak_cuda_allocated_mib': 1502.9248046875, 'peak_cuda_reserved_mib': 1586.0}。

## e01-int8-quality

run_id：`abab885ea0e44765af2febd52ef2a362`。记录SHA256：`7ec9a7df1724946c631bc94f4e7869c44f3cb53e119d02fac26d404a64e1e68a`。
失败0，与参考文本不同14/520条。
[原始记录](e01-int8-quality/records.jsonl) · [配置](e01-int8-quality/config.json) · [完整分析](e01-int8-quality/analysis.json)
正确133/520（25.58%），相对FP16 +0.00个百分点。
有效答错387、无效0、失败0，选项分布{'A': 495, 'B': 10, 'C': 8, 'D': 7}。
运行前规定的质量候选阈值是否达到：True。强A选项偏向限制仍适用。

## e01-nf4-performance

run_id：`8a074bd84e7545779cf122c4df72bed4`。记录SHA256：`bb6cef32411c6604a1ea8f8745955019b8e28e51eedc8ee80d22eef0912ec60b`。
失败0，与参考文本不同375/480条。
[原始记录](e01-nf4-performance/records.jsonl) · [配置](e01-nf4-performance/config.json) · [完整分析](e01-nf4-performance/analysis.json)
5轮调用吞吐均值14.292 token/s，样本标准差0.177。
参考吞吐均值17.048 token/s，观测变化-16.17%。
正式轮总生成token数30325；峰值内存（MiB）：{'peak_rss_mib': 1864.0625, 'peak_cuda_allocated_mib': 1215.572265625, 'peak_cuda_reserved_mib': 1278.0}。

## e01-nf4-quality

run_id：`7e6994bf4f004a3fa66099c748d1f390`。记录SHA256：`20e93b81f99a98ff0c5c405e9d26390be4a5c70651a180696374e5389f3ad631`。
失败0，与参考文本不同40/520条。
[原始记录](e01-nf4-quality/records.jsonl) · [配置](e01-nf4-quality/config.json) · [完整分析](e01-nf4-quality/analysis.json)
正确127/520（24.42%），相对FP16 -1.15个百分点。
有效答错393、无效0、失败0，选项分布{'A': 498, 'B': 20, 'C': 0, 'D': 2}。
运行前规定的质量候选阈值是否达到：True。强A选项偏向限制仍适用。

## e02-fp16-cache-off

run_id：`dd9b16b9d8e94c569453506f77de3734`。记录SHA256：`00db4f655746a7b6529a02989d14ad384fb84728956c097da26ab91f0cdf0e6b`。
失败0，与参考文本不同10/480条。
[原始记录](e02-fp16-cache-off/records.jsonl) · [配置](e02-fp16-cache-off/config.json) · [完整分析](e02-fp16-cache-off/analysis.json)
5轮调用吞吐均值17.970 token/s，样本标准差1.626。
参考吞吐均值17.048 token/s，观测变化+5.41%。
正式轮总生成token数30470；峰值内存（MiB）：{'peak_rss_mib': 1831.8984375, 'peak_cuda_allocated_mib': 2146.4384765625, 'peak_cuda_reserved_mib': 2198.0}。
缓存开关出现文本差异，需先核对差异；这里的吞吐变化不是已验收的等输出加速结论。

同步调用耗时包含编码、生成、解码；TTFT、纯解码吞吐和独立请求延迟未作为正式指标。没有因低收益或低分自动重复实验。
