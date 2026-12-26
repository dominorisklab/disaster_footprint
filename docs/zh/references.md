# 研究来源与致谢

模型延续了原项目关于山火和供应链的研究，也吸收了灾害经济建模领域的多项成果。感谢公开研究方法和代码的同行。以下记录具体的思想来源与模型选择，本项目独立编写了相应规则。

## 基础研究与前期应用

- [Hallegatte 的 ARIO 模型](https://doi.org/10.1111/j.1539-6924.2008.01046.x)和[库存扩展](https://doi.org/10.1111/risa.12090)启发了扩产、短缺和重建机制。本版按单期实际可用库存确定生产上限。
- [Mendoza-Tinoco 等的洪水足迹研究](https://www.sciencedirect.com/science/article/pii/S0959652617320048)启发了资产损毁和连锁经济影响的并行核算。
- [Wang 等的加州山火研究](https://www.nature.com/articles/s41893-020-00646-7)和[Guan 等的疫情管控研究](https://www.nature.com/articles/s41562-020-0896-8)是两个 R 项目的研究背景。本版保留分开核算居民和生产性重建、按买方界定替代关系以及跨区供应中断的思路。示例账户来自后者的测试表，尚未复现两篇论文的实证结果。

## 参考代码对照

| 项目与查阅版本 | 重点查阅 | 本版选择 |
| --- | --- | --- |
| [BoARIO](https://github.com/spjuhel/BoARIO/blob/da0254a6806fb4b2c500898478927e0d6c05bca6/boario/model_base.py) · [Juhel](https://doi.org/10.21105/joss.06547) | 库存约束、订单、扩产与[重建事件](https://github.com/spjuhel/BoARIO/blob/da0254a6806fb4b2c500898478927e0d6c05bca6/boario/simulation.py) | 固定库存目标、双向调整库存缺口，按损毁项目跟踪安装进度 |
| [ProductionNetworkSimulator](https://github.com/HiroyasuInoue/ProductionNetworkSimulator/blob/c4dd74da7785b684bd75178ce111747a6e996067/proNet.cpp) · [Inoue 与 Todo](https://doi.org/10.1371/journal.pone.0213648) | 企业订单、按部门汇总库存和不同配给方法 | 买方可以自行定义替代组，包括按供应商独立库存 |
| [Acclimate](https://github.com/acclimate/acclimate/blob/4030dc414117a97b3a3828fd00edb707af8c7c23/src/model/Firm.cpp) · [Otto 等](https://doi.org/10.1016/j.jedc.2017.08.001) | 主体决策阶段和[交易关系](https://github.com/acclimate/acclimate/blob/4030dc414117a97b3a3828fd00edb707af8c7c23/src/model/BusinessConnection.cpp) | 同步决策和路线通行比例，保留固定价格，不进行运输路径优化 |

## 其他参考与研究边界

[Henriet 等](https://doi.org/10.1016/j.jedc.2011.10.001)和[Inoue 与 Todo](https://doi.org/10.1038/s41893-019-0351-x)启发了网络暴露实验。[Colon 等](https://doi.org/10.1038/s41893-020-00649-4)的研究启发了区分运输中断与工厂损毁的设计。配给规则的敏感性比较可参考[Pichler 与 Farmer](https://arxiv.org/abs/2101.07818)。主体、时序和观测方式的描述参考了 [ODD 协议](https://pubs.usgs.gov/publication/70209554)。

冲击相乘、履约率权重、等值资本恢复和示例时间常数是本版明确选取的假设，都需要结合实证检验。发表研究时请记录确切规则、软件版本，并引用实际采用的方法和数据来源。
