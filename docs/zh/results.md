# 结果统计

![40 期的增加值净缺口。右列的分母是各地区同期基准增加值的累计额。](../figures/results-zh.svg)

## 如何查账

每次运行返回一个 `Results` 对象。用 `export(directory)` 导出下列 pandas 表格，以及 `summary.csv`、`regions.csv` 和 `settings.json`。设置文件记录已安装的包版本、模拟期数、参数、事件和规则名称。请另存三张原始输入表、情景文件和自定义规则的源码。引用软件时请注明 Daoping Wang、*Disaster Footprint Model* 和所用版本。可以用 `dfm --version` 或 `disaster_footprint.__version__` 核对版本。

| 数据表 | 每行代表 | 主要字段 |
| --- | --- | --- |
| production | 各期每个生产主体 | output、value_added、capacity、stock_limit、requested、feasible、blocked、binding |
| consumption | 各期每条最终销售关系 | destination、category、requested、delivered、unmet |
| reconstruction | 各期已开始的项目，包含完工项目 | new_damage、outstanding、installing、installed、unrepaired |
| inventory | 开启 trace 后各期买方的各投入品组 | opening、required、used、omitted、receipts、closing、next_order |
| trade | 开启 trace 后各期每笔订单 | supplier、buyer、kind、label、amount、feasible、delivered |

多个约束并列时，binding 用竖线分隔。transport 表示运输降低了可交付需求，并且该需求上限被触及。约束标签提供诊断线索，单凭它无法确定某种冲击贡献了多少损失。

## 损失口径

`summary()` 在损毁发生时分别记录生产性资产损失和居民资产损失，每次损毁只记一次。已安装、待交付、未恢复金额是时点存量，应取某期数值，不能跨期累加。

增加值按当期产出乘以基准增加值率估算。缺口等于基准值减实际值。按主体与时间逐项取正缺口求和得到增加值总损失，负缺口的绝对值求和得到增加值总增益，两者之差为增加值净缺口。产出缺口、增加值缺口和资产损失不能相加为总损失。最终订单未满足量使用需求变化后的实际请求量减去交付量。

```python
print(run.losses("sector"))
print(run.losses(["step", "region"]).head())
print(run.production.query("output_gap > 0").binding.value_counts())
print(run.consumption.groupby("destination").unmet.sum())
```

`recovery_step(0.99, region=None)` 按合计总产出计算。全期未跌破阈值时返回 0，期末仍低于阈值时返回 None，否则返回最后一次跌破阈值之后的第一期。建议延长模拟期检查恢复是否持久。地区合计产出恢复时，个别主体仍可能受限。

## 设计对照实验

研究空间溢出时，应按情景识别直接暴露的生产主体，分别报告暴露范围内外的缺口。若要分析一个渠道的边际影响，可以只移除该渠道，保持经济系统、决策规则和模拟期数相同。两次运行的差额取决于其他冲击的存在。仅依据地理位置不能识别直接与间接损失。
