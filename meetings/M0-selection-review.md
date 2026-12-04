# M0 选型评审记录（证据已填，待三人确认）

- 整理日期：2026-12-04（Asia/Shanghai）。A 彭丽诚在 Codex 协助下整理；没有代填 B/C 的评审签名。
- 状态：技术证据与字段交接已齐，最终评审待确认；不是“已通过”的会议记录。
- 验证机器：local-laptop-01，见 [环境记录](../docs/environment-A.md)。
- 实际九组执行 commit：429527cd6a19521336b51d4bece847f307e4cd9b；不替换为后续集成 commit。

## 候选与实际证据

| 项目 | 证据值 |
| --- | --- |
| 模型/tokenizer | openbmb/MiniCPM5-1B；revision 均为 ac83f813ba7da263c51a9f3ec37c2072597e54af |
| 许可 | 来源登记为 Apache-2.0，见 references/sources.md |
| 环境 | Python 3.12.10；torch 2.10.0+cu128；transformers 5.24.1；bitsandbytes 0.50.2；accelerate 1.16.0；GPU 运行时 CUDA 12.8 |
| 模板与生成 | chat template、非思考；确定性生成，上限 32 tokens，提前 EOS 正常 |
| 设备 | RTX 5060 Laptop GPU；cuda:0，无 CPU 回退 |
| 精度 | FP16、LLM.int8()、NF4；量化参数/Cache dtype 见九组原始 meta |
| 原始输入 | course/benchmarks/prompts.smoke.jsonl，三条冒烟请求，不作为质量集 |

## 兼容性矩阵

各格均引用 [九组原始证据](../logs/m0-ab-nine-configs/20261202/README.md)。

| 精度 | cache 开、batch=1 | cache 关、batch=1 | cache 开、batch=2 |
| --- | --- | --- | --- |
| FP16 | 通过 | 通过 | 通过 |
| INT8 | 通过 | 通过 | 通过 |
| NF4 | 通过 | 通过 | 通过 |

## 接口与问题

- A/B：采用完整 load_model(config) 接口；已实测的适配版包含 GPU 输入、模板和 EOS/padding 修正。B 远端分支仍为早期版本，本地集成使用 429527c 的已测实现，避免回退。
- B 已在 [B 日志](../logs/M0-B-inference.md) 确认九组。输出请求映射、同精度缓存/单批对照均有证据；不能将输出一致本身视为缓存内部生效的唯一证明，参数传入另见 batch_checks。
- C 校验器 c7abb956 已接入原始日志，派生 21 批次、24 请求，21/21 字段及日志存在性检查通过，见 [本次交接](../logs/m0-abc-contract/20261204/README.md)。执行人为 A，不写作 C 重新运行模型。
- 保留局限：FP16 中英混杂，部分输出在 32 tokens 截断；功能成功不等于质量通过。M0 elapsed_ms 不能充当性能基线。

## 待三人确认的结论

- [ ] A/B/C 确认以上兼容性、版本与问题记录，同意通过 M0。
- [ ] 确认采用已测适配版作为集成基础并完成对应审阅，保留真实贡献来源。
- [ ] 将选型/配置冻结决定登记；更新 team-plan 为通过须以实际确认结果为依据。

M1 可继续开发和准备；正式 E00 仍需确认输入、质量集、测量口径及集成版本。A 固定配置/环境，B 提供默认推理和 token 事件，C 提供测量/评分/保存入口。下一次只做一次统一联调；安装复现与另一成员独立复现合并进行。没有代码变化、异常或证据缺口时，不重复九组冒烟。
