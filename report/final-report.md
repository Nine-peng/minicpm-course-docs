# MiniCPM 端侧推理优化

## 摘要

本项目在 RTX 5060 Laptop GPU 上比较 FP16、INT8、NF4、KV Cache 开关、批处理和长度分桶。FP16 batch=2 的同步吞吐为 38.03 ± 1.09 token/s，较 FP16 batch=1 提高 123.10%。NF4 batch=2 的同步吞吐为 22.35 ± 0.57 token/s，较 FP16 batch=2 低 41.24%，CUDA allocated 峰值低 43.32%。固定 520 题 v3 质量协议下，NF4 batch=2 答对 127 题，A 选项占 95.58%。


## 背景、目标与实验环境

章节负责人：A 彭丽诚；2026-12-13。背景目标是研究固定MiniCPM文本模型在单机GPU上的权重量化、KV Cache开关、批处理和长度分桶；通过已有实测观察吞吐、同步调用耗时、内存及固定任务质量之间的取舍。项目实现共享加载、推理与测量入口，使单项和组合结果可追溯，而非提出新的量化算法。

### 实验系统

| 项目 | 已记录环境 |
| --- | --- |
| 机器 | local-laptop-01，Windows 11，原生Windows Python |
| CPU / RAM | AMD Ryzen AI 7 H 350，8核16线程；可见内存约31.12 GiB |
| GPU / 驱动 | NVIDIA GeForce RTX 5060 Laptop GPU，8151 MiB；驱动591.44 |
| Python / 依赖 | Python 3.12.10；torch 2.10.0+cu128；transformers 5.24.1；bitsandbytes 0.50.2；accelerate 1.16.0；psutil 7.2.2 |
| 模型与tokenizer | openbmb/MiniCPM5-1B；固定revision ac83f813ba7da263c51a9f3ec37c2072597e54af |
| 运行设置 | cuda:0；确定性生成、seed42、非思考模式；torch线程1；RSS采样10 ms |

