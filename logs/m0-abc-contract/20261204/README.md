# M0 A/B 真实记录接入 C 校验器

2026-12-04，A 彭丽诚执行，Codex 协助集成。C 张抒唱实现字段校验器，B 童晓涵实现推理模块，A 负责已记录的适配及本次格式转换。

## 来源与版本

- 原始九组模型执行：429527cd6a19521336b51d4bece847f307e4cd9b，local-laptop-01，见 [原始证据](../../m0-ab-nine-configs/20261202/README.md)。本次不启动模型、不重跑冒烟。
- C 校验器：核心分支 feat/m0-result-contract，commit c7abb956d535bbcd6438e4dcbbd55d166335afb1；源码来自 GitHub 连接器，工作文件保留所取源码字节，SHA256 见 verification.json。
- C 日志：资料分支 docs/m0-review，commit b15d04e4191cec420a533b0a9555db21e1c6bc0f；原文导入 [M0-C-records.md](../../M0-C-records.md)，其中旧的“待真实记录”状态由本次执行补充，不代 C 修改历史结论。
- B 九组确认日志已存在于资料 main 5b6b60945b531a22f346b9e24816b50d46d74244，导入 [M0-B-inference.md](../../M0-B-inference.md)。B 远端代码 de13e12201789a3ddc051cedbcd394a57cde11be 仍早于适配版，不能覆盖实测代码。
- 本地集成采用实际运行版本的 inference.py/smoke_inference.py；与原执行版本的加载和推理代码文本一致。C 的校验器接入不改变模型行为。

## 转换口径

B 原始 JSONL 每行是一组配置，batch=1 行含三个独立请求；C 的契约每行是一个实际批次。因此 9 组转换为 21 条批次记录，合计仍是原来的 24 条请求，不是新增实验或 21 次重复测量。

- batch=1 按请求拆分；batch=2 两个请求保留在一条记录内。
- token 汇总为批内各请求实际 token 数之和；逐请求原始输出、停止原因和诊断 elapsed_ms 保留。elapsed_ms 不作为 E00 数据。
- 每条派生记录保留原始 core_commit、source_line、源文件 SHA256、实际命令及原工作目录；派生 run_id 明确不代表新运行。
- 仅支持成功的这类冒烟记录，遇到失败/警告/不完整批次明确拒绝，不替失败记录补成功值。
- 原始 JSONL 不改写；输出拒绝覆盖。

## 实际执行

在两个仓库共同父目录执行：

```powershell
& '.\.venv-m0\Scripts\python.exe' -X utf8 MiniCPM/course/scripts/normalize_m0_evidence.py `
  --source minicpm-course-docs/logs/m0-ab-nine-configs/20261202/m0-b-smoke-2.jsonl `
  --out minicpm-course-docs/logs/m0-abc-contract/20261204/records.real.jsonl `
  --original-command '..\.venv-m0\Scripts\python.exe -X utf8 -u -m course.scripts.smoke_inference --precisions fp16,int8,nf4 --out logs/m0-b-smoke-2.jsonl' `
  --original-working-directory 'D:\Homework\COA project\MiniCPM'
& '.\.venv-m0\Scripts\python.exe' -X utf8 MiniCPM/course/scripts/validate_records.py `
  minicpm-course-docs/logs/m0-abc-contract/20261204/records.real.jsonl --verify-logs
```

复跑转换时换新输出位置，并同时调整校验输入位置。结果：21/21 条通过，退出码 0，见 [validation.log](validation.log)、[派生记录](records.real.jsonl)、[映射核验](verification.json)。额外检查仅针对新适配：九组/24 请求完整保留、token 求和、源哈希/commit、模型代码未改变。

该结果完成 A/B→C 字段接口的真实证据交接，不代替三人对选型的最终确认，也不证明 M1 测量入口已实现。C 校验器只接受 M0 与 32-token 配置，不能直接当作 M1 校验器。
