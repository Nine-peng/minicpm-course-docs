# M0-A：来源、环境与加载准备

- phase：M0；purpose：smoke；machine_id：local-laptop-01。
- 日期：2026-12-01（Asia/Shanghai）。负责人：A 彭丽诚；环境准备由 Codex 执行；FP16 文件由 A 按指导建立，真实生成由 A 在 PowerShell 执行；Codex 核验归档并整理提交。
- 范围：分支、来源核验、独立环境、GPU 运算检查与 FP16 三条真实生成；FP16 冒烟通过，整体 M0 尚未通过。
- 核心分支：`feat/m0-model-loader`；起点/本次检查 HEAD：`f540917b9437aeda9b79210c167928b1684914c7`。
- 资料分支：`docs/m0-a-evidence`；同步后起点：`4250688519d35b141795ea86ec8485f7b57cac28`。
- 原始运行发生在上述 HEAD 加未提交实现的工作区；归档保留实际脚本、配置和 SHA256。后续提交与原运行分别登记，不改写原始记录。
- 环境：[environment-A.md](../docs/environment-A.md)；来源：[sources.md](../references/sources.md)。
- 模型及 tokenizer：`openbmb/MiniCPM5-1B`，revision `ac83f813ba7da263c51a9f3ec37c2072597e54af`。
- baseline_run_id：不适用；无性能计时、预热、多轮重复或质量评分。

## 1. 分支与来源

从 `D:\Homework\COA project` 执行：

```powershell
git -C MiniCPM pull --ff-only origin main
git -C MiniCPM switch -c feat/m0-model-loader
git -C minicpm-course-docs pull --ff-only origin main
git -C minicpm-course-docs switch -c docs/m0-a-evidence
```

核心仓库主线已是最新；资料仓库快进到上述 commit，包含用户将环境记录改名为 environment-A.md 的修改。保留该命名，并修正原有引用。

第 1–3 步来源查询与下载（当时仅小文件；后续 FP16 运行已下载权重）：

```powershell
$modelInfo = Invoke-RestMethod 'https://huggingface.co/api/models/openbmb/MiniCPM5-1B'
$modelInfo | ConvertTo-Json -Depth 30 | Set-Content -Encoding UTF8 .m0-setup/model-info.json
$rev = $modelInfo.sha
foreach ($name in @('README.md','config.json','tokenizer_config.json','chat_template.jinja')) {
    Invoke-WebRequest -UseBasicParsing "https://huggingface.co/openbmb/MiniCPM5-1B/resolve/$rev/$name" -OutFile ".m0-setup/$name"
}
Get-FileHash .m0-setup/README.md, .m0-setup/config.json, .m0-setup/tokenizer_config.json, .m0-setup/chat_template.jinja -Algorithm SHA256
```

实际查询得到上述 revision。许可来自固定版本模型卡声明及其指向的上游 Apache-2.0 许可，校验值见来源表。非思考模式采用 `enable_thinking=False`；确定性生成待实现时使用 `do_sample=False`。

## 2. 独立环境与安装命令

工作目录始终为 `D:\Homework\COA project`，虚拟环境位于两个 Git 仓库之外。

```powershell
python -m venv .venv-m0
New-Item -ItemType Directory -Force .m0-setup/tmp | Out-Null
$env:TEMP = 'D:\Homework\COA project\.m0-setup\tmp'
$env:TMP = $env:TEMP
.\.venv-m0\Scripts\python.exe -m ensurepip --upgrade --default-pip
.\.venv-m0\Scripts\python.exe -m pip --version
```

首次 venv 的 ensurepip 因默认沙箱临时目录 PermissionError 失败。把当前进程 TEMP/TMP 指向工作区后，ensurepip 成功安装 pip 25.0.1；未修改全局 Python 或系统环境变量。

首次尝试：

