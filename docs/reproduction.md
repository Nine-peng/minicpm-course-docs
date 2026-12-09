# 复现指南

## 2026-12-09 正式 E00 入口

最新执行版本为核心 `9fd1b778cf1e8698bea916a2d4e3e99ae63f3c6c`，本次运行与局限见 [E00 归档说明](../logs/m1-e00/20261209/README.md)。性能模板为 `course/configs/m1-e00.performance.json`。质量 520 题均生成了无效格式，当前 `m1-e00.quality.json` 已退回不可运行草案；先修回答协议和少量试题，勿照旧重跑 520 题。本节替代下文“正式输入尚未冻结”的历史状态。历史实际配置仍在原始归档中保留。

已运行的本机实验不需要重跑。另一成员的一次独立安装与复现依旧待登记；可在可用 CUDA 机器或借机的新环境完成，记录本人执行及新 run_id，不要求 B/C 各跑一遍全部正式数据。以下给出今后确有需要时的正式运行入口，必须先按安装说明完成环境，在核心仓库根目录执行。另一机器应修改 machine_id 和真实环境说明；首次联网下载与缓存齐备后的离线运行分别处理。

```powershell
$python = '..\.venv-m0\Scripts\python.exe' # 独立环境须改为实际路径
$runLabel = 'm1-e00-' + (Get-Date -Format 'yyyyMMdd-HHmmss')
$machine = 'local-laptop-01' # 换机器必须修改
$notes = '填写实际接电、电源方案、后台负载；torch threads=1，RSS=10ms'
# 先检查实际接电与环境；不得直接把上面的提示词当真实条件存档。
foreach ($purpose in @('performance')) { # quality 暂停；完成修订和小样本验证后另行冻结
    $bundle = "course/results/$runLabel/$purpose"
    & $python -X utf8 -m course.scripts.prepare_m1_run "course/configs/m1-e00.$purpose.json" --output-dir $bundle --machine-id $machine --environment-notes $notes
    if ($LASTEXITCODE -ne 0) { throw '准备失败，停止运行' }
    & $python -X utf8 -m course.scripts.run_experiment "$bundle/config.json" --output "$bundle/records.jsonl" *> "$bundle/console.log"
    $runExit = $LASTEXITCODE
    $runExit | Set-Content "$bundle/exit-code.txt"
    if ($runExit -ne 0) { throw '运行失败，保留现场及日志' }
    & $python -X utf8 -m course.scripts.validate_m1_records "$bundle/records.jsonl"
    if ($LASTEXITCODE -ne 0) { throw '校验失败' }
    & $python -X utf8 -m course.scripts.summarize_m1_records "$bundle/records.jsonl" > "$bundle/summary.json"
    if ($LASTEXITCODE -ne 0) { throw '汇总失败' }
}
```

准备工具绑定执行时实际 HEAD，不修改旧记录 SHA；两种 purpose 串行，输出拒绝覆盖。环境快照、执行人、退出码与原始 JSONL 均需保留。质量正确数以固定 520 分母计算；性能汇总排除 192 条预热，保留 480 条正式请求。旧 smoke/validation 的 3 条输入不属于正式 E00 数据。

## 以下为此前 validation 记录与说明

2026-12-08补充：核心已新增 `course/scripts/prepare_m1_run.py`，用实际HEAD和原字节输入生成独立运行目录，操作见核心 `course/m1-run-guide.md`。已完成一次不加载模型的[准备演练](../logs/m1-a-run-preparation/20261208/README.md)。下面历史validation命令保留；下一次实际运行优先使用准备工具生成的新配置，避免沿用模板中的旧code_commit。正式性能/质量草案仍不可运行。

更新：2026-12-08。M0 已通过，M1 统一入口的首次真实 validation 已成功；正式 E00 性能/质量命令等待输入和测法冻结。本页不将 validation 标成正式基线。

## 版本与安装

