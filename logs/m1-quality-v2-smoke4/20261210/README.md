# C-Eval v2 四题试跑：未通过格式验收

2026-12-10，C实现协议，A在local-laptop-01借机执行，Codex协助。仅运行这4题一次；没有运行新版520题、性能E00或M0。

实际执行SHA：`494e0ea5b7aa7b09ff0e73ddd6f4a366f8507d59`；run_id：`62232454c6c74ec79f55d4cdefe458fc`。模型与既有FP16环境/缓存相同，batch=1、非思考、确定性生成，上限256tokens、capture_events=false。本轮只验证质量协议，不作为性能测量；未额外核实接电状态，环境快照包含电源方案及GPU。

## 结果

| 请求 | tokens | 停止原因 | 解析答案 / 参考答案 | 格式 |
| --- | ---: | --- | --- | --- |
| ceval-accountant-22 | 256 | max_new_tokens | 无 / B | 无效，解释中截断 |
| ceval-computer_network-8 | 110 | eos | B / A | 有效、答错 |
| ceval-high_school_politics-8 | 240 | eos | C / B | 有效、答错 |
| ceval-middle_school_physics-8 | 256 | max_new_tokens | 无 / D | 无效，末行只到“最终答案” |

程序退出0，4/4推理成功；C的review脚本退出1、smoke_passed=false。有效率2/4、截断2/4、正确0/4。**格式验收未通过的原因是两题截断/无效，不是要求4题必须答对。** 小样本成绩不代表完整C-Eval质量；不能手动给末行补字母或从解释中猜答案。

## 交付文件

- [records.jsonl](records.jsonl)：逐题完整输出、分数、加载元信息及实际配置。
- [console.log](console.log)、[review.jsonl](review.jsonl)、[result-summary.json](result-summary.json)：终端、C验收结果与逐题摘要。
- [config.json](config.json)、[inputs.jsonl](inputs.jsonl)、[preparation.json](preparation.json)：实际运行快照。quality_smoke=true表明四题试跑，虽purpose=quality也不可并入520题正式汇总。
- [source.patch](source.patch)、[SHA256.json](SHA256.json)：收到的原补丁及原始运行文件/补丁/摘要哈希。JSONL SHA256：`77577cb4fb1f731ffd78692c86363e73be0f2c920e26ed15ee3a65d0826e38a5`。

## 版本与接入说明

C消息称提交215fb80，但实际补丁头为767447ca06fa978fa25d149b2f673a789ae94fc9，均原样登记，不推断两者相同。在已接入ac80548内容及最新B代码的run/m1-e00基础上创建test/m1-quality-v2，用git am -3应用；解决.gitattributes和runner计时文字两处冲突，保留既有数据哈希保护、新版B事件序列化及NFKC旧评分逻辑。随后快进回run/m1-e00，未合并main。

A仅校正配置中的B来源为1a9fd3e、用prepare_m1_run绑定实际HEAD，将full配置锁为draft_not_runnable等待C确认，并纠正review脚本沿用的旧CPU回调说明；没有修改C的v2提示词、256上限或末行解析规则。新增解析有效/无效案例、旧协议隔离和4题属于原520集的静态检查通过，未重复旧测试。

## 实际运行命令

核心仓库根目录、现有.venv-m0，HF_HOME指向已有缓存，HF_HUB_OFFLINE=1，TEMP/TMP使用.m0-setup/tmp。准备目录后执行：

```powershell
..\.venv-m0\Scripts\python.exe -X utf8 -m course.scripts.run_experiment course/results/m1-quality-v2-smoke4-20261210/config.json --output course/results/m1-quality-v2-smoke4-20261210/records.jsonl
..\.venv-m0\Scripts\python.exe -X utf8 -m course.scripts.review_m1_records course/results/m1-quality-v2-smoke4-20261210/records.jsonl --require-quality-smoke
```

实际stdout/stderr已分别重定向到console.log与review.jsonl。preparation.json内model_executed=false只指准备阶段，不是模型运行结论。

下一步：将本记录交C确认并修订协议；不自行提高预算重试，也不执行520题。C应先解决截断/无法提交完整最终答案的问题，再按修订配置做必要的小样本确认。旧性能与旧质量记录全部保留。
