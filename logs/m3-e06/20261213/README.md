# M3/E06 正式执行结果与 A 数据接收

2026-12-13，A 彭丽诚执行与数据核对，B 童晓涵负责组合推理，C 张抒唱负责测量/评分/比较。**两项正式运行与 compare_e06 均退出0，原始证据完整，未重复旧实验。C仍需离线整理联合图表和分析，A最终阶段评审及main合并尚未完成。**

实际执行提交：`f5fa6eaf2ee9d145c706b4a795582ace7067e5f9`，核心分支 `test/m3-abc-integration`。组合为NF4/cache on/batch=2/original，模型与tokenizer固定原revision，原`.venv-m0`。性能开启诊断事件，质量关闭；正式时间均由C同步调用边界计量。

运行时间（Asia/Shanghai）：性能启动前快照10:45:03，性能进程结束11:16:27；质量启动前快照11:16:36，结束11:18:06，比较归档11:18:07完成，总计约33分钟。每项启动前均接电、GPU三次0%，依赖版本与原环境一致。没有连续外部负载/频率监测，不宣称排除所有环境干扰。

## 交付文件

| 项目 | 性能 | 质量 |
| --- | --- | --- |
| 实际配置 | [config.json](performance/config.json) | [config.json](quality/config.json) |
| 原始记录 | [records.jsonl](performance/records.jsonl) | [records.jsonl](quality/records.jsonl) |
| 运行退出码 | [exit-code.json](performance/exit-code.json) | [exit-code.json](quality/exit-code.json) |
| 比较结果 | [compare_e06.json](performance/compare_e06.json) | [compare_e06.json](quality/compare_e06.json) |
| 比较退出码 | [comparison-exit.json](performance/comparison-exit.json) | [comparison-exit.json](quality/comparison-exit.json) |
| 文件哈希 | [SHA256.json](performance/SHA256.json) | [SHA256.json](quality/SHA256.json) |
| run_id | `f67886454c034407b6219e54612c9929` | `5572c8a10088464693e19e41c0ea4740` |

性能JSONL SHA256：`f0cecb5d69d54c6de78e37d5d106cff9e8a8e4b8867e186fb2d2ef8e09b075d9`。
质量JSONL SHA256：`7ed665a8c48962a480d8e9983aeff0ea656567d5fd76ed7fd9f694d00598c035`。

各目录另含输入、完整控制台、环境快照和summary.json。A已核对正式文件与核心运行目录字节一致及分目录哈希。根SHA256.json是之前联通阶段的清单，正式新增文件以各目录SHA256.json为准。旧formal-readiness.json保留实验前后台繁忙记录；正式现场以各自environment-before.json为准。operator目录仅保存操作脚本来源，不可直接从归档运行或重复队列。

## 性能结果

96条×（2预热+5正式）共672请求、336物理批次，全部成功。正式五轮每轮6068生成token，总30340；每轮token总数除以同步调用耗时之和，再对五轮求均值及样本标准差。

| 指标 | E06实测 |
| --- | ---: |
| 同步调用吞吐（token/s，均值±SD） | 22.348 ± 0.569 |
| 含完整准备成本吞吐（token/s，均值±SD） | 22.340 ± 0.568 |
| 每轮准备成本（ms，均值±SD） | 95.183 ± 5.545 |
| CUDA allocated / reserved峰值（MiB） | 1209.955 / 1290.000 |
| RSS采样峰值（MiB，五轮最大） | 1810.605 |
| 输入padding比例 | 17.398% |

| 同机历史参考 | 同步调用吞吐变化 | 含准备成本吞吐变化 | CUDA allocated峰值变化 |
| --- | ---: | ---: | ---: |
| E04 FP16/batch=2（主参考，去量化） | −41.24% | −41.24% | −43.32% |
| E01 NF4/batch=1（去批处理） | +56.37% | +56.32% | −0.46% |
| E00 FP16/batch=1（正常起点） | +31.09% | 无对应准备成本数据，不计算 | −43.59% |

这些是同机不同日期的观测比较，不是同轮交错配对，也不支持统计显著性或严格等输出加速声明。B payload批耗时为诊断，未用于替代C同步耗时。实际输出数不同，吞吐使用实际token计数，不能把生成变短直接当实现加速。

## 质量与输出差异

固定520题v3协议，batch=2，共260批，每题生成一个合法选项后达到max_new_tokens=1，符合协议。

| 指标 | 结果 |
| --- | ---: |
| 正确 / 准确率 | 127/520，24.42% |
| 有效答错 | 393 |
| 无效输出 / 推理失败 | 0 / 0 |
| 输出A/B/C/D | 497 / 21 / 0 / 2 |
| 相对NF4/batch=1准确率变化 | 0.00个百分点 |
| 相对FP16/batch=1准确率变化 | −1.15个百分点 |

达到预先冻结的候选条件（至少123/520、无效/失败0）。A选项占95.58%，偏向仍严重；不能据此宣称通用能力保持。始终选A在此集合可得125/520，当前仅多答对2题。没有FP16/batch=2质量记录，不能将与FP16/batch=1的差异全归因于量化。

相对NF4/batch=1，质量仅1题选项变化：`ceval-teacher_qualification-219`从A变B，答案C，两者均答错。相对FP16/batch=1有41题变化。性能相对NF4/batch=1有30/480条文本变化，涉及6/96输入；相对E04和E00均375/480，涉及75/96输入。逐请求差异索引见[A-output-differences.json](A-output-differences.json)。差异保留，不作逐token等价或数值原因已证实的声明。

## A当前决定与剩余工作

A接受本轮完整数据与受限结论：NF4+batch=2可作为较低显存占用的候选，但未优于FP16/batch=2吞吐。吞吐优先继续保留E04作为参考方案；显存优先可考虑E06，需同时披露质量协议偏向。没有因为无加速或低分新增实验。

正式TTFT、纯解码吞吐和独立请求延迟继续留空；同步调用耗时不是逐请求延迟。C使用本目录既有compare_e06结果和原始记录离线整理图表/联合分析/限制，避免重新执行GPU或整套测试；A收到后只审新增分析，完成M3评审与PR/main交付。本轮没有自动向B/C发送消息。
