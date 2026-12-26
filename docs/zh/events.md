# 灾害冲击

![两个独立示例。劳动力可用比例按设定路径恢复，重建品则要等到交付和安装完成后才恢复产能。](../figures/events-zh.svg)

时间从 0 期开始。将事件列表传给 `Simulation.run`，可以叠加不同日期、不同位置的冲击。请按实际影响渠道设定事件。道路受阻只需设置运输冲击，除非另有证据说明劳动能力也下降了。

## 暂时性冲击

| 构造函数 | 目标 | 强度 |
| --- | --- | --- |
| LaborShock(producer, reduction) | 单个主体编码 | 劳动力损失比例，范围为 [0, 1] |
| TransportShock(origin, destination, reduction, sector=None) | 有方向的地区对，可筛选供应部门 | 每笔订单受阻比例，范围为 [0, 1] |
| DemandShock(destination, change, sector=None, category=None) | 符合条件的最终销售 | 相对变化率，不低于 −1，正值表示增加 |

三个事件均可指定 `start=0, duration=1, recovery=0`。冲击以完整强度持续 duration 期，随后在 recovery 期内等幅衰减至零。若第 3 期损失 40%，持续 2 期、恢复 2 期，则第 2 至 6 期可用比例依次为 **1、0.6、0.6、0.8、1**。实测曲线可用一组单期事件输入。重叠冲击按剩余比例相乘，两次各减少 50% 会剩余 25%。模拟期外的冲击不生效。

```python
from disaster_footprint import DemandShock, LaborShock, TransportShock

events = [
    LaborShock("c02.n02", 0.4, start=3, duration=2, recovery=2),
    TransportShock("c02", "c03", 1.0, start=3, duration=4, sector="n02"),
    DemandShock("c01", -0.2, start=4, duration=5, category="final"),
]
```

## 损毁与重建

`Damage(target, amount, builders, start=0, rebuild_steps=1, lag=1, kind="productive")` 创建一个重建项目。生产性损毁使用主体编码，并在登记表中填入正的资本存量。居民损毁使用地区编码和 `kind="household"`。居民重建会带来订单，但不会恢复企业产能。损毁额与原表货币单位一致，比例损失需先乘以相应暴露资本。

builders 将供应商编码映射到正的支出份额，合计为 1。各供应商每期接单上限为初始损毁额乘其份额再除以 `rebuild_steps`，最后一笔不超过待交付余额。第 t 期交付的部分在第 t + lag 期期初可用，lag 至少为 1。假设各部分独立安装，每安装一个货币单位的重建品可恢复等值资本。未交付的部分仍留在项目中，供应链短缺会延迟恢复。

```text
初始损毁额 = 待交付余额 + 安装中金额 + 已安装金额
未恢复金额 = 待交付余额 + 安装中金额
```

多个事件叠加后，若未恢复的生产性损毁超过该主体的资本存量，模型会报错。若指定供应商长期停产，项目可能停滞，需核对期末余额。见 `examples/02_rebuild.py` 中的两类资产和道路中断示例。
