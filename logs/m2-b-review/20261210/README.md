# A 对 B M2 初次交付的差异审阅

2026-12-10。B核心源提交`210224834922efce202af6e6ea6fb37be95c23fa`，资料源`4682d6bd9c974134cc4fad8366b74edeeff87a9e`。B报告CPU自测21/21通过，A未重复这套测试。仅核对新增实现，并用CPU假模型/模拟时钟复现两个新增边界缺口，见[review.json](review.json)。无GPU运行。

## 正式接入前需要补齐

1. **准备成本漏记测长。** `measure_prompt_lengths`返回长度列表，未记录耗时；`plan_batches`的时钟在该调用之后开始，因此prepare_ms仅覆盖排序/组批。模拟测长消耗600ms而prepare_ms=0，这是模拟测试值而非真实性能数据。B请提供包含测长的统一准备入口，或明确分别计时由C求和；更新README和日志口径，不能声称现字段包含测长。
2. **失败批次证据缺失。** batch_plan=[['b','a']]且generate抛异常时，payload.batches=[]，两个Result.batch_id均为None。B请为失败批次也保留batch_id、request_ids、status/error，逐请求写对应batch_id；失败吞吐留空。补一个定向CPU用例即可，不重跑GPU/整套M1。
3. **批耗时仍为诊断。** 新batches复用旧batch_elapsed_ms：边界停在输出CPU解码之前，未形成独立的正式同步批计时契约；tokens_per_s据此计算。C不能直接当作同步B调用批吞吐。由C按明确同步边界测量每个真实批次一次，或与B明确新的正式计时字段；不重复累计逐请求诊断耗时。这个问题优先作为C接入约定，不要求B为诊断字段立即更改既有事件路径。

## E02状态

B的cache开关本身已具备，确实无需为E02再改推理逻辑。但本机contract仍固定phase=M1、experiment_id=E00、use_cache=True，runner记录头也固定E00；因此“现在能跑”还缺C支持M2/E02/cache off的正式契约、记录校验和配置冻结。沿用96条输入/64token上限，不绕过校验、不把M2结果标成E00，不重跑旧E00。

## 结论与下一步

接受本次作为开发交付，尚未作为E04/E05正式可测量版本验收或合入A工作分支。B只修上述两处并给新commit；C并行扩展M2入口，按独立批次计时、失败映射和完整prepare成本接入。A在新提交到达后只复核差异，避免重复21项自测。C不承担对B代码的交叉审阅。

核心源码从固定commit读取，planner新增文件在Git部分克隆网络取blob失败后由GitHub该commit的新文件patch重建用于离线检查；没有改写B分支，没有创建模型实验或替代M2配置。源码及临时检查保留在项目tmp/m2-b-review-evidence。
