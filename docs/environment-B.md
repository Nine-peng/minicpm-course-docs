# 实验机器环境：personal-laptop-02

本页记录 B 模块成员（童晓涵）的个人开发电脑，用于 B 的接口冒烟与后续实验。硬件信息于 2026-12-01（Asia/Shanghai）通过 Windows 注册表、PowerShell、dxdiag 与各 Python 解释器实测读取；这是环境清单，不是性能测试结果。建议 machine_id 为 `personal-laptop-02`，待组长确认后使用。本机无 NVIDIA 独立 GPU，不能本地执行组内约定的 CUDA/量化推理路径。

| 字段 | 实际值 |
| --- | --- |
| 唯一 machine_id / 成员 / 记录日期 | `personal-laptop-02`（待组长确认） / 童晓涵（B） / 2026-12-01 |
| OS / 版本 / 原生或 WSL | Windows 11 专业版 64 位，25H2，10.0.26200 Build 26200.9974；原生 Windows，未安装 WSL |
| CPU / 核心与线程 / RAM | Intel Core Ultra 5 125H（14 核 4P+8E+2LPE，18 线程，Intel 规格）；本机 WMI 查询被拒绝，实际只读到 18 个逻辑处理器。RAM 32768 MB（系统可用 32254 MB） |
| GPU / 专用显存 / 驱动 | 无独立 GPU；Intel Arc(TM) Graphics 集成显卡（DEV_7D55），专用显存 128 MB、共享 18384 MB，驱动 32.0.101.6127（2024-10-11，WDDM 3.2）；另有 Intel AI Boost NPU；`nvidia-smi` 不存在，无 NVIDIA/AMD 独显 |
| 实验盘类型 / 剩余空间 | 物理盘 WD PC SN560 SDDP，NVMe SSD；分区 C 251.8 GB（剩 73.7）、D 200 GB（剩 16.1）、E 350 GB（剩 122.2）、F 150 GB（剩 23.8）。工作目录在 D 盘，D 盘余量偏紧，下载权重前需评估 |
| 电源模式 / 是否接电 / 后台负载 | 采集时电源方案“平衡”，未接电（电池 74%）；GPU 3D 引擎占用约 7.8%，CPU 占用未测。正式测量前需接电并固定电源方案 |
| Python / 后端 / 依赖版本或 commit | PATH 默认 Python 3.14.0（C:\Python314）；本机另有 3.13.2（E:\python，含 torch 2.11.0+cpu、torchvision 0.26.0，缺 numpy）、3.12.10、3.11、3.10.5、3.8。未安装 transformers / accelerate / bitsandbytes；项目专用虚拟环境尚未创建 |
| 编译器 / 构建参数 / 实际 CUDA 等运行时 | 无 nvcc、无 MSVC `cl`；torch 2.11.0+cpu 为 CPU 构建（`torch.version.cuda` 为空，`cuda.is_available()=False`），`torch.xpu` 不可用（xpu_count=0）。即本机实际运行时为纯 CPU，无 CUDA Toolkit |
| 模型 ID / revision / 权重及 tokenizer / 许可 | 候选 `openbmb/MiniCPM5-1B`（见技术选型），本机未下载权重，HF 缓存近乎为空；revision、权重精度、SHA256 与许可待组长确认后登记 |
| 线程数 / 设备分配 / GPU offload | torch 默认 CPU 线程 14；设备分配为 CPU-only；GPU offload 不适用（无可用加速设备） |
| 计时边界 / 同步方法 / 内存采样口径 | 尚未实现；计划按 experiment-plan：请求提交到首 token 为 TTFT、到末 token 为延迟，不含加载；CPU 计时用 time.perf_counter，CPU 推理无异步流，不做 cuda 同步；内存用进程 RSS 峰值并记录采样间隔 |
| 与组内约定配置的差异及原因 | 组内约定为 Transformers + PyTorch + bitsandbytes（需 CUDA）；本机无独显、无 CUDA，无法本地执行 INT8/NF4 量化与 GPU 路径。本机仅用于代码编写、接口联调、CPU 冒烟与记录；需要 GPU 的检查借 A 的 `local-laptop-01` 执行并记录实现人/执行人 |
| 对应基线 run_id / 配置 / 核心 commit | 待 M1 正式基线；核心仓库初始检出 `f4293a1a7bde05d1acce99488235792615fc241b`（代码来源版本，非性能基线） |

## 采集口径

OS 版本取 `HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion` 的 DisplayVersion/CurrentBuild/UBR，并用 dxdiag 复核为 Windows 11；CPU 型号取注册表 `CentralProcessor\0` 的 ProcessorNameString，逻辑处理器数取该键下子键数量；RAM 与集显显存取 dxdiag 报告（Memory/Display Memory/Dedicated Memory/Shared Memory）；GPU 型号与驱动取显示适配器注册表类键；物理盘型号取 `Services\disk\Enum`；分区容量取 `[System.IO.DriveInfo]`；电源方案取 `powercfg /getactivescheme`，接电状态取 `System.Windows.Forms.SystemInformation.PowerStatus`；Python 与依赖通过各解释器 `sys.version`、`importlib.util.find_spec`、`pip list` 读取；CUDA/XPU 可用性由 torch 运行时属性判定。

本记录为 2026-12-01 的快照；环境变化后需记录变更日期并关联实验，同时重测同机基线。驱动显示的 CUDA 支持版本不等于已安装的 Toolkit 或后端运行时版本。