- 安装步骤和精确依赖复用核心 `course/environment-setup.md`、`course/requirements-m0-lock.txt`，本机环境见 [environment-A.md](environment-A.md)。不因进入 M1 升级库或重下缓存。
- 已验证运行代码 SHA：`9b71a91a90a07ed023e1dc4a2240deb2aae99e9d`；验证配置为核心 `course/configs/m1-e00.validation.json`，输入为 `course/benchmarks/prompts.smoke.jsonl`。原样快照见 [运行证据](../logs/m1-validation/20261208/README.md)。配置是在该代码上新增，后续配置/文档提交不改变运行代码。
- 若检出上述历史 SHA，需要从证据目录将 `config.executed.json` 复制到核心 `course/configs/m1-e00.validation.json`。其 prompts_path 相对 configs 解析，不相对终端当前目录。
- 首次下载须有固定 revision 的权重来源；离线设置只适用于缓存已齐备的机器。不同平台按安装文档选择兼容 wheel。

## 另一成员复现一次时执行

已通过的本机联调不需要为了阅读本页重复运行。独立安装验证与另一成员运行复现合并为同一次任务；实现人、执行人、机器和新 run_id 均登记。换机器必须修改 machine_id、环境说明；更改代码时据实际 HEAD 更新 code_commit，保留旧记录。

以下为现有 Windows 本机路径；新环境替换解释器路径。工作目录必须为核心仓库根目录。

```powershell
Set-Location "D:\Homework\COA project\MiniCPM"
$python = "D:\Homework\COA project\.venv-m0\Scripts\python.exe"
$env:HF_HOME = "D:\Homework\COA project\.hf-cache"
$env:HF_HUB_OFFLINE = "1"
$env:TEMP = "D:\Homework\COA project\.m0-setup\tmp"
$env:TMP = $env:TEMP
$runLabel = "m1-validation-" + (Get-Date -Format "yyyyMMdd-HHmmss")
$output = "course/results/$runLabel.jsonl"
New-Item -ItemType Directory -Force course/results | Out-Null

# 使用与实际代码、机器相符的 validation 配置；不得覆盖历史记录。
& $python -X utf8 -m course.scripts.run_experiment course/configs/m1-e00.validation.json --output $output *> "course/results/$runLabel.console.log"
$runExit = $LASTEXITCODE
if ($runExit -ne 0) { throw "运行失败：$runExit；保留日志和不完整 JSONL" }
& $python -X utf8 -m course.scripts.validate_m1_records $output
if ($LASTEXITCODE -ne 0) { throw "结果校验失败" }
& $python -X utf8 -m course.scripts.summarize_m1_records $output > "course/results/$runLabel.summary.json"
if ($LASTEXITCODE -ne 0) { throw "汇总失败" }
```

预期：load/complete 均为 ok；6 条请求（3 warmup + 3 validation），synthetic=false；汇总仅含3条 validation。生成 tokens 按实际 EOS 记录，不强求128。TTFT/纯解码吞吐/单独请求延迟目前为空，原因写入每条记录；call_wall_ms 是完整 B 调用同步耗时。详细边界见证据 README。

## 正式 E00 待补

1. C 固定性能输入与独立质量输入，登记来源、许可、版本、哈希、抽样与评分；不能把三条 smoke prompt 当正式质量集。
2. B/C 确认可用事件与计时、缺失指标的影响；三人冻结方法。A 生成 purpose=performance/quality、status=frozen 的独立配置并绑定实际代码 SHA。
3. 性能配置默认候选为完整输入集2轮预热、至少5轮重复，生成上限128；正式运行前记录接电、电源、后台负载、线程及 GPU 条件。
4. A 执行正式性能和质量两类任务，保存所有原始样本及失败，C 校验和重建汇总。其他实际实验机器各自建立 E00，同机计算后续收益。

正式输入/方法确认前，`m1-e00.draft.json` 仍保持不可运行，不复制 validation 的一次采样充当正式基线。M2/M3 优化与绘图命令尚待实现。