环境来源见[机器记录](https://github.com/Nine-peng/minicpm-course-docs/blob/06044ebd5b65a8acd2c30d0d26d9c84e95139a74/docs/environment-A.md)和各运行environment-before.json。驱动支持上限不等于PyTorch实际CUDA运行时；本项目使用CUDA 12.8对应的PyTorch构建，未将它描述为自行编译CUDA工具链。硬件清单不等于整个实验期间负载恒定的证明。

系统由三层组成：A加载器返回模型/分词器/真实元信息；B推理入口接收请求与显式批次计划，返回逐请求输出和批次诊断；C runner冻结配置、同步计时、采样内存、保存记录并评分。每个物理批次正式计时一次。原始记录与统计图表分别保存，执行SHA和最终Git合并SHA分别登记。

### 工作负载与选型依据

三种精度及共享接口已在M0验证；因此后续使用同一固定模型来源开展对照，而非按参数规模直接推断兼容性。M1冻结96条WikiText-2自然长度性能输入，以及52科各10题、共520题的C-Eval质量子集；输入来源、版本和抽样规则由C在最终来源表统一说明，不以自编smoke提示代替正式数据。

性能请求生成上限64 token，采用2轮全数据预热和5轮正式测量；质量使用v3单选约束，每题1个选项token、单次全量评估。旧自由生成质量失败记录保留为协议修订证据，不与v3分数混作相同测法。

正式运行启动前记录接电和低GPU后台占用，使用现有缓存串行执行；运行期间没有连续外部负载/频率监测。各方法引用历史同机数据，不跨机器计算加速比。完整计时与质量边界由C的测量章节及[M3报告](https://github.com/Nine-peng/minicpm-course-docs/blob/06044ebd5b65a8acd2c30d0d26d9c84e95139a74/docs/m3-results-and-metrics.md)说明。


## 工作负载与测量方法

性能使用固定 WikiText-2 的 96 条自然长度输入，每条最多生成 64 token。实验运行 2 轮全数据预热和 5 轮正式测量。每个物理批次测量一次同步 B 调用墙钟，涵盖调用内编码、生成与解码。整轮吞吐以实际生成 token 除以同步调用耗时之和。含准备吞吐在分母加上请求构建、测长、排序、组批和映射的完整外层耗时。吞吐以五轮均值 ± 样本标准差报告。

质量使用 C-Eval 固定 520 题，v3 将输出限制为一个 A/B/C/D token，失败和无效输出计零。旧生成协议普遍产生解释或截断，保留为方法修订记录。正式 TTFT、纯解码吞吐、独立请求延迟均未测。RSS 为周期采样峰值。CUDA allocated 与 reserved 分列。单项量化表使用五轮最大峰值，组合表使用逐轮峰值均值，E06 CUDA 峰值各轮相同。


## 量化设计与单项结果

章节负责人：A 彭丽诚；2026-12-13。本章使用已验收的 M1–M3 数据。背景与环境见[配套章节](https://github.com/Nine-peng/minicpm-course-docs/blob/06044ebd5b65a8acd2c30d0d26d9c84e95139a74/report/sections/system-background.md)，最终方案见[取舍章节](https://github.com/Nine-peng/minicpm-course-docs/blob/06044ebd5b65a8acd2c30d0d26d9c84e95139a74/report/sections/configuration-selection.md)。

### 设计目标与控制条件

本项目研究同一文本模型在笔记本GPU上的推理吞吐与显存占用，比较权重量化和批处理的独立及组合效果。量化的目标是降低权重存储需求，但端到端运行还包含输入编码、算子执行、反量化、缓存及输出解码，因此不能把权重位宽下降比例直接当作显存下降或吞吐提升比例。

固定模型与分词器为`openbmb/MiniCPM5-1B`，revision均为`ac83f813ba7da263c51a9f3ec37c2072597e54af`。原模型配置声明BF16，本项目参考加载显式使用FP16；FP16、INT8、NF4均来自同一模型来源，没有更换模型或自行训练。所有配置指定`cuda:0`，不使用自动CPU回退。加载、分词器与运行依赖的证据见[环境记录](https://github.com/Nine-peng/minicpm-course-docs/blob/06044ebd5b65a8acd2c30d0d26d9c84e95139a74/docs/environment-A.md)与[来源登记](https://github.com/Nine-peng/minicpm-course-docs/blob/06044ebd5b65a8acd2c30d0d26d9c84e95139a74/references/sources.md)。

### 共享加载器与实际证据

三种精度共用核心仓库`course/src/model_loader.py`的`load_model(config)`入口，返回模型、分词器和实际加载元信息；B的推理入口及C的测量入口复用同一对象。设置如下：

| 配置 | 关键加载设置 | 实际证据与边界 |
| --- | --- | --- |
| FP16 | `dtype=torch.float16`，无bitsandbytes量化配置 | 参数位于cuda:0，浮点参数为FP16，量化模块数为0 |
| LLM.int8() | `load_in_8bit=True`，阈值6.0，CPU offload关闭，`llm_int8_has_fp16_weight=False` | 168个Linear8bitLt模块，量化权重为torch.int8；不表示所有模块/算子均为8位 |
| NF4 | `load_in_4bit=True`，quant_type=nf4，计算dtype=FP16，double_quant=False，storage=uint8 | 168个Linear4bit模块，4位权重以UINT8打包存储；实际计算与未量化浮点参数仍为FP16 |

本组直接使用后端提供的量化实现，没有实现新的量化算法，也没有额外的本组校准/微调过程。源模型仍是相同固定版本，不能把NF4标成“全模型所有计算均为INT4”。

仅有配置标签不能证明量化真实生效。加载器遍历实际模块，记录类型、权重存储dtype、设备及NF4量化状态，另以单token前向探针记录KV Cache的设备和dtype。已测缓存为cuda:0上的FP16，权重量化不等于KV Cache也被量化。探针用于加载证据，不是性能基准，其耗时不计入正式请求测量。

A的`quantization/e01.py`与`e06.py`分别对单项和组合配置执行加载后证据校验，拒绝缺少量化模块、错误设备、错误计算dtype或配置不匹配。E06还明确限定NF4/cache on/batch=2/original，正式运行继续由C校验请求与实际批次。完整来源见[M0加载日志](https://github.com/Nine-peng/minicpm-course-docs/blob/06044ebd5b65a8acd2c30d0d26d9c84e95139a74/logs/M0-A-loader.md)、[M2量化日志](https://github.com/Nine-peng/minicpm-course-docs/blob/06044ebd5b65a8acd2c30d0d26d9c84e95139a74/logs/M2-A-quantization.md)、[M3集成日志](https://github.com/Nine-peng/minicpm-course-docs/blob/06044ebd5b65a8acd2c30d0d26d9c84e95139a74/logs/M3-A-integration.md)。

### 单项量化结果

性能使用同一96条输入、64新token上限、2轮全数据预热和5轮正式测量；每轮吞吐按实际生成token总数除以同步调用耗时之和，再报告均值和样本标准差。此处CUDA数值使用五轮最大分配器峰值，单位MiB。

| 配置（均cache on、batch=1） | 同步调用吞吐（token/s） | 相对FP16变化 | CUDA allocated / reserved峰值 |
| --- | ---: | ---: | ---: |
| FP16 | 17.048 ± 0.165 | — | 2144.9 / 2180.0 |
| INT8 | 5.807 ± 0.953 | −65.94% | 1502.9 / 1586.0 |
| NF4 | 14.292 ± 0.177 | −16.17% | 1215.6 / 1278.0 |

两种量化均降低测得的CUDA分配峰值，但本次均未提高batch=1调用吞吐。INT8轮间波动较大；其异常低RSS值不能解释成同比例CPU内存节省。NF4性能正式五轮生成30325个token，FP16为30470，吞吐已使用实际输出计数，不把短输出直接当作实现加速。完整对照和差异见[M2结果](https://github.com/Nine-peng/minicpm-course-docs/blob/06044ebd5b65a8acd2c30d0d26d9c84e95139a74/docs/m2-results-and-metrics.md)。

质量采用固定520题C-Eval子集、v3受限单选协议，每题输出一个A/B/C/D token；无效与失败计零，不调整分母。

| 配置 | 正确/520 | 准确率 | 相对FP16 | 无效/失败 |
| --- | ---: | ---: | ---: | ---: |
| FP16 batch=1 | 133 | 25.58% | — | 0/0 |
| INT8 batch=1 | 133 | 25.58% | 0.00个百分点 | 0/0 |
| NF4 batch=1 | 127 | 24.42% | −1.15个百分点 | 0/0 |

INT8与FP16总分相同但14题选项不同；NF4与FP16有40题选项不同，因此不能将相同总分解释为逐题一致。两档达到事前项目候选阈值：至少123/520、无效和失败均为0。这个门槛用于本组筛选，不是课程规定或质量保持的统计证明。

### 与批处理组合的实际权衡

M3将NF4与cache on、batch=2、原顺序组批组合。参考保持原机器、输入、模型、生成参数及计时/观测口径，使用已有E00、NF4 E01与FP16 E04记录，不将单项收益相乘。实际执行SHA为`f5fa6eaf2ee9d145c706b4a795582ace7067e5f9`。

E06同步调用吞吐为22.348±0.569 token/s，含完整准备成本为22.340±0.568 token/s。相对NF4 batch=1提升56.37%；相对FP16 batch=2的38.033±1.085 token/s降低41.24%。E06 CUDA allocated/reserved峰值为1209.95/1290.00 MiB，其中allocated较FP16 batch=2降低43.32%（约925 MiB）。此处各轮CUDA峰值相同，均值与五轮最大值相等。

组合质量仍为127/520，只有1题相对NF4 batch=1从A改为B，参考答案C，两者均错。组合输出A/B/C/D为497/21/0/2，A占95.58%；固定题集始终选A可得125/520，本次仅多答对2题。没有FP16 batch=2的520题质量记录，不能将组合与FP16 batch=1的质量差异全部归因于量化。详见[M3最终报告](https://github.com/Nine-peng/minicpm-course-docs/blob/06044ebd5b65a8acd2c30d0d26d9c84e95139a74/docs/m3-results-and-metrics.md)。

### 计算机组成解释与结论边界

权重压缩降低表示相同权重所需的存储位数，有利于容量受限场景；但GPU计算过程中仍有非量化模块、缓存、激活、工作区和分配器保留空间。吞吐还受反量化、算子实现、调度和数据复用等因素影响。现有实验支持“压缩后测得显存下降”和“此环境下不同配置吞吐不同”，尚不足以确定某个算子或访存环节是主瓶颈；没有profiler证据时，上述机制仅作可能解释。

本组结论限定于固定环境和协议。历史同机对照发生于不同日期，没有连续外部负载/频率监测，不声称统计显著性。正式TTFT、纯解码吞吐和独立请求延迟未测；批调用耗时不能替代单请求延迟。候选方案可用于展示速度与存储容量的取舍，不能推广为量化必然加速或通用质量不变。


## 推理路径与实验分析

章节实现与撰写：B 童晓涵；来源提交`636a8bdff144b6c629633106825f788b08980d1a`。A于2026-12-13接入并修正机制解释的证据边界、计时说明及图表复用建议；未改实验数值。

本节说明共享推理入口的设计、三项被测改动（E02、E04、E05）以及量化与批处理的组合实测（E06）。所有数值来自已有归档，不新增实验；方法贡献与框架既有机制分开标注。

### 1. 共享推理入口与调用关系

```text
load_model(config)                      # A：返回 model / tokenizer / 实际加载元信息
  → run_inference(model, tokenizer, requests, config,
                  cache_enabled, batch_size, batch_plan)
       1) 规范化请求，按 batch_plan 或 batch_size 分组
       2) 套非思考 chat template，左 padding 成批，返回 attention mask
       3) generate(use_cache=…, stopping_criteria=事件, prefix_allowed_tokens_fn=选项约束)
       4) 逐行在首个 EOS 处截断；生成数含终止 token，不含 padding
       5) 按输入顺序返回 results，并给出每个物理批次的成员、padding 与耗时
```

设计约束：

- 一次调用只做生成与映射，不复制加载、量化代码；NF4/INT8 只是换模型对象，入口不变。
- 缓存开关、批大小、组批顺序都是参数；后端不接受 `use_cache` 时直接失败，不回退成无缓存运行。
- 失败按批次记录：同批所有请求都带该 `batch_id` 与错误，质量分母不丢样本。
- 结果顺序始终等于输入顺序，分桶只改执行分组，不改输出顺序。

### 2. KV Cache 开关（E02，框架机制消融）

E02 关闭缓存与默认开启对照，其余条件不变。五轮同步吞吐 17.970 ± 1.626 token/s，相对开启的历史参考（17.048 ± 0.165）观测为 +5.41%。

- 这是**机制消融**，不是自研缓存优化：开关由推理框架提供，实验只确认它确实生效。
- 小样本 forward 诊断显示，开启时输入宽度为 72→1→1→1 且缓存长度增长；关闭时为 72→73→74→75 且无缓存对象。
- 关闭缓存理论上增加重算，但本次观测没有变慢，反而略快，这一历史对照不足以判定重算成本是否主导；轮间波动也明显（16.13–19.39 token/s）。因此**不能表述为“关闭缓存通常更快”**，也不据此提出自研缓存改动（E03 未立项）。
- 输出差异：10/480 条来自 2/96 条输入，两侧均生成 64 token，未证明差异成因，不声称严格等输出。

### 3. 真实批处理（E04）

batch=2、原顺序组批、cache on：同步吞吐 38.033 ± 1.085 token/s，相对 batch=1 参考的 17.048 为 **2.231 倍（+123.10%）**。

- 可能的收益机制是同一份权重服务两条请求，提高权重复用机会并摊薄部分 kernel 启动成本；这是 batching 的通用解释，不是新算法。本次未用 profiler 分离各因素，不能把该机制写成已确认的收益来源。
- 左 padding：批内按最长输入补齐，attention mask 标出真实位置；padding token 不计入生成数。每轮 padding 3616 token，占补齐后输入位置的 17.40%。
- 输出差异：15/480 条，来自 3/96 条输入，两侧均 64 token、停因相同，只观察到续写文字差异；未证明成因。
- **共用墙钟不能当逐请求延迟**：两条请求共享一次调用耗时，本条数据不能推出单请求 TTFT 或独立延迟，报告不填这些指标。正式吞吐分母是C每物理批一次的同步调用耗时；B返回的batch_elapsed_ms仅为诊断，不能替代正式分母。

### 4. 长度分桶（E05，本次实现的调度逻辑）

对同一请求全集按实际 token 长度稳定排序后组批，再按原 request_id 还原输出顺序；与原顺序组批共用 batch=2。

| 指标（每轮） | E04 原顺序 | E05 分桶 |
| --- | ---: | ---: |
| 含完整准备吞吐（token/s） | 38.016 ± 1.083 | 37.599 ± 0.474 |
| 准备成本（ms） | 71.289 ± 10.485 | 77.227 ± 12.853 |
| padding token | 3616 | 314（−91.32%） |
| padding 比例 | 17.40% | 1.80% |

- 吞吐观测变化 **−1.10%**，当前样本没有显示加速；准备成本只增加约 5.94 ms，而每轮同步调用约 160–162 s，差距不能主要归因于排序。
- padding 大幅减少却没有带来等比例时间下降，仅能说明本次 padding 数量下降未转化为观测吞吐收益；没有 profiler，不能据此判定 padding 是否为主导成本。
- 输出差异 10/480 条，两侧仍 64 token、停因相同。
- 该调度器是本次实现的主要方法贡献：测长 → 稳定排序 → 组批 → 逆映射；成本单独记账（准备阶段），不与同步调用耗时混算。

### 5. 量化与批处理组合（E06）

E06 = NF4 + cache on + batch=2 + 原顺序，是M3唯一新增的正式组合配置（性能 2 预热 + 5 正式，96 条/轮；质量 520 题一轮）。

| 配置 | 同步吞吐 tok/s | CUDA allocated / reserved 峰值 MiB |
| --- | ---: | ---: |
| E06 NF4 batch=2 | 22.35 ± 0.57 | 1209.95 / 1290 |
| E04 FP16 batch=2 | 38.03 | 2134.69 / 2188 |
| E01 NF4 batch=1 | 14.29 | 1215.57 / 1278 |
| E00 FP16 batch=1 | 17.05 | 2144.91 / 2180 |

- 相对 E04：吞吐 **−41.24%**，CUDA allocated 峰值 **−43.32%**（约 925 MiB）；即组合比 FP16 batch=2 慢，但显存明显更低。
- 相对 E01（去批处理）：吞吐 **+56.37%**；相对 E00：**+31.09%**。批处理在 NF4 上仍有效，但幅度小于 FP16。
- 质量：127/520（24.42%），与 NF4 batch=1 的 127 持平，比 FP16 参考低 1.15 个百分点，达到预设门槛（≥123、无效/失败为 0）；选项分布 A/B/C/D = 497/21/0/2，A 偏向仍然明显，只适用于固定题集与 v3 受限单 token 协议。
- 输出差异：相对 E04 有 375/480 条变化，相对 E01 有 30/480 条变化；差异与吞吐要一起解读，不把变快或变慢解释为严格等输出。
- 不能把 E01 的单项量化损失与 E04 的单项批处理收益相乘来预测组合，也不能把组合与 FP16 batch=1 的差异全部归因于量化（缺少 FP16 batch=2 的全量质量记录）。

### 6. 计算机组成视角的解释与边界

| 机制 | 预期影响 | 本次证据 | 观测结论与边界 |
| --- | --- | --- | --- |
| KV Cache | 省去每步对历史 token 的 K/V 重算，代价是缓存占用随上下文增长 | 关闭后未变慢，反而 +5.41%（观测） | 开关生效已验证；本次未观察到开启缓存的吞吐收益 |
| 权重量化 | 降低权重容量与访存字节，增加反量化计算 | NF4 吞吐 −16.17%，显存下降明显 | 本次显存峰值下降、batch=1吞吐下降 |
| 批处理 | 权重读取与 kernel 启动被摊薄，提高复用 | batch=2 吞吐 2.23 倍 | 观测吞吐提高；不证明具体硬件机制或单请求延迟降低 |
| 长度分桶 | 减少 padding 计算浪费 | padding −91.32%，吞吐 −1.10% | 输入padding数量下降；本次未观察到吞吐提高 |
| 组合 | 量化省显存、批处理提吞吐 | 比 E04 慢 41.24%、显存少 43.32% | 权衡成立，非叠加收益 |

表中预期影响是机制解释，实测列是观测结果；没有 profiler 支撑，不能据此确定硬件瓶颈。

### 7. 贡献边界与未实施项

- **E02**：框架缓存开关的机制消融，非自研实现；不写成优化成果。
- **E04**：真实批处理接入与正确性（padding、映射、失败归属），复用现有模型与生成接口。
- **E05**：本次实现的测长/排序/组批/逆映射调度器，是方法贡献；实测未加速，如实保留。
- **E06**：组合实测与权衡分析，不引入新算法。
- **E03 自定义缓存**：未立项、未实现，报告中不得写成已有成果。

### 8. 限制

1. 性能参考来自不同日期的同机历史运行，不是同轮交错对照；未连续监测外部负载与频率，不声称统计显著或排除全部环境干扰。
2. 正式 TTFT、纯解码吞吐、独立请求延迟未测；批次耗时不能反推单请求延迟。
3. 质量只有一轮 520 题，且存在强 A 选项偏向；结论限于固定题集与 v3 协议。
4. 输出差异的具体成因未定位，只能作为观测保留。


### 已验收图表

![E04 与 E05 分桶成本和吞吐](../figures/m2/bucketing-cost.png)

图 1　FP16 batch=2 同请求集五轮测量。含准备吞吐与 padding 的变化见 [M2 归档](https://github.com/Nine-peng/minicpm-course-docs/blob/06044ebd5b65a8acd2c30d0d26d9c84e95139a74/docs/m2-results-and-metrics.md)。

![E06 与参考运行的同步吞吐](../figures/m3/m3-e06-throughput.svg)

图 2　96 条每轮、五轮正式同步吞吐，误差线为样本标准差。见 [M3 归档](https://github.com/Nine-peng/minicpm-course-docs/blob/06044ebd5b65a8acd2c30d0d26d9c84e95139a74/docs/m3-results-and-metrics.md)。


## 方案选择与限制

章节负责人：A 彭丽诚；2026-12-13。结论依据[M2结果](https://github.com/Nine-peng/minicpm-course-docs/blob/06044ebd5b65a8acd2c30d0d26d9c84e95139a74/docs/m2-results-and-metrics.md)、[M3结果](https://github.com/Nine-peng/minicpm-course-docs/blob/06044ebd5b65a8acd2c30d0d26d9c84e95139a74/docs/m3-results-and-metrics.md)及其评审，不新增实验。

| 使用目标 | 本次结果支持的选择 | 必须同时说明的边界 |
| --- | --- | --- |
| 本工作负载下优先吞吐 | FP16/cache on/batch=2/original（E04） | 同步调用吞吐38.03 token/s；有少量输出差异；未测独立请求延迟和该配置520题质量 |
| 较低显存占用并保留batch=2 | NF4/cache on/batch=2/original（E06） | 吞吐22.35 token/s；较E04 allocated峰值低43.32%，吞吐低41.24%；质量受限协议下127/520且A偏向严重 |
| INT8用于吞吐提升 | 本次不推荐 | 虽降低显存，batch=1吞吐仅5.81 token/s；不推广成INT8在所有平台都慢 |
| 长度分桶默认加入组合 | 本次不加入 | padding减少91.32%，但含准备吞吐相对原顺序低1.10%；减少padding不等于已测端到端加速 |
| cache off替代正常基线 | 不采用 | E02为机制消融；+5.41%的历史观测不能证明关闭缓存通常更快 |

项目贡献是统一并验证了真实加载证据、请求/批次映射、完整准备成本和同步测量边界，使单项及组合的正负结果能够在同一组条件下解释。组合必须实际测量，本次NF4与batch=2组合相对NF4单请求更快，但没有超过FP16 batch=2，说明不同优化之间的收益不能直接相乘。

所有质量结论限制在固定520题v3协议内。E06虽达到预设门槛，但仅比始终选A多答对2题，不能据此保证开放式问答质量。报告应展示这一限制，而非只强调“质量达标”。没有独立机器复现、正式token延迟或profiler证据，后续研究可以针对这些问题展开，但不把它们列作当前额外实验任务。

吞吐以均值 ± 样本标准差呈现，性能变化以百分比呈现，准确率差以百分点呈现。显存以 MiB 计，区分 allocated、reserved 及各自的峰值汇总方式。


## 复现、来源与团队贡献

- 从资料仓库读取冻结配置、原始 JSONL、退出码、哈希及比较结果。离线统计使用核心仓库对应执行提交中的 `course.scripts.summarize_m1_records`、`course.scripts.compare_m2` 和 `course.scripts.compare_e06`。E06 执行提交为 `f5fa6eaf2ee9d145c706b4a795582ace7067e5f9`。参见 [复现说明](https://github.com/Nine-peng/minicpm-course-docs/blob/18462038a571d81a15a7e2abdfa70766c6b60e65/docs/reproduction.md)。
- 性能数据为 Salesforce/wikitext 的 WikiText-2 raw 子集，质量数据为 C-Eval 固定子集。版本、哈希和来源信息见 [来源索引](https://github.com/Nine-peng/minicpm-course-docs/blob/18462038a571d81a15a7e2abdfa70766c6b60e65/references/sources.md)。
- 彭丽诚（A）负责环境、量化、选型与统一执行和审阅。童晓涵（B）负责推理入口、缓存消融、批处理与分桶及其分析。张抒唱（C）负责测量契约、质量协议、比较统计及报告和答辩整合。见 [贡献记录](https://github.com/Nine-peng/minicpm-course-docs/blob/18462038a571d81a15a7e2abdfa70766c6b60e65/docs/contributions.md)。
- 上游候选范围和提交状态由 A 最终确认。交付入口见 [审阅索引](https://github.com/Nine-peng/minicpm-course-docs/blob/18462038a571d81a15a7e2abdfa70766c6b60e65/docs/final-delivery.md)。
