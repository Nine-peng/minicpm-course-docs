# M0 三种精度 × 缓存/批处理：九组实测

日期：2026-12-02（Asia/Shanghai）；machine_id=local-laptop-01；phase=M0；purpose=smoke。
A 彭丽诚负责加载器与执行，B 童晓涵负责推理/冒烟脚本。B 新提供的两个 (1).py 文件与提交 3360671 中的适配版逐字节相同；本次未修改 B 脚本。Codex 协助 A 增加量化分支、执行、核验和发布。

实际执行 commit：429527cd6a19521336b51d4bece847f307e4cd9b；分支 test/m0-b-local-validation，包含 3360671。运行开始时仅有未跟踪 logs/ 旧结果，执行代码已经提交；JSONL 原样保留该工作区状态。退出码 0。

## 复现命令

核心仓库根目录运行，使用已有 .venv-m0 环境。首次下载缓存不属于本次运行，当前使用已缓存的固定模型版本：

```powershell
$env:HF_HOME = "D:\Homework\COA project\.hf-cache"
$env:HF_HUB_OFFLINE = "1"
$env:TEMP = "D:\Homework\COA project\.m0-setup\tmp"
$env:TMP = $env:TEMP
..\.venv-m0\Scripts\python.exe -X utf8 -u -m course.scripts.smoke_inference --precisions fp16,int8,nf4 --out logs/m0-b-smoke-2.jsonl
```

复跑必须换新输出名，防止覆盖原始证据。模型/tokenizer revision 均为 ac83f813ba7da263c51a9f3ec37c2072597e54af；torch 2.10.0+cu128、transformers 5.24.1、bitsandbytes 0.50.2、accelerate 1.16.0。生成上限 32、do_sample=false、非思考模板。每种精度加载一次，各组合各运行一次，无正式性能测量。

## 加载与量化核验

同一 load_model(config) 返回 model/tokenizer/metadata，设备明确 cuda:0，未回退 CPU 或其他精度。FP16 无量化模块；INT8 和 NF4 均有 168 个实际 bitsandbytes 量化线性层。

- INT8：LLM.int8()，threshold=6.0，CPU offload=false，has_fp16_weight=false；实际量化权重 torch.int8。
- NF4：quant_type=nf4，compute_dtype=float16，double_quant=false，storage=uint8；实际 quant_state 和 compute_dtype 均检查。
- 非量化模块及 dtype、完整量化配置、量化模块名称逐项写入 meta。浮点参数保持 FP16。
- 每次加载做一次单 token forward 探测实际 KV Cache；三种精度均为 torch.float16、cuda:0。该探测是功能检查，不属于正式预热或性能基线。

## 九组结果

| precision | cache | batch | 请求 token 数 | 结果 |
| --- | --- | --- | --- | --- |
| fp16 | on | 1 | 28 / 2 / 32 | 通过 |
| fp16 | off | 1 | 28 / 2 / 32 | 通过 |
| fp16 | on | 2 | 28 / 2 | 通过 |
| int8 | on | 1 | 24 / 2 / 32 | 通过 |
| int8 | off | 1 | 24 / 2 / 32 | 通过 |
| int8 | on | 2 | 24 / 2 | 通过 |
| nf4 | on | 1 | 32 / 2 / 32 | 通过 |
| nf4 | off | 1 | 32 / 2 / 32 | 通过 |
| nf4 | on | 2 | 32 / 2 | 通过 |

共 24 条请求结果，batch=1 每组跑三条，batch=2 跑前两条。所有配置输出非空、ID 映射一致、无错误或 fallback warning。三种精度分别核对 cache 开/关输出完全一致，单条/批量共同请求输出、token 数、停止原因完全一致。batch=2 均有 1 个真实左 padding token，第二条均回答 42、生成 2 token 后 EOS，未把补齐计入长度。cache off/batch=2 按范围跳过。

## 局限与审阅

跨精度输出不同，保留原始回答；FP16 第一条仍含 soon。所有精度第三条达到 32-token 上限，NF4 第一条也达到上限而截断。功能通过不等于完整质量评测通过。elapsed_ms 为原模块诊断数据，不能用于性能收益计算。九组证据满足最小运行链路检查，但三人评审、证据/配置冻结及 M1 范围确认仍待完成，整体 M0 不自动标为通过。

terminal-output.log、m0-b-smoke-2.jsonl、commit.txt 为回传 B 的三项。source/ 保存实际执行代码与配置；verification.json 为逐项对照结果；sha256.json 为归档文件校验值。

## 发布与交接

验证分支：https://github.com/Nine-peng/MiniCPM/tree/test/m0-b-local-validation ，已发布，包含 3360671 与实际执行提交 429527c。A 的 feat/m0-model-loader 分支对应提交 bcf9eb103bd99f0dc30aa70d56d3bfe097a92881；加载器文件逐字节与执行版本一致，分支间提交号不同不改变执行证据。B 可合入 A 的分支继续维护自己的推理代码。
