# 来源与许可登记

不将大型权重或未获再分发许可的资料复制到仓库。外部资源保留原许可；记录访问日期和不可变版本。

| source_id | 类型 | 名称/用途 | 原始 URL / 出处 | revision / 版本 | 许可/使用限制 | 访问日期 | SHA256（适用时） |
| --- | --- | --- | --- | --- | --- | --- | --- |
| course-spec | 课程要求 | 计组实验.pdf | 用户提供；第 3、8–10 页 | 提供版本，日期未知 | 未知，不再分发 | 2026-11-30 | 待填 |
| upstream-code | 上游代码 | MiniCPM | https://github.com/OpenBMB/MiniCPM （核心仓库 README 指向的上游） | 初始化检出 f4293a1a7bde05d1acce99488235792615fc241b | 以原仓库 LICENSE 及组件许可为准 | 2026-11-30 | 不适用 |
| model | 模型权重 | openbmb/MiniCPM5-1B（最终版，M0 候选） | https://huggingface.co/openbmb/MiniCPM5-1B | ac83f813ba7da263c51a9f3ec37c2072597e54af | Apache-2.0；官方模型卡明确覆盖模型权重；再分发时遵守原许可及通知要求 | 2026-12-01 | model-00000-of-00001.safetensors：7ab8fd86563125929be78aeec8cb3969c7ed2ead3be1ab9d3ec0a9fa69c8660d |
| tokenizer | 分词器及模板 | 同一模型仓库的 tokenizer 与 chat_template.jinja | https://huggingface.co/openbmb/MiniCPM5-1B/tree/ac83f813ba7da263c51a9f3ec37c2072597e54af | ac83f813ba7da263c51a9f3ec37c2072597e54af | 同模型仓库 Apache-2.0 声明 | 2026-12-01 | 配置及模板校验值见下文；tokenizer 已在后续 FP16 运行中下载并加载 |
| Salesforce/wikitext | performance | 96 条，WikiText-2 raw train 等距抽样 | https://huggingface.co/datasets/Salesforce/wikitext | b08601e04326c79dfdd32d625aee71d232d685c3 | 项目归档声明 CC-BY-SA-3.0 / GFDL | 随冻结配置留档 | 4ce912233481963dbef50b244fb9a57204a2b48625d412387e9ba1b12c923b1f |
| ceval/ceval-exam | quality | 52 科各 10 题，test 固定子集 | https://huggingface.co/datasets/ceval/ceval-exam | 85ae5586dbc20cac29d0bef4df66c6569b04c1a0 | 项目归档声明 CC-BY-NC-SA-4.0 | 随冻结配置留档 | 57376d74747c1ad6062228f060afc83e4bb7fea0b6238d3d5c0387d289881ba5 |

引用论文时另记作者、年份、标题、永久链接及采用的方法。自编输入注明作者与 Git commit。

## M0-A 模型核验（2026-12-01）

- [固定版本模型卡](https://huggingface.co/openbmb/MiniCPM5-1B/blob/ac83f813ba7da263c51a9f3ec37c2072597e54af/README.md) 的 frontmatter 与 License 章节声明 Apache-2.0，后者链接到上游代码仓库 LICENSE。模型仓库没有独立 LICENSE 文件（直接请求返回 404），不将其误写为已下载许可证文件。已读取核心仓库 Apache-2.0 许可正文。
- [模型配置](https://huggingface.co/openbmb/MiniCPM5-1B/blob/ac83f813ba7da263c51a9f3ec37c2072597e54af/config.json)：`LlamaForCausalLM`，原始声明 dtype 为 `bfloat16`，配置中的 Transformers 版本为 `5.6.2`；这些不是本机实际加载结果。M0 仍先验证 FP16 转换加载。
- model 与 tokenizer 均指定完整 revision，后续不依赖浮动 `main`。
- [提示模板](https://huggingface.co/openbmb/MiniCPM5-1B/blob/ac83f813ba7da263c51a9f3ec37c2072597e54af/chat_template.jinja)：使用 `apply_chat_template(..., add_generation_prompt=True, enable_thinking=False)`，模板会附加已闭合的空 think 段。项目确定性生成另设 `do_sample=False`、`max_new_tokens=32`，不能把官方采样示例参数混入。
- 官方模型卡建议 Transformers >=5.6。依赖选择及本机测试见 [A 环境](https://github.com/Nine-peng/minicpm-course-docs/blob/06044ebd5b65a8acd2c30d0d26d9c84e95139a74/docs/environment-A.md) 和 [M0-A 日志](https://github.com/Nine-peng/minicpm-course-docs/blob/06044ebd5b65a8acd2c30d0d26d9c84e95139a74/logs/M0-A-loader.md)。来源准备阶段只获取元数据、模型卡、配置及模板；后续 A 已下载权重并通过 FP16 三条生成，见 M0-A 日志。

下载文件的 SHA256（原始字节）：

| 文件 | SHA256 |
| --- | --- |
| README.md | 2676ec151c565465c7321d69455d67fffb7e8361012e783ab8f1cd1742d2c81f |
| config.json | 6a6509b646cb3169616c5ffc3196e7ccaf9d4d6bc17b266581d241a31c217714 |
| tokenizer_config.json | 094efb3cf1ff412284cc5945fc99dff58673a912760d04483a04aa1c716f66fd |
| chat_template.jinja | 7451a05cf1e28a79d97d7c0bc951028c0b1915119bf9046acd06a0e3d931f47c |
