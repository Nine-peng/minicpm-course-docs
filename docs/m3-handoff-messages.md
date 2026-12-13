# M3 开工交接（由 A 转发）

## 给 B

M2已合入main，M3按docs/m3-tasks.md推进。最小组合为NF4/cache on/batch=2/original；去量化复用已有E04，去批处理复用已有NF4 E01，E00作为正常起点，不重跑这些参考。请从当前main整理组合路径、每行v3选项约束及消融说明，只补新路径确实存在的缺口和必要CPU测试，无需重复M2那两处修复或全套自测。A已准备量化门禁与参数草案，核心分支feat/m3-a-preparation，说明在course/m3-a-handoff.md。你不需要审C或跑GPU，正式联通由A接齐代码后统一做。

## 给 C

M3清单已发布，A的准备代码在feat/m3-a-preparation。请接入M3/E06的NF4/cache on/batch=2/original性能和v3质量契约/runner/记录/比较。两份参数草案及五条参考索引已在course/configs/m3-e06*，请直接采用完善，保持未冻结状态；加载后计时前调用course.src.quantization.e06.validate_e06_loading。接口说明见course/m3-a-handoff.md。性能主参考E04、质量主参考NF4 E01，其他对照由索引关联，不覆盖baseline字段。

特别注意：真实历史性能都开了诊断事件，所以M3性能沿用capture_events=true/event_mode=auto；质量false，正式TTFT等仍留空。保留C完整准备阶段外层计时，不重复加B分段耗时。只新增必要CPU用例，保留旧契约，不重跑M1/M2。交付commit、自测摘要和命令后由A统一做一次组合联通、一次完整性能和一次520题质量；无需你再审B或重复验收。

本文件不表示已向B/C发送消息。完成状态见[M3 A日志](../logs/M3-A-integration.md)。
