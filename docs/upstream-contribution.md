# 上游贡献登记

更新：2026-12-14。**候选1小节与可应用补丁已完成，A已接受一次真实batch=2生成及后续离线核对；候选2不推进。已于2026-12-14提交[上游PR #403](https://github.com/OpenBMB/MiniCPM/pull/403)，等待维护者处理。** 原提案见[候选记录](upstream-candidate-B.md)，课程流程见[M4任务](m4-tasks.md#6-上游pr与课程交付)。组内PR不能代替向上游提交。

## 目标与已查信息

目标仓库：[OpenBMB/MiniCPM](https://github.com/OpenBMB/MiniCPM)。本次只读查看了[根目录](https://github.com/OpenBMB/MiniCPM)与[.github目录](https://github.com/OpenBMB/MiniCPM/tree/main/.github)：根目录有README、docs、demo、eval、quantize等；上述两层未看到CONTRIBUTING文件或PR模板，.github列出了ISSUE_TEMPLATE。这个观察不表示所有子目录都没有贡献规范，也不表示现有代码存在已确认缺陷。

本次进一步核对上游固定提交`8f2016e2220fd2c97ac4063d7cf5579dedd69034`的完整Git树（未截断）、中英文README、MiniCPM5-1B/2B的Transformers部署文档及其配套部署说明。树内未发现AGENTS.md、CONTRIBUTING、CODE_OF_CONDUCT或PR模板；.github包含issue模板。组织公共`.github`仓库查询返回404，因此不推定存在可读取的组织级要求。后续提交前仍检查目标版本与平台提示，不把“未发现”解释为不需要遵循维护者要求。

## A范围决定

1. **候选2不推进。** [固定版部署文档](https://github.com/OpenBMB/MiniCPM/blob/8f2016e2220fd2c97ac4063d7cf5579dedd69034/docs/deployment/transformers.md)的Generation defaults已列MiniCPM5-1B No-think与`enable_thinking=False`；[英文README](https://github.com/OpenBMB/MiniCPM/blob/8f2016e2220fd2c97ac4063d7cf5579dedd69034/README.md)的1B示例也已显式关闭。无需补同样说明，也无需新增开关对比实验。
2. **候选1作为文档增强推进，不宣称修复已确认的上游bug。** 当前部署文档的GPU/CPU示例均为一条对话，未包含两条不同长度对话的左padding与输出切片示例；已查看的1B README和配套部署说明也没有等价完整示例。不是声称整个生态不存在批处理示例。
3. **修改限定为`docs/deployment/transformers.md`中的一个独立小节。** B提供最小代码片段和简短解释，使用MiniCPM5-1B、两个不同长度输入、显式左padding/attention_mask、每条模板只加一次特殊token。按整个补齐输入宽度切出新增token，以原输入顺序关联request_id；不按各行非padding长度切输出。无排序时不引入逆排序框架，也不新增课程runner或分桶依赖。
4. **模式和输出边界。** 非思考示例明确仅针对1B，不将1B开关泛化到2B；保留上游既有安装和其他模式说明。代码应能作为文档示例独立阅读；输出数量与原请求对应。若报告生成长度，需去除EOS之后的批填充；最小示例也可只解码输出而不报告token统计，避免扩展成基准工具。
5. **验证只针对新片段。** B交代码及可执行环境下已有的语法/输入映射检查结果；无真实模型运行就注明未跑，不重装GPU环境或重跑M0–M3。A收到具体差异后检查实际模板、切片和映射；若仍缺真实运行证据，再只安排两条短输入的一次功能验证，不跑正式基准。

建议英文小节标题为`Batched inference with MiniCPM5-1B`。不新增独立demo目录，不修改量化/缓存算法，不带课程日志和数据。B片段已收到并经A修订，见[最终小节、补丁及验证记录](../logs/upstream-batching/20261213/README.md)。文档位置和1B范围已确定，PR草稿带真实验证说明。实际提交前核对当时上游状态；最终按既定范围提交PR #403。

## 候选接收与提交条件

B提供一个实际问题或可复用示例候选即可，说明受益者、当前行为、拟改位置、与本组代码的关系及已有验证。A核对是否仍适用、是否独立于本组路径/设备、是否可用小范围修改解决；如只有课程定制价值，则如实记录不适合该上游，不虚构缺陷。

选择后先形成具体差异、必要的定向验证、PR标题和说明，再安排实际提交。只有代码或接口确实改变才补受影响的验证；不重复M0–M3模型实验。提交后记录真实链接和维护者回复，不承诺合并。

| 登记项 | 当前值 |
| --- | --- |
| 候选问题与改动位置 | 候选1：部署文档中的1B批量推理小节；片段、补丁及PR草稿已准备 |
| 实际实现作者、提交协调人 | B原片段；A修订/验证及提交协调 |
| 已有验证及新增验证范围 | 新片段完成一次本机BF16/CUDA双输入生成，另以tokenizer离线复核修正验证脚本的返回类型比较；详见原始退出码和验证日志，未跑CI/基准 |
| 独立提交SHA / PR链接 | `f5db28895303b6b0e4b328e19c8f27c0fb9792ad`；[OpenBMB/MiniCPM #403](https://github.com/OpenBMB/MiniCPM/pull/403) |
| 提交日期 / review状态 | 2026-12-14已提交，等待维护者；未声称合并 |
| 与课程代码关系 | 提炼B已有左padding、模板和逐请求映射经验；不引用course/ |

上游实际提交项已完成，以PR #403为发布凭据。此前候选日志中的“未提交”描述保留为历史；维护者是否接受/合并以PR状态为准。
