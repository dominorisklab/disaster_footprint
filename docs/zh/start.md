# 快速入门

使用 Python 3.10 或更高版本安装。

```bash
pip install disaster_footprint
```

## 运行内置示例

安装包自带一张小型生产网络和三个情景。所有输入都是纯文本，安装完成后可离线运行。

```bash
dfm demo --plot
```

若系统找不到 `dfm`，可以改用 `python -m disaster_footprint.cli demo --plot`。

| 示例 | 命令 | 观察重点 |
| --- | --- | --- |
| 劳动力短缺 | `dfm demo --plot` | c02 的冲击如何影响其他地区 |
| 运输中断 | `dfm demo --case transport -o output/transport` | c02 到 c03 的路线中断后，哪些订单无法交付 |
| 灾后重建 | `dfm demo --case rebuild -o output/rebuild` | 比较重建订单、实际交付额和已恢复资本 |

运行默认情景后，打开 `output/recovery.png` 和 `output/regions.csv`。示例共 40 期。主体 `c02.n02` 从第 3 期起损失 60% 的劳动力，持续 15 期，再用 4 期恢复。第 3 期总产出从 40,000 降至 36,400，全期累计增加值净缺口为 **45,495.59** 个基准货币单位。

![各地区产出占灾前基准产出的比例。只有 c02 直接受到劳动力冲击。](../figures/recovery.png)

## 在 Python 中使用

```python
import disaster_footprint

run = disaster_footprint.run_demo()
print(run.losses("region").round(2))
print(run.recovery_step(threshold=0.99))
```

总产出从第 21 期起至模拟结束一直保持在基准值的 99% 以上。将 `"transport"` 或 `"rebuild"` 传入 `run_demo()` 可切换情景。这个函数直接返回结果对象。

## 修改输入文件

```bash
dfm init case1
```

这条命令把劳动力短缺示例复制到一个新目录。要修改其他示例，可以运行 `dfm init case2 --case rebuild` 或 `dfm init case3 --case transport`。

| 文件 | 内容 |
| --- | --- |
| producers.csv | 主体编码、地区、部门、增加值和已知资本存量 |
| inputs.csv | 中间投入采购额、投入品组和必需标记 |
| final.csv | 各供应商按目的地和消费类别列出的最终销售额 |
| scenario.json | 模拟期数、模型参数和冲击事件 |

`events` 使用 JSON 数组。写成空数组 `[]` 可运行无冲击基准情景。同一个对象内的字段名不能重复。在 `config` 中设置 `"trace": true` 可记录逐笔交易和库存。若输出目录已有恢复曲线，命令行会提示加上 `--plot` 更新图片或更换输出目录，以免旧图和新表混用。

用文本编辑器打开 `case1/scenario.json`，将 `reduction` 从 0.6 改为 0.3。保持文件名不变，运行下面的命令。

```bash
dfm run case1 --plot -o output/case1
```

比较两次运行的地区结果表。每次实验使用新的输出目录即可保留原有结果。修改复制出来的文件不会影响包内示例。在 Python 中也可以用 `disaster_footprint.copy_demo("case1")` 和 `disaster_footprint.run_case("case1")` 完成同样的输入操作。

## 自己设定冲击

```python
from disaster_footprint import LaborShock, Simulation, demo_economy

model = Simulation(demo_economy(), steps=40)
baseline = model.run()
shock = LaborShock("c02.n02", reduction=0.60, start=3, duration=15, recovery=4)
run = model.run([shock])
print(baseline.summary())
print(run.summary())
```

每次运行都从相同的初始状态出发。无冲击情景的各项损失均为零。替换为自己的经济数据时，请参阅[经济系统](economy.md)。
