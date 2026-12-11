# E01/E02 新GPU路径功能验证

2026-12-11，A执行，commit861b625f42270c82cd1b99696a46f5b81782750b。INT8/NF4各2条8-token短prompt与2条单token受限选项、FP16同一对象对2条prompt开/关cache，共12条推理，全部通过。两个cache对照文本/token数/停止原因一致。

记录明确formal_benchmark=false；本轮不是正式性能或520题质量。start.note写有“GPU background load present”，这是脚本准备时的说明；实际开跑前用户已回复空闲，连续三次GPU 0%、温度43/43/42°C。保留原日志不修改，以本补充更正现场状态。

随后用户已允许恢复正式实验，A启动独立正式批次；协议见核心course/m2-e01-e02-freeze.md。C建议的质量下降不超过2个百分点（至少123/520）已由A在正式数据生成前接受为项目筛选参考，非课程硬要求或显著性结论。

原始记录、console、退出码、摘要和SHA256均在本目录。没有重跑M0九组、M1性能或旧质量。
