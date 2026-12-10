# 环境与选型记录

本页仅记录 `local-laptop-01`，不代表全组必须使用这台电脑。硬件信息于 2026-11-30（Asia/Shanghai）通过 Windows CIM、PowerShell 和 NVIDIA-SMI 读取；这是环境清单，不是性能测试结果。本组采用各自完成实验、按机器分组汇报；其他机器使用 [环境模板](../templates/environment.md) 新建记录，不能复用本页硬件信息。每组优化前后需在同机、相同控制条件下测量。

| 字段 | 值 |
| --- | --- |
| machine_id / 记录日期 / 采集方式 | `local-laptop-01` / 2026-11-30 / Codex 读取本机系统信息 |
| OS / 版本 | Microsoft Windows 11 家庭版 中文版，64 位；10.0.26200，Build 26200 |
| CPU / 物理核 / 逻辑核 | AMD Ryzen AI 7 H 350 w/ Radeon 860M；8 核 / 16 逻辑处理器 |
| RAM | 约 32 GB 级别；系统报告可见物理内存 33,413,771,264 bytes（约 31.12 GiB） |
| 独立 GPU / 专用显存 | NVIDIA GeForce RTX 5060 Laptop GPU；NVIDIA-SMI 报告 8151 MiB（约 8 GiB） |
| NVIDIA 驱动 | 591.44；Windows 驱动版本 32.0.15.9144；WDDM 模式 |
| 集成 GPU / 驱动 | AMD Radeon(TM) 860M Graphics；32.0.22032.6002；共享内存不计入独立 GPU 专用显存 |
| 物理磁盘 | YMTC PC411-1TB-B，SSD；1,024,209,543,168 bytes（约 1 TB） |
| 实验盘 | D 盘，NTFS；总容量 700,595,564,544 bytes（约 652.48 GiB），采集时剩余 595,472,445,440 bytes（约 554.58 GiB） |
| 电源模式 / 是否接电 | 采集时为“平衡”；未接外部电源，电池放电中。正式测试前统一接电和电源设置，并在日志中记录 |
| 后台负载快照 | NVIDIA-SMI 报告 GPU 利用率 0%、显存使用 0 MiB；存在图形进程，该快照不代表整个测试期间空闲。CPU 后台负载尚未测量 |
| Python / Git | 当前 PATH 对应 Python 3.12.10；Git 2.56.0.windows.4 |
| 编译器 / 构建参数 | 尚未核验；按选定后端补齐 |
| CUDA 等运行时 | 2026-12-01 实测 PyTorch CUDA 12.8、cuDNN 91002（9.10.2）；驱动支持上限仍为 CUDA 13.1。使用预编译 wheel，未安装单独 CUDA Toolkit |
| WSL | M0 第 1–3 步使用原生 Windows；未更改 WSL 环境 |
| 当前 Python 推理依赖 | 独立 `.venv-m0`：Python 3.12.10、torch 2.10.0+cu128、transformers 5.24.1、bitsandbytes 0.50.2、accelerate 1.16.0、huggingface-hub 2.5.0；全局 Python 未修改 |
| 推理后端 / 版本或 commit | Transformers + PyTorch；2026-12-02 已完成三种精度九组功能验证，实际执行 commit 429527cd6a19521336b51d4bece847f307e4cd9b；完整依赖见核心仓库 course/requirements-m0-lock.txt |
| 模型完整 ID / revision / 许可证 | openbmb/MiniCPM5-1B / ac83f813ba7da263c51a9f3ec37c2072597e54af / 官方模型卡声明 Apache-2.0；权重已下载并完成 FP16 加载 |
| tokenizer / revision / chat template | 与模型同仓库、同 revision；模板已读取，使用 add_generation_prompt=True、enable_thinking=False；tokenizer 实际加载通过 |
| 权重精度 / 量化格式 / 文件 SHA256 | 原模型 config 声明 BF16；FP16、LLM.int8()、NF4 实际加载与生成均已通过，具体参数见下方九组记录；小文件 SHA256 见来源表，权重 SHA256：7ab8fd86563125929be78aeec8cb3969c7ed2ead3be1ab9d3ec0a9fa69c8660d |
| 初始化来源 commit / 本组实验 commit | 核心仓库初始检出 `f4293a1a7bde05d1acce99488235792615fc241b`；这是代码来源版本，尚非性能基线；实际实验 commit 按每次日志登记 |
| 线程数 / GPU offload / 设备分配 | 九组模型及 Cache 均在 cuda:0，无 CPU 回退；M1 正式线程策略待三人确认 |

选型检查：模型架构能否被所选后端加载、量化是否支持、缓存能否控制、能否取得所需计时事件。通过实际小样本运行再冻结环境；不要仅凭参数规模估计可运行性。

## 2026-12-01 M0 环境验证补充

