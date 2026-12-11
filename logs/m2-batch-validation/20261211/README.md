# E04/E05真实批次与缓存机制验证

2026-12-11，A执行，提交9c832a0412c2271a5b7bded02180be7409e3ef3d。运行退出0，全部检查通过；formal_benchmark=false。

三条输入覆盖算术提前EOS、72token短输入、523token长输入。单请求参考、原顺序batch=2、长度分桶batch=2共9条请求，逐请求文本/token数/停止原因一致；验证真实C execute中的批次成员、padding、事件截断、稳定排序和尾批。

另做cache on/off各一次4token调用，真实forward宽度分别为72/1/1/1和72/73/74/75，缓存对象分别存在/不存在。确认开关生效，不用于推断性能提升。

A集成修补了B旧提交2102248的两处缺口：新增含测长的prepare_batches接口，并保留失败批次与请求batch_id；两个新增CPU用例通过，不重复B/C整套旧测试。C已有完整外层prepare计时不变。
