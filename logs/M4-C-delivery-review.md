# M4 C交付接收与文件可用性审阅

2026-12-14，A审阅。来源为C提供的`M4-0295d49.bundle`，原提交`0295d49352053f1e837ee1edefdd757aa2658860`，前置提交`06044ebd5b65a8acd2c30d0d26d9c84e95139a74`。

## 接收及发布

bundle verify通过；本地工作区干净，fast-forward接入，保留C原提交。普通推送成功，无强制覆盖：

```text
To https://github.com/Nine-peng/minicpm-course-docs.git
   06044eb..0295d49  HEAD -> docs/m4-tasks
```

[固定版本交付索引](https://github.com/Nine-peng/minicpm-course-docs/blob/0295d49352053f1e837ee1edefdd757aa2658860/docs/final-delivery.md)已可访问，索引内本地相对文件目标全部存在。直接从该提交的GitHub raw地址下载PDF及PPTX，SHA256与本地Git文件一致：

| 文件 | SHA256 |
| --- | --- |
| report/final-report.pdf | `1dd4f9ce074459b51963ece4bf89553db8133b7fd3e10c5c0b69672363b9e46d` |
| slides/final-presentation.pptx | `afed9c649fce5f1b16b8f17b019096706af47f6fa28bd6372b3f6b23c6529426` |

PDF共8页，Poppler成功读取并渲染全部页面；PPTX ZIP及XML完整，本机PowerPoint以只读无窗口方式成功打开，导出12页预览。逐页预览可读，主要数据图表与既有结论一致。本轮未修改C的PDF/PPT源件，未执行模型实验或重新统计。

## 最终成品前需要修订

1. **页数与页码。** PPT实际为11页主体加1页致谢，共12页；索引写11页，致谢页仍显示`01 / 11`。统一索引、文字稿和PPT页码（可写12页总数，也可明确致谢不计页并去掉该页错误页码），不要求删除既定内容。
2. **删除内部整合提示。** 报告仍含“供C整合”“供C直接整合到最终报告”“供C合并时统一”等面向组员的文字。保留必要作者/来源与结论，清理内部编辑提示，同步Markdown、HTML和重新导出的PDF。
3. **PDF末页链接。** 复现、来源、贡献、交付索引四个链接仍为`file:///C:/Users/29255/.../outputs/M4/...`，外部读者不能使用。将HTML/PDF这些目标改为本次实际可访问的GitHub固定提交链接；不要指向尚无相应文件的旧提交。已有M2/M3历史证据链接可以继续使用历史固定SHA。

文件可下载和打开已通过；最终成品验收暂待以上小修。修订后仅复核变化页、页码和链接，不重复全部审阅，更不重新跑实验。上游PR实际提交、两仓库最终main发布和课程渠道提交仍分别登记，不能由本次文件推送替代。
