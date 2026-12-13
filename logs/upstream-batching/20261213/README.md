# 上游批量推理小节：审阅与一次本机功能验证

2026-12-13。原片段由B提供，A修订范围和说明、执行一次实际batch=2生成并完成离线核对。**文档候选接受，可用于准备上游PR；尚未实际上游提交，未执行仓库CI。** 不属于M0–M3性能/质量实验，没有重跑历史基准。

## 交付与范围

- [B原片段](B-section.original.md)：保留附件原始字节。
- [最终小节](section.md)：限定MiniCPM5-1B非思考模式、两个不等长短输入、64新token上限；左padding、attention_mask、特殊token不重复、统一补齐宽度切片及原顺序映射。
- [上游补丁](upstream-batching.patch)：仅向`docs/deployment/transformers.md`的CPU-only inference之后、Generation defaults之前增加一节；不改现有内容，不改README，不含course依赖或课程证据。
- [PR标题/正文草稿](PR-description.md)：含真实验证范围及限制；是发布准备材料，不是PR已提交的凭据。

上游基准提交`8f2016e2220fd2c97ac4063d7cf5579dedd69034`，来源为[固定版部署文档](https://github.com/OpenBMB/MiniCPM/blob/8f2016e2220fd2c97ac4063d7cf5579dedd69034/docs/deployment/transformers.md)，快照见[transformers.base.md](transformers.base.md)。生成补丁时检查移除新增节后原文逐字一致，并在临时原文目录通过`git apply --check`。本次读取上游main仍为该SHA；查看的开放PR列表未见同名批量示例，但不声称完整排除所有重叠改动，实际发布前再核对当时状态。

A修正了B原片段中的两处解释：左padding让最后输入位置为有效prompt token，而非“右padding改变生成位置”的笼统表述；权重共享，总峰值显存不能简单说成随batch线性增长。同时删除2B可直接替换提示，采用1B非思考模式和短输出。保留上游原有安装/其他模式内容。

## 实际执行与结果

使用本机已有Python3.12.10、torch2.10.0+cu128、transformers5.24.1、accelerate1.16.0，RTX5060 Laptop、CUDA12.8；没有安装或升级。该环境不是上游安装段建议的两个版本组合，验证结论只覆盖列出的实际环境。模型浮点参数实际为BF16、全部位于cuda:0，seed42，非性能基准。

为离线复用已有权重，仅将片段的`model_path`配置值替换为本地快照目录，revision为`ac83f813ba7da263c51a9f3ec37c2072597e54af`；模型生成逻辑未改。原片段与实际执行代码分别记录SHA256，不能声称验证了在线下载或当前Hub main。

| 请求 | 输入token数 | 解码输出 |
| --- | ---: | --- |
| q1 | 21 | 42 |
| q2 | 26 | 计算机缓存通过存储频繁访问的数据和指令，减少CPU等待数据的时间。 |

补齐宽度26，q1左侧填充5个位置、q2无填充；批生成张量新增宽度16，不将16写作每条请求实际生成数。两条输出非空，输入前缀保留、映射顺序正确；直接模板token序列与先渲染后编码序列一致。实际只完成一次`generate`调用，没有第二轮模型生成。

## 原始退出码与检查修正

1. 首次使用Hub ID且离线运行，在tokenizer加载阶段因缓存无main引用失败，尚未生成；[首次记录](attempt1/validation.json)、[控制台](attempt1/console.log)和原验证脚本保留，退出1。
2. 改用本地快照后实际两条生成成功。原验证脚本错误地把`apply_chat_template(tokenize=True)`返回的BatchEncoding与list比较，导致只有`template_tokens_not_duplicated`标false；其他八项通过，进程仍退出1。见[实际运行记录](validation-local-snapshot.json)、[控制台](console-local-snapshot.log)、[退出码](exit-code-local-snapshot.txt)、[当时验证脚本](verify_snippet.executed.py)。这些原件没有改写为成功。
3. [离线复核脚本](review_tokenizer.py)只加载tokenizer，分别取默认返回的input_ids和显式`return_dict=False`列表，核对两条token及长度完全一致；[复核结果](validation-review.json)为passed=true，[复核退出码](tokenizer-review.exit-code.txt)为0，无加载模型、无新增生成调用。维护版[验证脚本](verify_snippet.py)已修正，但没有因此重跑模型。

最终接受的是“原始生成与其他检查 + 离线token序列复核”的联合证据，不掩盖原验证进程退出1，不宣称整段曾退出0。功能结果不能推广为吞吐改善、质量评分或所有设备/后端兼容。文件哈希见[SHA256.json](SHA256.json)，不上传权重。
