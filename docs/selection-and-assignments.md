# 技术选型与接口设计

更新时间：2026-11-30。**本文件只回答“选什么、为什么选、模块怎样衔接”。** 保留原文件名以兼容已有链接，不再承载成员任务清单或阶段计划。

- 全项目职责及 M0–M4 总览：[team-plan.md](team-plan.md)
- 当前立即执行的任务：[m0-tasks.md](m0-tasks.md)
- 正式测量、对照矩阵与指标：[experiment-plan.md](experiment-plan.md)
- Git、实验交接与合并规则：[member-guide.md](member-guide.md)

## 1. 候选方案与状态

状态（2026-12-04）：**M0 九组实测及字段接口校验完成，最终三人选型确认待补**。精确版本、技术快照、局限与验收状态见 [M0 评审记录](../meetings/M0-selection-review.md)；正式性能测量尚未开始。

| 项目 | 当前候选 | 选择理由 |
| --- | --- | --- |
| 模型 | `openbmb/MiniCPM5-1B` 最终发布版本 | 规模较小、标准 Llama 架构、有官方 Transformers 入口 |
| 推理后端 | Transformers + PyTorch | 共享 Python 模型对象，便于组合量化、缓存与批处理 |
| 参考精度 | FP16；必要时经组内确认改 BF16 | 为主线建立明确的浮点参考 |
| 权重量化 | bitsandbytes LLM.int8() 与 4-bit NF4 | 通过同一加载入口接入，供后续推理模块复用 |
| 生成模式 | 非思考模式，优先确定性生成 | 控制提示模板和随机因素，实际配置需记录 |
| 初始验证设备 | 已登记的 `local-laptop-01` | 可先验证完整依赖链，不限制成员使用其他机器 |

模型架构和部署入口见[官方模型卡](https://huggingface.co/openbmb/MiniCPM5-1B)；量化集成见[Transformers 文档](https://huggingface.co/docs/transformers/v5.24.1/quantization/bitsandbytes)。

NF4 不等于纯整数 INT4，LLM.int8() 也保留部分高精度计算。配置分别记录权重格式、计算 dtype、未量化模块和缓存 dtype。权重量化不等于 KV Cache 量化，本项目不训练 LoRA。

## 2. 软件与硬件边界

- M0 必须验证实际 GPU 运算、模型生成和量化模块；仅 import 成功不足以证明兼容。
- 先尝试当前原生 Windows 环境，确有问题再评估 WSL。Python、PyTorch、驱动、CUDA 运行时与 bitsandbytes 构建应共同核验。[构建支持](https://huggingface.co/docs/bitsandbytes/v0.50.2/en/installation)
- 使用已发布版本，验证后冻结精确版本；不要把仓库历史依赖清单或文档版本直接认作已验证环境。
- 量化可能节省显存但不加速；小模型、反量化开销和 batch 都会影响结果。显存占用不等于权重文件大小。
- 当前范围是纯文本推理，不加入训练、多模态或多机服务。

## 3. 模块接口

以下是设计约定，不是已经存在的可执行 API。模块负责人只在 [team-plan.md](team-plan.md) 维护。

```text
配置与输入
  → load_model(config)
      返回 model、tokenizer、运行元信息
  → run_inference(model, tokenizer, requests, config)
      返回带 request_id 的输出、实际 token 数及可用事件
  → run_experiment(config)
      保存原始测量、质量结果和统计
```

- 加载入口支持 `fp16 / int8 / nf4`；推理入口复用模型对象，不复制量化加载代码。
- 配置至少记录模型/tokenizer revision、权重与计算 dtype、缓存策略、batch size、输入版本、生成规则、设备与 machine_id。
- M0 只需最小接口与调用示例；完整驱动、采样、统计和评分在 M1 继续实现。
- 不支持的配置必须明确失败；不能静默回退到其他精度或 CPU 后仍按原配置记结果。
- 公共接口变化要同步更新调用方和配置说明。

## 4. 为什么采用单后端主线

同一后端便于直接复用量化模块，并共用生成、计时和质量评估入口。它不会让不同精度输出必然相同，也不保证联合方案更快。

llama.cpp/GGUF 暂不进入主线。它仍可作为独立扩展研究，但不使用它的基线计算 Transformers 的优化收益。Transformers 可以加载 GGUF；当前 Llama 架构的相应路径会反量化，读取文件不等于保留 llama.cpp 的低比特执行方式。[GGUF 说明](https://huggingface.co/docs/transformers/v5.24.1/quantization/gguf)

不采用“某后端固定快 30%～60%”这样的先验数字，性能须在明确条件下测量。正式基线与联合实验的设计只在 [experiment-plan.md](experiment-plan.md) 维护。

## 5. 选型冻结和变更

M0 评审需记录模型与 tokenizer 的实际 revision、依赖精确版本、GPU 运行时、量化参数、提示模板、设备分配和证据链接。模板见 [M0 评审记录](../templates/m0-review.md)。

若候选方案失败，先排查版本、构建和设备；需要改变模型、后端或精度时，三人确认调整并重做受影响的冒烟检查。不能让模块分别换成互不兼容的后端后仍宣称完成选型。

参考来源核验于 2026-11-30；引用版本仅作为依据，不代表本机已安装。缓存控制与策略见 [Transformers 缓存文档](https://huggingface.co/docs/transformers/v5.24.1/en/kv_cache)。