- 虚拟环境：`D:\Homework\COA project\.venv-m0`，在两个 Git 仓库之外。调用该环境的 `Scripts/python.exe`，无需激活或更改执行策略。
- 实际 GPU：RTX 5060 Laptop GPU，compute capability 12.0；PyTorch 构建包含 sm120。
- `pip check` 通过；GPU FP32/FP16 矩阵乘法与 CPU 参考一致；bitsandbytes INT8/NF4 小型 synthetic 层前向运算通过，输出在 cuda:0。具体版本、dtype、误差及脚本 SHA256 见 [原始 JSON](../logs/m0-a-evidence/environment-check.json)。
- stderr 为空。此次属于环境功能检查，无 MiniCPM 模型生成、性能测量或量化质量结论。
- 采集时仍未接电，电源模式为“平衡”；未改动系统设置。后续正式测量应统一接电条件。
- 模型来源、安装命令、下载问题和修复见 [M0-A 日志](../logs/M0-A-loader.md)；M0 仍待模型和组合验收。

## 正式实验前补齐

- 已建立原生 Windows 独立环境，后续真实模型验证若需调整依赖，保留本次版本及证据并记录变化。
- 核验推理后端对 GPU、模型架构、量化格式及缓存控制的支持，再冻结模型和配置。
- 接通电源，固定电源模式、线程数、GPU 分配和后台负载条件；本次没有修改系统设置。
- 每轮记录实际空闲内存/显存、温度及异常；磁盘剩余空间、电池和负载都是采集时快照。

## 采集口径

系统/CPU/内存/GPU 使用 `Get-CimInstance` 查询；磁盘使用 `Get-Volume -DriveLetter D` 与 `Get-PhysicalDisk`；电源方案使用 `powercfg /getactivescheme`，接电状态来自 `root/wmi` 的 `BatteryStatus`。

GPU 专用显存和驱动来自 `nvidia-smi --query-gpu=name,memory.total,driver_version,utilization.gpu,memory.used --format=csv`。Python 依赖通过当前解释器的 `importlib.metadata` 检查，不包含其他环境。容量换算采用 1 GiB = 2^30 bytes、1 MiB = 2^20 bytes。

## 2026-12-01 FP16 生成补充

A 已执行三条短生成，参数设备均为 cuda:0、浮点参数均为 FP16。输入/输出与局限见 [M0-A 日志](../logs/M0-A-loader.md#4-fp16-真实加载与生成)。此前 synthetic 环境测试和本次真实模型生成分别保留，不将任一项视为整体 M0 通过。

## 2026-12-02 量化与组合验证

同一环境已完成 FP16/LLM.int8()/NF4 九组检查。量化线性层分别为 0/168/168，实际权重 FP16/INT8/打包 UINT8(NF4)，NF4 计算 dtype=FP16；所有模型参数及探测的 KV Cache 均在 cuda:0，缓存 dtype=FP16。完整量化参数、非量化模块及逐配置证据见 [九组记录](../logs/m0-ab-nine-configs/20261202/README.md)。整体 M0 仍待评审。

## 2026-12-04 M1 准备快照

现有虚拟环境的锁定依赖版本逐项匹配；未升级依赖或重新执行 GPU/模型检查。当前已接电，电源方案为平衡，未改系统设置。原始依赖、GPU 快照及日志哈希见 [准备记录](../logs/m1-a-preparation/20261204/preparation.json)，任务交接见 [M1 A 日志](../logs/M1-A-baseline.md)。本快照不代表未来实验时的电源、温度或后台负载；正式运行时另记。独立环境安装复现待最终依赖冻结后执行。

## 2026-12-08 M1 validation 执行补充

复用既有 .venv-m0、模型 revision 与缓存，无依赖升级。C 的统一驱动运行于 local-laptop-01，FP16/cuda:0/cache on/batch=1，torch intra-op线程1、RSS采样间隔10 ms；1轮预热+1轮验证，仅用于接口联调。加载和Cache probe排除在请求计时外。原始环境快照及结果见 [M1 validation](../logs/m1-validation/20261208/README.md)。当次电源方案为平衡，沙箱无法读取 CIM 电池状态，接电状态未核实、后台负载未控制；不作为正式性能环境证明。正式 E00 前需登记当次接电、电源和负载。

## 2026-12-09 E00 执行条件

用户接电后恢复执行。通过 Win32 GetSystemPowerStatus 核实启动前 ACLineStatus=1；运行中快照再次确认接电、电量100%。Windows 电源方案保持平衡，未修改系统设置。性能运行前 GPU 利用率0%、显存128MiB、温度42°C；驱动591.44，GPU 为 NVIDIA GeForce RTX 5060 Laptop GPU。性能和质量串行执行，原始前后快照随 [E00 结果](../logs/m1-e00/20261209/README.md) 归档。

复用 .venv-m0 与固定revision缓存，HF_HUB_OFFLINE=1，无安装或升级；Python3.12.10、torch2.10.0+cu128、transformers5.24.1、accelerate1.16.0、bitsandbytes0.50.2、psutil7.2.2。torch线程1，RSS间隔10ms。后台桌面应用未关闭，GPU时钟和温度未锁定，快照不等于全程恒定负载；后续优化须保持相同条件并记录偏离。
