# 研究实验

## 复算一个规则对照实验

运行 `python examples/03_experiment.py`。从第 2 期起，c02 向 c03 运输 n02 产品的路线中断 8 期。保持其他条件相同，比较 30 期累计增加值净缺口。

| 设定 | 增加值净缺口 |
| --- | ---: |
| 按供应商独立库存 | 79,686.13 |
| 组内共用库存，固定采购份额 | 34,920.62 |
| 组内共用库存，动态采购份额 | 26,406.95 |
| 固定份额，减慢补库 | 42,470.95 |

前两行比较投入品能否相互替代，第二、三行比较买方调整采购份额的效果。最后一行相对第二行只改变弥补库存缺口的速度。此排序仅适用于这张网络和这个情景。

## 替换一条规则

```python
from disaster_footprint import Config, Rules, Simulation, demo_economy

def slower(planned_use, stock, target, config):
    gap = target - stock
    return max(0, planned_use + gap / (2 * config.restock_steps))

model = Simulation(demo_economy(), 30, Config(trace=True), rules=Rules(order=slower))
assert model.run().summary().abs().max() < 1e-8
```

| Rules 接口 | 按顺序传入的参数 | 返回要求 |
| --- | --- | --- |
| order | planned_use, stock, target, config | 非负组内订单额 |
| source | group, fill, config | 与 group.suppliers 对齐的非负份额，合计 1 |
| produce | capacity, stock_limit, demand | 非负产出，不超过最小上限 |
| allocate | orders, output, kinds, config | 交付向量，合计等于产出，每项不超过可交付订单 |
| adjust | factor, demand, output, config | 下期系数，介于 1 和 max_overproduction 之间 |

请将传入参数视为只读。模型会检查数值边界。若要修改主体状态或决策时序，查看 `agents.py`、`rebuilding.py` 和 `simulation.py`。通过 `economy.network()` 获得 NetworkX 有向图，边权为基准销售额。

## 在分享研究之前

在项目目录运行 `python -m unittest discover -s tests -v`。检查无冲击基准、时序、库存守恒、重建余额与行为规则敏感性。报告步长、数据年份、计价基期、暴露资产和参数依据。先从小表试算。每期默认记录各主体和最终销售明细。开启 trace 后还会记录每笔订单和每个投入品组，全球规模的原 R 案例尚未进行性能测试。

仅文档维护者需要构建工具。在源码目录运行 `python -m pip install -r tools/docs-requirements.txt` 和 `python tools/build_docs.py`。Read the Docs 使用同一套 Markdown 自动构建。离线阅读时请把 `site/index.html` 和 `site/zh.html` 放在同一个目录。
