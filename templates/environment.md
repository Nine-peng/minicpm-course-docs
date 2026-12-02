# 实验机器环境：<machine_id>

复制到 `docs/environment-<machine_id>.md`，每台机器独立填写。不要覆盖其他机器记录；环境变更需记录日期及关联实验。现有 `local-laptop-01` 保留在 `docs/environment-A.md`。

| 字段 | 实际值 |
| --- | --- |
| 唯一 machine_id / 成员 / 记录日期 | 待填 |
| OS / 版本 / 原生或 WSL | 待填 |
| CPU / 核心与线程 / RAM | 待填 |
| GPU / 专用显存 / 驱动 | 待填；CPU 实验注明无 GPU |
| 实验盘类型 / 剩余空间 | 待填 |
| 电源模式 / 是否接电 / 后台负载 | 待填 |
| Python / 后端 / 依赖版本或 commit | 待填 |
| 编译器 / 构建参数 / 实际 CUDA 等运行时 | 待填，不适用则注明 |
| 模型 ID / revision / 权重及 tokenizer / 许可 | 待填 |
| 线程数 / 设备分配 / GPU offload | 待填 |
| 计时边界 / 同步方法 / 内存采样口径 | 待填 |
| 与组内约定配置的差异及原因 | 待填 |
| 对应基线 run_id / 配置 / 核心 commit | 待填 |

同一对照组除目标优化变量外保持条件一致；环境变化后重测对应基线。驱动显示的 CUDA 支持版本不等于实际安装的 Toolkit 或后端运行时版本。
