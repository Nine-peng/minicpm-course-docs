# C 的 v3 质量协议：A 执行四题试跑

2026-12-10，local-laptop-01，原 `.venv-m0` GPU 环境。只运行一次固定四题，未跑正式520题，也未重跑性能E00/M0。

- C源提交：`f2e1ed6847089c255977ed976fc218329272515d`，原补丁见 [source.patch](source.patch)。
- 实际执行提交：`b4c0e81ec22e24a9ec5a0adc5d809d603440c38f`；run_id：`3f1fb413eda545f7b3f6c5a999c3e15b`。
- `smoke_passed=true`，运行和验收退出码均0，合法答案4/4，无效0、失败0；准确率 **1/4（25%）**。小样本用于协议验收，不是正式质量成绩。
- 协议 `ceval_constrained_option_v3`：只允许A/B/C/D四个不同token（54、55、56、57），每题生成1 token；`max_new_tokens`停止符合协议，不是v2的解释文本截断问题。参考答案仅用于评分，没有传入模型或限制选项集合。
- 补丁基于旧B接口；接入时保留当前StoppingCriteria/CUDA事件、use_cache拒绝即失败、计时边界，再添加受限解码参数。定向检查覆盖参数传递、cache拒绝、解析、四题输入与full配置锁定，通过；没有重跑旧测试套件。
- 配置B来源修正为1a9fd3e；通过prepare_m1_run绑定实际HEAD和输入快照。full模板保持draft_not_runnable，等待C确认与后续安排。

| 题目 | 输出 | 参考 | 得分 |
| --- | --- | --- | --- |
| ceval-accountant-22 | A | B | 0 |
| ceval-computer_network-8 | A | A | 1 |
| ceval-high_school_politics-8 | A | B | 0 |
| ceval-middle_school_physics-8 | A | D | 0 |

交付：[smoke4.jsonl](smoke4.jsonl)、[验收输出](review.jsonl)、[摘要](result-summary.json)、[实际配置](config.json)、[环境与准备记录](preparation.json)、[终端日志](console.log)。SHA256清单覆盖本目录除清单自身的文件；原始字节保留。

下一步：C确认小样本协议结果后，再安排一次新版520题；正式指标口径/限制仍需收口，M1尚未整体验收。性能E00、旧质量与v2试跑记录均保留。
