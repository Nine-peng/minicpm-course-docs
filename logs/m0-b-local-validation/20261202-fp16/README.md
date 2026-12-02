# B 的 M0 借机执行结果（2026-12-02）

实现人：B 童晓涵；执行人：A 彭丽诚（Codex 协助）；适配：A（Codex 协助）。machine_id=local-laptop-01，phase=M0，purpose=smoke。

结论：原版不能直接运行，KeyError: device，原始导入 commit eb44089ad78ecd0d5a9e51ff87f4837fa2f5f6cd。适配后的 FP16 3/3 组通过，退出码 0。不能把结果记为 B 原版未经修改通过，也不是全部九组通过。

实际执行 commit：3360671c53e03c5ea2c0f30b9196f1a189b78d75，分支 test/m0-b-local-validation。提交发生在运行前；JSONL 记录运行开始时工作区干净。提交仅在 A 本地，尚未推送。原始附件无 Git commit，故导入提交用于追踪接收版本，不冒充 B 自己的仓库版本。

## 执行命令

工作目录 D:\Homework\COA project\MiniCPM；Python 为父目录 .venv-m0\Scripts\python.exe。

```powershell
$env:HF_HOME = "D:\Homework\COA project\.hf-cache"
$env:HF_HUB_OFFLINE = "1"
$env:TEMP = "D:\Homework\COA project\.m0-setup\tmp"
$env:TMP = $env:TEMP
..\.venv-m0\Scripts\python.exe -X utf8 -u -m course.scripts.smoke_inference --precisions fp16 --prompts course/benchmarks/prompts.smoke.jsonl --max-new-tokens 32 --out logs/m0-b-smoke.jsonl
```

只使用已缓存的固定模型版本，无额外下载。复跑须使用新的输出文件名，脚本拒绝追加到已有证据。

## 必要适配（详见 adaptation.patch）

1. 加载完整 m0-fp16.json，再覆盖 precision；未修改 A 的加载器。
2. 输入张量移到 GPU，使用非思考 chat template，避免再次添加特殊 token。
3. 同一精度复用模型；batch=1 跑全部三条，batch=2 使用前两条。
4. 按实际 EOS token 列表截取新生成 token，排除 batch 补齐，修正停止原因。
5. 记录 attention mask、padding、设备与传入的 use_cache；有后端 fallback warning 时不判通过。
6. 保存配置、归属、实际 commit、工作区状态；拒绝覆盖或混合旧结果。
7. 补充缺失 ID、混合生成上限及输出数量检查。仅共同的生成上限已实测。

## 结果

| cache | batch | 请求 | 新生成 token | 停止原因 |
| --- | --- | --- | --- | --- |
| on | 1 | 001 / 002 / 003 | 28 / 2 / 32 | eos / eos / max_new_tokens |
| off | 1 | 001 / 002 / 003 | 28 / 2 / 32 | eos / eos / max_new_tokens |
| on | 2 | 001 / 002 | 28 / 2 | eos / eos |

输入设备 cuda:0，模型浮点参数 FP16。batch=2 输入形状 [2,24]，第一条左 padding 1 token，第二条无 padding；ID 无缺失或错配。缓存开/关三条输出与 token 数、停止原因完全一致；单条/批量的共同两条也完全一致。cache=off/batch=2 按 M0 范围跳过。

缓存参数确实传入 generate，后端未产生 fallback warning，关闭路径成功；未进行性能或内部缓存分配测量。elapsed_ms 为原模块诊断计时，不是正式性能数据，不计算加速比。

输出局限保留：001 含“较 soon 访问”；003 达到 32-token 上限而截断。INT8/NF4 未实现，六个相关组合未测，整体 M0 未通过。

## 回传文件

terminal-output.log、m0-b-smoke.jsonl、commit.txt 是 B 请求的三项。另附 original-failure.log、原始与适配后源码、adaptation.patch、verification.json 和 SHA256 清单。B 应审阅并接纳适配，再在其分支补充实际版本和证据。未替用户发送消息给 B。
