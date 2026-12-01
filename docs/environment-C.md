
# 环境与选型记录

本页记录个人开发电脑环境，不代表全组统一实验机器 `local-laptop-01`。硬件信息于 2026-12-01 通过 Windows CIM、PowerShell 读取；这是环境清单，不是性能测试结果。本人使用个人电脑进行代码开发和初步测试，正式性能实验以组内统一实验安排为准。建议 machine_id 为 `personal-laptop-01`，待组长确认后使用。

| 字段 | 值 |
| --- | --- |
| machine_id / 记录日期 / 采集方式 | `personal-laptop-01`（待组长确认） / 2026-12-01 / Windows PowerShell、CIM 命令读取本机系统信息 |
| OS / 版本 | Windows 10 Home China，64 位；WindowsVersion 报告为 2009，Build 26300；原生 Windows，详细版本待通过 winver 核实 |
| CPU / 物理核 / 逻辑核 | AMD Ryzen 7 7730U with Radeon Graphics；8 核 / 16 逻辑处理器 |
| RAM | 系统报告总物理内存约 13.84 GB |
| 独立 GPU / 专用显存 | 未检测到 NVIDIA 独立 GPU；当前使用 AMD Radeon 集成显卡。系统 AdapterRAM 报告值为 2 GB，不作为专用显存结论 |
| NVIDIA 驱动 | 未检测到 NVIDIA GPU，nvidia-smi 命令无法使用 |
| 集成 GPU / 驱动 | AMD Radeon (TM) Graphics；驱动版本 31.0.21914.7005 |
| 物理磁盘 | 待补充 |
| 实验盘 | C 盘；采集时已用空间约 184.10 GB，剩余约 15.90 GB；其他磁盘待查询 |
| 电源模式 / 是否接电 | 采集时为“平衡”模式；是否接外部电源待确认。正式测试前按组内要求统一电源设置 |
| 后台负载快照 | 尚未测量；正式测试前记录 CPU、内存及 GPU 后台负载 |
| Python / Git | Python 3.13.5；解释器路径 `C:\Program Files\Python313\python.exe`；Git 当前未在 PATH 中检测到，待安装或配置 |
| 编译器 / 构建参数 | 尚未核验；按选定后端补齐 |
| CUDA 等运行时 | 未检测到 `nvidia-smi` 和 `nvcc`；当前未确认 NVIDIA CUDA 工具链，实际后端运行时待核验 |
| WSL | 尚未核验；本次采集使用 Windows PowerShell |
| 当前 Python 推理依赖 | 当前全局 Python 环境的 pip freeze 已获取，但不是小组项目专用依赖清单；项目依赖待确定 |
| 推理后端 / 版本或 commit | 待填 |
| 模型完整 ID / revision / 许可证 | 待小组确定模型后填写 |
| tokenizer / revision / chat template | 待填 |
| 权重精度 / 量化格式 / 文件 SHA256 | 待填 |
| 初始化来源 commit / 本组实验 commit | 待 Git 安装并获取小组仓库后填写 |
| 线程数 / GPU offload / 设备分配 | 待实验配置确定 |
| 与组内约定配置的差异及原因 | 个人开发电脑，非统一实验机器 `local-laptop-01`；使用 AMD Radeon 集成显卡，未检测到 NVIDIA CUDA 工具链。正式性能对比以组内统一实验机器及统一测试条件为准 |

选型检查：当前电脑具备 Python 开发环境，可以用于基准测试脚本开发、数据处理和初步测试。但由于使用 AMD 集成显卡，且尚未确认推理后端及模型支持情况，暂不确定是否能够承担正式模型推理性能实验。需要根据组内最终选型确认实验环境。

## 正式实验前补齐

- 确认个人 machine_id 和成员信息，避免与组内统一机器编号冲突。
- 安装或配置 Git，获取小组仓库并记录实际 commit。
- 建立项目专用 Python 虚拟环境，记录实际依赖版本。
- 确定模型、推理后端、模型权重及 tokenizer。
- 确认是否使用原生 Windows 或 WSL 作为实验环境。
- 核验后端对 AMD 显卡、CPU 推理及模型架构的支持情况。
- 确认实验盘剩余空间，当前 C 盘剩余约 15.90 GB，下载模型前需要评估存储空间。
- 正式实验时记录实际内存、显存、温度及后台负载。
- 每组优化前后需在同机、相同控制条件下测量；不同机器的结果应分组汇报。

## 采集口径

系统、CPU、内存和 GPU 信息使用 `Get-ComputerInfo`、`Get-CimInstance` 查询；磁盘空间使用 `Get-PSDrive C` 查询；电源方案使用 `powercfg /getactivescheme` 查询。

GPU 信息通过 `Get-CimInstance Win32_VideoController` 获取。系统报告的 AdapterRAM 为 2 GB，但由于当前使用 AMD 集成显卡，该值不能直接认定为独立显卡专用显存。

NVIDIA GPU 信息通过 `nvidia-smi` 查询，但当前命令无法使用；CUDA Toolkit 编译器通过 `nvcc --version` 查询，当前同样无法使用。

Python 版本及解释器路径通过 `python --version` 和 `sys.executable` 获取。当前依赖列表通过 `python -m pip freeze` 获取，属于系统全局 Python 环境，不代表小组项目专用环境。

本记录为 2026-12-01 的本机环境快照，后续环境发生变化时应记录变更日期并关联实验。