```powershell
.\.venv-m0\Scripts\python.exe -m pip install --disable-pip-version-check --no-cache-dir torch==2.10.0 --index-url https://download.pytorch.org/whl/cu128 --progress-bar off --log .m0-setup/pip-torch.log
```

索引解析到 download-r2.pytorch.org，约数分钟后下载文件仍为 0 bytes，已停止该 pip 进程。对另一官方域名 download.pytorch.org 的 1 MiB Range 请求成功，因此改为直接指定同一官方 wheel：

```powershell
.\.venv-m0\Scripts\python.exe -m pip install --disable-pip-version-check --no-cache-dir 'https://download.pytorch.org/whl/cu128/torch-2.10.0%2Bcu128-cp312-cp312-win_amd64.whl' --index-url https://pypi.org/simple --progress-bar off --log .m0-setup/pip-torch-retry.log
.\.venv-m0\Scripts\python.exe -m pip install --disable-pip-version-check --no-cache-dir transformers==5.24.1 bitsandbytes==0.50.2 accelerate --index-url https://pypi.org/simple --progress-bar off --log .m0-setup/pip-hf.log
```

选 CUDA 12.8 wheel 的依据：[PyTorch 官方版本页](https://pytorch.org/get-started/previous-versions/) 提供 Windows/Python 对应构建；[bitsandbytes 0.50.2 构建表](https://huggingface.co/docs/bitsandbytes/v0.50.2/en/installation) 的 Windows CUDA 12.8 包含 sm120。版本号只是候选，以下实际运算结果才是本机环境证据。

直接 pip 下载仍慢，随后停止第二次下载，使用本地临时脚本 `.m0-setup/download_torch.py` 从同一官方 URL 按 HTTP Range 下载（12 个并发连接，每段 16 MiB；检查 Content-Range 与长度），拼接后核验官方索引提供的 SHA256：`fbde8f6a9ec8c76979a0d14df21c10b9e5cab6f0d106a73ca73e2179bc597cae`。下载日志保留在本机 `.m0-setup/download-torch.log`。完整命令：

```powershell
.\.venv-m0\Scripts\python.exe -u .m0-setup/download_torch.py *> .m0-setup/download-torch.log
.\.venv-m0\Scripts\python.exe -m pip install --disable-pip-version-check --no-cache-dir '.m0-setup/torch-2.10.0+cu128-cp312-cp312-win_amd64.whl' --index-url https://pypi.org/simple --progress-bar off --log .m0-setup/pip-torch-local.log
```

临时下载器仅为本机网络恢复手段；后续复现可以直接使用核心仓库 `course/environment-setup.md` 中带相同 SHA256 的官方 wheel URL，无需依赖该临时脚本。Windows 对正在写入文件的长度显示可能滞后；初次“0 bytes”是当时文件元数据观测，不能据此断言没有网络传输。

## 3. 实际验证

2026-12-01 15:15（Asia/Shanghai）实测通过。验证脚本是 `MiniCPM/course/scripts/check_environment.py`，检查依赖导入、CUDA 可用性、GPU FP32/FP16 矩阵乘法和小型 INT8/NF4 层前向运算。

```powershell
.\.venv-m0\Scripts\python.exe -m pip check 1> minicpm-course-docs/logs/m0-a-evidence/pip-check.txt 2>&1
.\.venv-m0\Scripts\python.exe MiniCPM/course/scripts/check_environment.py 1> minicpm-course-docs/logs/m0-a-evidence/environment-check.json 2> minicpm-course-docs/logs/m0-a-evidence/environment-check.stderr.txt
.\.venv-m0\Scripts\python.exe -m pip freeze --all
nvidia-smi --query-gpu=name,memory.total,driver_version,utilization.gpu,memory.used --format=csv
```

| 项目 | 实际结果 |
| --- | --- |
| Python | 3.12.10，独立 .venv-m0 |
| 主要依赖 | torch 2.10.0+cu128；transformers 5.24.1；bitsandbytes 0.50.2；accelerate 1.16.0；huggingface-hub 2.5.0 |
| GPU / 运行时 | RTX 5060 Laptop GPU，compute capability 12.0；CUDA 12.8；cuDNN 91002；构建包含 sm120 |
| pip check | No broken requirements found，退出码 0 |
| FP32 / FP16 矩阵乘法 | cuda:0 实际运算、同步，与 CPU 参考值精确一致 |
| synthetic INT8 小层 | Linear8bitLt；权重 int8；输出 float16、cuda:0；相对 L2 误差 0.00651034 |
| synthetic NF4 小层 | Linear4bit，quant_type=nf4；打包权重 uint8；输出 float16、cuda:0；相对 L2 误差 0.09288096 |
| 检查脚本结果 | status=passed，退出码 0，stderr 为空 |
| 电源 | 未接电、平衡模式；本次只检查功能 |

证据：

- [原始 GPU 检查 JSON](m0-a-evidence/environment-check.json) / [stderr](m0-a-evidence/environment-check.stderr.txt) / [pip check](m0-a-evidence/pip-check.txt)。
- [安装成功摘要及 wheel 校验](m0-a-evidence/install-receipt.txt) / [原始 pip freeze](m0-a-evidence/pip-freeze.txt) / [GPU 快照](m0-a-evidence/nvidia-smi.txt) / [来源元数据](m0-a-evidence/model-source.json)。
- 核心仓库 `course/requirements-m0-lock.txt` 保存全部精确版本；将原始 freeze 中的本机 torch wheel 路径替换为相同 SHA256 的官方 HTTPS URL，以便其他机器复现。
- 脚本 SHA256：`09959773108d68c79f80a8fbbb0d85529423f2de39b8cf3688b955cc11fbb01e`。运行代码是起点 HEAD 加未提交脚本，不能把结果归为已提交版本；当时尚未提交、推送或创建 PR；后续交接见下文。

小型量化层输入明确为 synthetic，只验证环境内核可执行；不能替代 MiniCPM 三种精度的真实加载、短生成、缓存和 batch 联调。

## 4. FP16 真实加载与生成

- run_id：`m0-fp16-20261201-204723`；记录开始时间：2026-12-01 20:48:41 +08:00。
- 执行人：A 彭丽诚；核验归档：Codex。退出码 0 来自 A 提供的 PowerShell 执行结果；JSONL 与归档脚本另外独立核验通过。
- 实际执行 HEAD：`f540917b9437aeda9b79210c167928b1684914c7` 加未提交实现。下列三项 SHA256 与当前实现、归档副本一致，未为了提交而更改执行代码。
- loader：`09cdd4dd1d3dbf703ed80e5ce80fca783d36e9b844df2a988081dee61fb0fe7b`。
- smoke runner：`39f2de4cc10c2a21ab6b46184697ff4bf4f76fcd76e5f2fdba1ffb958417f898`。
- 配置：`37ffecf4b9295da9d93d63221f0a0fa4455cffa23d3bd415380543e6aa31b8a2`。
- 完整证据：[JSONL](m0-a-evidence/m0-fp16-20261201-204723/m0-fp16-20261201-204723.jsonl)、[原始终端日志](m0-a-evidence/m0-fp16-20261201-204723/m0-fp16-20261201-204723.console.log)、[配置](m0-a-evidence/m0-fp16-20261201-204723/m0-fp16.json)、同目录的脚本副本、commit 与工作区清单。

运行目录和命令（run_id 为本次真实值，复跑时改为新值，脚本拒绝覆盖结果）：

```powershell
cd "D:\Homework\COA project\MiniCPM"
$env:HF_HOME = "D:\Homework\COA project\.hf-cache"
$env:TEMP = "D:\Homework\COA project\.m0-setup\tmp"
$env:TMP = $env:TEMP
$runId = "m0-fp16-20261201-204723"
..\.venv-m0\Scripts\python.exe -X utf8 -m course.scripts.smoke_loader `
  --config course/configs/m0-fp16.json `
  --output "course/results/$runId.jsonl" `
  2>&1 | Tee-Object -FilePath "course/results/$runId.console.log"
$runExit = $LASTEXITCODE
```

实际加载：`LlamaForCausalLM`，全部参数在 cuda:0，浮点参数均为 torch.float16；GPU RTX 5060 Laptop，CUDA 12.8，依赖版本与前述环境记录相同。固定模型/tokenizer revision、非思考模式、do_sample=false、cache=开、batch=1、max_new_tokens=32；三条请求逐条生成一次。

| request_id | 输入 token | 新生成 token（含终止 token） | 实际结果与人工检查 |
| --- | --- | --- | --- |
| smoke-001 | 23 | 28 | 缓存作用解释基本相关，但有“较 soon 访问”的中英混杂，原样保留；不宣称质量完全正确 |
| smoke-002 | 24 | 2 | 回答 42，算术正确；包含终止 token，提前结束正常 |
| smoke-003 | 21 | 32 | 英文回答开始列举 CPU，达到生成上限而截断；没有完整列出三个组件 |

功能结论：加载与三条非空生成通过；脚本 passed 只表示执行成功，不是质量评分。原始 JSONL 中文正常，终端进度条/中文乱码属于显示或管道编码问题，不修改原始证据。匿名 Hub 请求、Windows symlink 缓存及输出重定向警告已保留，未阻止本次完成。此次未采集性能或完整质量指标，不能作为 E00 基线。

权重已缓存，未提交到 Git：`model-00000-of-00001.safetensors`，实际 SHA256 `7ab8fd86563125929be78aeec8cb3969c7ed2ead3be1ab9d3ec0a9fa69c8660d`。

## 5. 交接与后续验收

**最新状态索引（2026-12-04）：** 下列首次 FP16 交接与发布段落按时间保留。当前三种精度与九组链路均已有实测证据，B 的推理入口已参与执行；待 B/C 对新增结果审阅和三人评审。直接核验请看本页末尾九组记录及 [M1 A 交接索引](M1-A-baseline.md#c-核验-m0-的入口)，不要将下方历史“仅支持 fp16”理解为现状。

B 从核心分支获取 `course/environment-setup.md`、`course/requirements-m0-lock.txt` 及 `course/fp16-handoff.md`，通过 `load_model(config)` 接收 model/tokenizer/metadata。当前仅支持 fp16；int8/nf4 明确报错。B 接入、C 审阅及组合测试尚未完成。


- [x] FP16 模型加载及三条短输入生成（功能冒烟，输出局限见上文）。
- [x] LLM.int8() 模型加载及三条短输入生成，见 2026-12-02 九组验证。
- [x] NF4 模型加载及三条短输入生成，见 2026-12-02 九组验证。
- [ ] B 复用统一模型接口，C 核验真实记录。
- [ ] 两仓库 PR 互链、C 审阅 A、三人完成 M0 评审。

当前只完成环境准备和 FP16 最小入口；其余未完成项保持未勾选。整体 M0 仍未验收通过。

### 提交对应关系

核心提交：`fffc0682214b96bd7cc238d9d93765e8f6af04a8`。原始运行仍保留起点 HEAD 与未提交状态；提交仅归档相同实现及交接文档，不伪称原运行是在此提交检出后进行。归档脚本/配置已逐字节与提交前工作区核对，全部匹配。

### 首次发布受阻记录（已于下文解决）

- 核心本地提交：`fffc0682214b96bd7cc238d9d93765e8f6af04a8`；资料证据本地提交：`36b58c44ce5b03b1f55544dfb35684f20071e6ec`（本发布状态将在后续资料提交补充）。
- 2026-12-01 尝试推送核心分支：首次 HTTPS 连接被重置，HTTP/1.1 重试连接 github.com:443 失败；远端任务分支未确认发布。
- GitHub 插件能够确认已登录 Nine-peng，但上传 Git blob 返回 403 Resource not accessible by integration；未创建远端提交或 PR。gh CLI 尚未登录。
- 本地已准备 B 接入说明和两份 PR 描述。待恢复本机 GitHub 连接及 Git 推送认证，或授予 GitHub 插件相应仓库写权限后，继续发布两个分支、创建目标为组内 main 的 PR 并互链。
- B 接入、C 审阅、PR 互链与合并均未完成；不把本地提交等同于远端交接完成。

### 发布完成与审阅入口（2026-12-01）

Git HTTPS 仍发生连接重置，改用已登录 Nine-peng 的 GitHub CLI 官方 Git Data API 上传对象。逐项验证 blob、tree 和 commit SHA，远端与本地一致，未重写实验代码或原始证据。

- 核心分支 feat/m0-model-loader：`fffc0682214b96bd7cc238d9d93765e8f6af04a8`；[核心 PR #1](https://github.com/Nine-peng/MiniCPM/pull/1)。
- 资料分支 docs/m0-a-evidence：原证据提交 `36b58c44ce5b03b1f55544dfb35684f20071e6ec`、受阻记录提交 `6f835ec1dc879b5d16259c71edc76a754edc0b96` 均已发布，本节由后续文档提交补充；[资料 PR #1](https://github.com/Nine-peng/minicpm-course-docs/pull/1)。
- 两 PR 描述互链，均以组内 main 为目标；未合并。此前 CLI 未登录的问题已解决，插件写接口仍 403，发布使用 CLI。
- B 可以获取核心任务分支，按 course/fp16-handoff.md 建立自己的 feat/m0-inference-smoke 分支并接入 FP16；无需等待量化实现。B 实际接入尚未验收。
- C 按组内分工审阅 A。未代替 C 审阅、未将 PR 合并或整体 M0 标为通过。

- [x] 两仓库任务分支已发布，PR 已创建并互链。
- [ ] C 完成代码和证据审阅。
- [ ] B 完成共享接口接入。

### 2026-12-02 B 的 FP16 借机执行

已接收 B 提供的 inference.py 和 smoke_inference.py，原版首次运行因加载配置缺失 device 失败。A（Codex 协助）在独立 test/m0-b-local-validation 分支完成接口、GPU 输入、非思考模板和 EOS/padding 计数适配，实际执行提交为 `3360671c53e03c5ea2c0f30b9196f1a189b78d75`。

实现人记 B 童晓涵，执行人记 A 彭丽诚；适配另列 A（Codex 协助）。FP16 的 cache=on/batch=1、cache=off/batch=1、cache=on/batch=2 共三组通过，退出码 0。缓存开关及单条/批量的共同请求输出、token 数、停止原因一致，批量左 padding 和 ID 映射已核验。原始代码不能直接通过，不能隐去适配。

完整证据和命令见 [B 借机执行记录](m0-b-local-validation/20261202-fp16/README.md)。INT8/NF4 六组尚未执行，B/C 审阅与整体 M0 评审未完成。本次代码及证据暂仅本地归档，未自动上传或替用户发送给 B。

### 2026-12-02 三种精度与 B 九组联调

A 已增加 INT8/NF4 分支并复用 B 确认的推理入口完成九组，退出码 0。实际执行提交 `429527cd6a19521336b51d4bece847f307e4cd9b`；完整命令、量化参数、模块和缓存 dtype、输出差异及原始数据见 [九组证据](m0-ab-nine-configs/20261202/README.md)。FP16 回归通过，INT8/NF4 均检查到 168 个量化模块，无 CPU 回退。同精度 cache 开/关及单条/批量结果一致。

B 已在用户转述中确认先前 FP16 三组；本次六组新增结果待 B/C 审阅。整体 M0 仍待三人评审与冻结，不提前标为通过。此前“INT8/NF4 未实现”等段落属于历史阶段记录，以本节最新结果为准。
