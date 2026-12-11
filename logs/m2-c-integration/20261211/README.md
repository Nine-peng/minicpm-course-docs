# A/B/C M2首次集成：离线结果

2026-12-11。C源补丁edbcd9e257406f06a190ac421cc2bb565489daa1；B批次接口源210224834922efce202af6e6ea6fb37be95c23fa；A初始E01为5e8ccc5，新增参考匹配8caf484。

核心分支test/m2-abc-integration，集成提交0e5d3b3。B源码改动从固定commit patch接入d64f0d0，跳过其过时README追加；没有改写B远端分支。Git部分克隆缺blob、网络失败使直接cherry-pick未能完成，切换为GitHub固定diff，未留下冲突。C补丁用git am接入ce49a86，保留作者来源。原始补丁见source.patch，SHA256见source-sha256.json。

## 已完成

- M2契约/runner支持E01/E02/E04/E05，真实批次每次调用一次；同步调用耗时用于正式统计，B batch_elapsed_ms保留诊断。
- 保留v3 allowed_option_token_ids和prefix_allowed_tokens_fn，以及B batch_plan接口。
- A补丁将C的E01 check_loader接入validate_e01_loading，实际模块类型、存储dtype、GPU和缓存dtype都须匹配，不仅检查配置。相应假数据fixture补齐来源字段。
- C外层prepare计时覆盖请求构建、测长、排序和组批，不重复加B内部prepare_ms；C生成自己的失败batch_id及逐请求错误记录。

## 验证（无模型实验）

- C新增M2模块原有7项+新增实际模块证据/质量测试1项，合计8/8通过。没有重跑B的21项或C所报整套25项。
- CPU假模型把实际B生成失败payload传给C execute：失败批次和请求均保留C batch_id，吞吐为空，通过。B自身diagnostic batches缺失的原问题仍需B源分支小修，不伪称B已修改。
- 原M1性能672条（含预热）及v3质量520条JSONL经集成后的校验器读取通过；不重新运行模型，不改写原数据。
- A参考匹配脚本和四份离线报告已完成，输入/参数/原始基线身份一致不等于新测量路径自动可比。

## 下一步与边界

全部正式配置仍为draft_not_runnable，本次没有解锁、没有GPU运行，也未将开发提交称作实际执行SHA。C提出的质量下降不超过2个百分点（至少123/520正确）仅为待A冻结的建议，未自动宣称达到质量门槛。

A下一步冻结首项E01/E02的实际输入、配置、质量解释、运行环境与执行SHA，做必要的新GPU路径验证后再执行正式数据。E04/E05还须接入B后续小修并确认真实多请求GPU行为。性能旧E00只在计时/执行/观测路径可比时复用；不因commit不同机械重跑，也不未经核对强行复用。

C无需重做测量模块；后续只按A发现的新差异修正。B只修其先前两处源接口缺口。当前main仍是已完成M1，M2集成分支尚未合并main。
