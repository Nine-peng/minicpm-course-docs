# M4 B章节接收与上游候选范围审阅

2026-12-13；B撰写，A接收和审阅。未执行GPU实验、统计重建或旧测试。

## 来源与接入

B交付来源提交`636a8bdff144b6c629633106825f788b08980d1a`，其前置新增提交为`f5c1f5f2e5c1985b7b7e5f6b7ce3bde46b5e7211`。A在资料`docs/m4-tasks`依次cherry-pick为`6e3d17d`和`6ddf8a8`，保留B作者信息。交付文件为[推理章节](../report/sections/inference-optimization.md)与[候选原提案](../docs/upstream-candidate-B.md)。

## 章节审阅结论

共享入口、批次/请求映射与停止边界对照核心现有实现；E02/E04/E05/E06数字及输出差异对照已验收[M2](../docs/m2-results-and-metrics.md)、[M3](../docs/m3-results-and-metrics.md)。数值一致，章节接收，可供C整合。

A直接完成以下文字修订，无需B返工或再次运行：

- 缓存重算、权重读取/kernel启动、padding主导性分别改为机制可能性或未确定；历史对照及无profiler证据不能支持确定瓶颈归因。
- 明确正式吞吐由C同步调用耗时计算，B的batch_elapsed_ms只作诊断；未填TTFT或独立请求延迟。
- E06“唯一新增”限定为M3组合配置，避免误解为全项目仅一次正式运行。
- 图示是可选排版建议：优先复用M3吞吐SVG和M2分桶图，方法图按需要绘制，不要求C新增三张等价图或重新统计。

贡献保持B撰写，A修订证据边界；原稿可从B源提交或本地接入提交追溯。没有改变原始数据、配置或源码。

## 上游候选决定

以OpenBMB/MiniCPM上游`8f2016e2220fd2c97ac4063d7cf5579dedd69034`为只读核对版本。候选2已有等价非思考模式文档，不推进；候选1缩为`docs/deployment/transformers.md`一个1B批量推理示例小节，B准备具体差异后由A审阅。范围、来源链接、最少验证及规范查询边界见[上游贡献登记](../docs/upstream-contribution.md)。

尚无新片段的实际运行证据，课程E04通过不替代新片段验证；尚未创建或提交上游PR。M4仍需C完整材料、B上游片段、A最终审阅与正式提交。
