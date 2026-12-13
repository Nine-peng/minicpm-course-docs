# M3 A：组合准备与交接

2026-12-13正式完成：性能及520题质量已单次执行并通过比较，执行SHA仍f5fa6ea。吞吐22.348±0.569 token/s，质量127/520、无效/失败0。A已核对字节/哈希并接受数据，见[正式结果](m3-e06/20261213/README.md)；等待C离线分析/图表和A最终阶段评审，当前无后台实验。

2026-12-13更新：C补丁已接入，真实执行提交f5fa6ea的组合联通通过。性能3条批次2+1、质量4题合法率100%且准确率25%；正式实验因GPU后台占用56%–75%未启动。后续状态见[集成与实测记录](m3-c-integration/20261213/README.md)，下方准备期描述保留历史。

2026-12-12；A 彭丽诚（Codex 协助）。当前为开发准备完成，未冻结、未执行 M3 模型实验。

## 本次交付

核心分支 `feat/m3-a-preparation`，提交 `37f5ddaaffacd142cbcad2c7f4cf51f4306fce2d`，基于 M2 main `dd75d6b4d8153a79ecd44e93fd0bc6e8631efe4c`。

- `course/configs/m3-e06-nf4-batch2.performance.json`、`.quality.json`：NF4/cache on/batch=2/original 草案，分别96条性能和520题v3质量。状态为 `draft_not_runnable`，执行SHA为空，现有runner会拒绝运行。
- `course/configs/m3-e06.references.json`：五条参考的路径、真实执行SHA、run_id、SHA256、配置、版本快照。性能主参考E04；质量主参考NF4 E01。其余供正常基线和消融分析使用。
- `course/src/quantization/e06.py`：限定组合范围，复用已有实际NF4模块/存储/设备/cache证据校验，不修改旧E01规则或原始配置。
- `course/scripts/check_e06_references.py`：纯离线核对索引、原始哈希、输入及可比配置，支持后续复用；不冻结配置、不验证当前现场、不启动模型。
- `course/m3-a-handoff.md`：C接入位置、B组合范围和命令。

## 验证与发现

仅执行新增 `course.tests.test_e06_loading`，4/4通过；拒绝错误组合、CPU/非量化回退及量化状态变化，并确认不改写调用者配置。没有重复执行M1/M2测试套件。

五条已有原始JSONL的哈希全部与归档值一致，草案输入与参考配置匹配；历史NF4加载元信息通过新门禁，168个量化模块。这不是新组合实机通过。检查报告见 [可复用检查结果](m3-a-preparation/20261212/reference-check-reproducible.json)。两份草案均被当前配置入口明确拒绝，未误作可运行配置。

发现并修正M3清单中的观测设置：真实三个性能参考均开启诊断事件，故新性能沿用 `capture_events=true,event_mode=auto`；质量仍关闭。正式TTFT等仍为空。不能改变该设置后直接与历史性能对比，也无需因此重新运行参考。

## 尚未完成

1. C接入M3/E06配置/runner/记录/比较，并在加载后计时前调用 `validate_e06_loading`；草案可直接采用完善，不另起参数版本。
2. B组合交接已接收：核心81c4037、资料df07211，仅新增3个CPU测试，无推理代码变化；详见[M3 B说明及A接收记录](M3-B-combination.md)。3/3是B自测，本轮不重复。已纠正说明中的正式计时来源，需C按同步调用口径继续接入。
3. A接齐交付后确认真实环境、冻结执行提交和质量候选门槛，统一做一次新组合联通，然后两项正式运行。

本轮未检查接电/GPU负载，因为尚未达到运行条件；不将历史现场条件当作当前事实。没有后台实验。M1/M2原始证据保持不变，M3尚未验收。
