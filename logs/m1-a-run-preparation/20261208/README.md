# M1 A 正式运行前的配置与版本准备

2026-12-08（Asia/Shanghai），A 彭丽诚，Codex 协助。**本记录只做配置准备，不加载模型、不执行GPU推理，不是新增validation或正式E00结果。**

## 完成内容

- 新增核心 `course/scripts/prepare_m1_run.py`，复用C的read_config契约。自动绑定实际代码HEAD，复制输入原始字节和模板，保存机器条件、环境元数据、输入/配置哈希；已有目录不覆盖，未提交的运行代码/依赖清单不允许冒充已提交版本。
- 未冻结草案、输入哈希不匹配均拒绝。此工具不审批配置，不下载数据，不选质量集，不实施B/C尚未确定的计时口径。
- 新增 `m1-e00.performance.draft.json` 与 `m1-e00.quality.draft.json`，对齐现有C字段；保持draft_not_runnable与明确待定项。性能候选2/5轮；质量候选0/1轮，strip_exact_match只是当前实现支持的候选，不代表团队已经批准。
- 操作步骤在核心 `course/m1-run-guide.md`。不修改docs/m1-tasks.md。

## 验证证据

代码提交：`dbfbfd201758a4f749891b80f1166000bae9f177`。

- [tests.log](tests.log)：4项针对性测试通过；覆盖输入/配置快照可迁移、拒绝覆盖、拒绝草案/输入变动、拒绝未提交运行代码。
- [prepare.log](prepare.log)、[bundle/preparation.json](bundle/preparation.json)：用现有validation模板做一次无模型准备演练，明确model_executed=false。
- [config-check.log](config-check.log)：C现有入口的--check-config能读取所生成配置及3条输入；没有进入模型运行路径。
- [draft-rejection.log](draft-rejection.log)：两份新正式草案均被拒绝，未产生运行目录。
- [bundle/config.json](bundle/config.json)、[bundle/inputs.jsonl](bundle/inputs.jsonl)、[bundle/template.source.json](bundle/template.source.json)：独立输入/配置包；[hashes.json](hashes.json)保留归档字节校验。

已执行命令，工作目录为核心仓库根目录：

```powershell
$evidence = "..\minicpm-course-docs\logs\m1-a-run-preparation\20261208"
..\.venv-m0\Scripts\python.exe -X utf8 -m course.scripts.prepare_m1_run course/configs/m1-e00.validation.json --output-dir "$evidence/bundle" --machine-id local-laptop-01 --environment-notes "Preparation rehearsal only; no model run; power/background load not controlled."
..\.venv-m0\Scripts\python.exe -X utf8 -m course.scripts.run_experiment "$evidence/bundle/config.json" --check-config
```

这份包供准备演练追溯，不为补结果而运行它。下一次真正执行时用新目录，填写实际接电/电源/后台负载等条件；若准备后切换代码或环境，重新准备。工具记录准备时HEAD，不保证此后代码不会变化。安装元数据快照不等于独立安装复现。

## 仍需的交接

B/C本次尚无新代码：B仍3ed7508，C仍9b71a91/PR #3。A继续可执行的准备工作已完成；下一步仍是B/C可靠事件口径、C正式性能输入与独立质量集/评分、团队冻结配置，再由A执行正式E00。已有两次不同实现的真实validation证据复用，不重复M0九组或旧联调。
