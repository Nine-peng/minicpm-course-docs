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
| CUDA 等运行时 | NVIDIA-SMI 显示驱动支持 CUDA 13.1；当前 PATH 未发现 nvcc，不能据此认定已安装或未安装 CUDA Toolkit；实际后端 CUDA 运行时待核验 |
| WSL | 已列出 Ubuntu 与 docker-desktop；本次采集使用 Windows，尚未选定原生 Windows 或 WSL 实验环境，也未核验发行版版本 |
| 当前 Python 推理依赖 | 当前 Python 的包元数据中未检测到 torch、transformers、accelerate、bitsandbytes、llama-cpp-python；不代表其他虚拟环境或 WSL 中没有安装 |
| 推理后端 / 版本或 commit | 待填 |
| 模型完整 ID / revision / 许可证 | 待填 |
| tokenizer / revision / chat template | 待填 |
| 权重精度 / 量化格式 / 文件 SHA256 | 待填 |
| 初始化来源 commit / 本组实验 commit | 核心仓库初始检出 `f4293a1a7bde05d1acce99488235792615fc241b`；这是代码来源版本，尚非性能基线；实际实验 commit 按每次日志登记 |
| 线程数 / GPU offload / 设备分配 | 待填 |

选型检查：模型架构能否被所选后端加载、量化是否支持、缓存能否控制、能否取得所需计时事件。通过实际小样本运行再冻结环境；不要仅凭参数规模估计可运行性。

## 正式实验前补齐

- 确定原生 Windows 或 WSL，安装独立实验环境，记录实际依赖版本。
- 核验推理后端对 GPU、模型架构、量化格式及缓存控制的支持，再冻结模型和配置。
- 接通电源，固定电源模式、线程数、GPU 分配和后台负载条件；本次没有修改系统设置。
- 每轮记录实际空闲内存/显存、温度及异常；磁盘剩余空间、电池和负载都是采集时快照。

## 采集口径

系统/CPU/内存/GPU 使用 `Get-CimInstance` 查询；磁盘使用 `Get-Volume -DriveLetter D` 与 `Get-PhysicalDisk`；电源方案使用 `powercfg /getactivescheme`，接电状态来自 `root/wmi` 的 `BatteryStatus`。

GPU 专用显存和驱动来自 `nvidia-smi --query-gpu=name,memory.total,driver_version,utilization.gpu,memory.used --format=csv`。Python 依赖通过当前解释器的 `importlib.metadata` 检查，不包含其他环境。容量换算采用 1 GiB = 2^30 bytes、1 MiB = 2^20 bytes。
