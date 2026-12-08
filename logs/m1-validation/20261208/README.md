# M1 统一入口首次真实 validation

执行日期：2026-12-08（Asia/Shanghai）。机器：local-laptop-01。执行人 A 彭丽诚，Codex 协助；loader 归 A，推理归 B 童晓涵，测量/校验/汇总归 C 张抒唱。本次没有修改三人的运行代码。

## 版本与范围

- 实际执行代码：`9b71a91a90a07ed023e1dc4a2240deb2aae99e9d`，来自 C 的 `feat/m1-measurement-baseline`，基于已完成 M0 技术集成的 main。
- 配置：核心 `course/configs/m1-e00.validation.json`；运行时配置尚未提交，原样保存在 [config.executed.json](config.executed.json)。后续只提交配置/文档，不把新提交 SHA 回填成这次执行版本。
- run_id：`d63570a9063e4e89a11dcb91974f593c`；`synthetic=false`。
- FP16、cache on、batch=1、seed=42、非思考模板、确定性生成、上限 128 tokens；单 torch intra-op 线程，RSS 采样间隔 10 ms。
- 输入为 M0 的三条自编冒烟请求，原样保存在 [prompts.smoke.jsonl](prompts.smoke.jsonl)，哈希见配置。只用于接口联调，不作为质量集或正式性能输入。
- 1 轮 warmup + 1 轮 validation，每轮遍历全部三条输入。不是正式 E00 的 2 轮预热 + 至少 5 轮测量。

## 实际结果

- 运行退出码 0；3 条 warmup + 3 条 validation 全部成功，失败 0。
- C 校验器接受全部 6 条请求记录；汇总按设计排除 warmup，仅包含 3 条 validation。
- 三条 validation 的实际输入 tokens 为 23/24/21，输出 tokens 为 28/2/117，均以 EOS 结束；算术输出为 `42`。第一条“较 soon”等原始内容保留，不宣称回答质量达标。
- 加载元信息证实参数与 Cache probe 为 `torch.float16`、`cuda:0`。
- C 自带 5 项测量契约测试通过；覆盖草案/输入哈希拒绝、重复/缺字段、失败轮次和单 token 记录。不为本次文档变更重跑 M0。

## 测量口径与限制

`load_wall_ms` 包含加载器的单 token Cache probe，不是纯权重加载。加载和 probe 均在请求计时之外，独立 warmup 不进入汇总。`call_wall_ms` 是 GPU 同步包围的完整 B 调用，包含模板/tokenization、生成、decode 和结果整理；`batch_tokens_per_s` 为实际生成 tokens / 此调用耗时，不是纯解码吞吐。

RSS 为整个进程在调用范围内按 10 ms 采样的峰值，可能漏掉短于间隔的峰；CUDA allocated/reserved 为该调用期间 allocator 峰值，包含驻留权重，reserved 可能保留先前的缓存块，不等于设备总显存。加载阶段的峰不属于请求峰值。

B 尚无 token 事件，`ttft_ms`、`decode_tokens_per_s`、`request_latency_ms` 均为 null；现有调用耗时不能直接改名为这些指标。正式报告采用何种请求延迟口径，以及缺失事件的处理，仍需 B/C 确认。本轮仅建立接口证据。

环境快照见 [environment.txt](environment.txt)：平衡电源方案；沙箱不允许读取 CIM 电池信息，因此当次接电状态未核实，后台负载未控制。快照采于启动期间，不是正式性能实验前的稳定性证明。没有调整电源方案、终止其他进程或重建环境。

## 证据与命令

- [records.jsonl](records.jsonl)：原始加载、6 条请求和完成记录。
- [console.log](console.log)、[exit-code.txt](exit-code.txt)：完整运行终端及退出码；保留库弃用提示。
- [validation.log](validation.log)、[summary.json](summary.json)：C 校验与可重建汇总。
- [hashes.json](hashes.json)：上述文件的 SHA256。

工作目录为核心仓库根目录，解释器为 `..\.venv-m0\Scripts\python.exe`，设置 HF_HOME 为项目 `.hf-cache`、HF_HUB_OFFLINE=1、TEMP/TMP 为 `.m0-setup\tmp`。实际命令：

```powershell
..\.venv-m0\Scripts\python.exe -X utf8 -m course.scripts.run_experiment course/configs/m1-e00.validation.json --output "..\minicpm-course-docs\logs\m1-validation\20261208\records.jsonl"
..\.venv-m0\Scripts\python.exe -X utf8 -m course.scripts.validate_m1_records "..\minicpm-course-docs\logs\m1-validation\20261208\records.jsonl"
..\.venv-m0\Scripts\python.exe -X utf8 -m course.scripts.summarize_m1_records "..\minicpm-course-docs\logs\m1-validation\20261208\records.jsonl"
```

不覆盖或重跑本记录。另一成员需要复现时使用新输出路径，运行说明见 [复现指南](../../../docs/reproduction.md)。归档配置保留执行时相对路径；重放请使用核心 configs 下的配置，不能直接从本目录运行 config.executed.json。

## 下一步

本轮为 A/B/C 共用的一次集成 validation，不再要求每人分别跑同一联调。C 补齐正式性能输入与独立质量集、来源和评分；B/C 确认事件/计时口径，三人冻结正式配置后，A 在本机跑 E00 性能与质量任务。另一成员的独立环境安装与运行复现合并执行。M1 尚未验收。
