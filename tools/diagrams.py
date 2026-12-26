"""Redraw the guide's figures from the bundled example in both languages."""

from html import escape
from pathlib import Path

from disaster_footprint import LaborShock, demo_economy, run_demo

FIGURES = Path(__file__).resolve().parents[1] / "docs" / "figures"
INK = "#25292e"
BLUE = "#244d76"
GRAY = "#58616a"
RULE = "#bec5cc"


class Figure:
    """Use a shared 780-unit text column so line weights match across figures."""

    def __init__(self, zh, height, title):
        self.zh = zh
        self.lines = [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 780 {height}" role="img">',
            f"<title>{escape(self.lang(title))}</title>",
            '<style>text{font-family:Arial,"PingFang SC","Microsoft YaHei",sans-serif}</style>',
            (
                '<defs><marker id="tip" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto">'
                '<path d="M0 0L7 3.5L0 7Z" fill="#424b53"/></marker></defs>'
            ),
            '<rect width="100%" height="100%" fill="white"/>',
        ]

    def lang(self, text):
        return text.split("|")[int(self.zh)] if "|" in text else text

    def text(self, x, y, label, size=15, *, anchor="middle", color=INK, bold=False):
        weight = 600 if bold else 400
        self.lines.append(
            f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
            f'text-anchor="{anchor}" fill="{color}">{escape(self.lang(label))}</text>'
        )

    def line(self, path, color=INK, width=1.2, *, arrow=False, dash=False):
        marker = ' marker-end="url(#tip)"' if arrow else ""
        pattern = ' stroke-dasharray="5 4"' if dash else ""
        self.lines.append(
            f'<path d="{path}" fill="none" stroke="{color}" stroke-width="{width}"{pattern}{marker}/>'
        )

    def dot(self, x, y, radius=4, color=BLUE, hollow=False):
        fill = "white" if hollow else color
        self.lines.append(
            f'<circle cx="{x}" cy="{y}" r="{radius}" fill="{fill}" stroke="{color}" stroke-width="1.4"/>'
        )

    def write(self, name):
        path = FIGURES / (name + ("-zh.svg" if self.zh else ".svg"))
        path.write_text("\n".join([*self.lines, "</svg>"]) + "\n", encoding="utf-8")


def overview(zh, result):
    f = Figure(zh, 215, "From economic shocks to regional output|从经济冲击到地区产出")
    f.text(8, 40, "Economy|经济系统", 19, anchor="start", bold=True)
    f.text(8, 66, "Producers and trade|生产主体与交易关系", anchor="start", color=GRAY)
    f.text(8, 146, "Events|灾害冲击", 19, anchor="start", bold=True)
    f.text(8, 172, "Timing and exposure|发生时间与受灾范围", anchor="start", color=GRAY)
    f.line("M168 49H190V155H168 M190 102H232", arrow=True)
    f.text(342, 23, "Simulation|动态模拟", 19, bold=True)
    for path in (
        "M269 75L332 98",
        "M270 140L332 107",
        "M353 98L415 71",
        "M353 108L415 140",
        "M426 131V80",
        "M259 128V83",
    ):
        f.line(path, arrow=True)
    for x, y in [(259, 71), (259, 140), (426, 66), (426, 144)]:
        f.dot(x, y, 9, INK, hollow=True)
    f.dot(342, 102, 10)
    f.text(342, 193, "Orders and deliveries|逐期下单与交付", color=GRAY)
    f.line("M451 102H573", arrow=True)
    f.text(510, 88, "Run records|各阶段记录", 14)
    f.text(682, 23, "Results|结果统计", 19, bold=True)
    f.line("M593 52V154H769")
    f.line("M594 62H769", RULE, dash=True)
    ratio = result.losses("step")
    points = [
        f"{594 + 4.4 * i:.1f},{62 + 470 * (1 - v):.1f}"
        for i, v in enumerate(ratio.output / ratio.baseline)
    ]
    f.line("M" + "L".join(points), BLUE, 2.4)
    f.text(682, 193, "Output over time|产出与恢复路径", color=GRAY)
    f.write("overview")


def economy(zh, economy):
    f = Figure(zh, 258, "Intermediate inputs and buyer groups|中间投入与采购分组")
    f.text(4, 20, "a    Intermediate sales|a    中间品销售矩阵", 17, anchor="start", bold=True)
    f.text(
        342,
        20,
        "b    The same input, two different buyers|b    同一产品，两种采购分组",
        17,
        anchor="start",
        bold=True,
    )
    ids = list(economy.producers.index)
    f.text(180, 46, "Buying region|购买地区", 14, color=GRAY)
    for n in range(5):
        f.line(f"M70 {77 + 42 * n}h220 M{70 + 55 * n} 77v168", RULE, 0.8)
        if n < 4:
            region = economy.producers.loc[ids[n * 3], "region"]
            f.text(97.5 + 55 * n, 69, region, 14)
            f.text(57, 103 + 42 * n, region, 14, anchor="end")
    # Circle area represents spending. Column groups preserve buyer-specific recipes.
    for row in economy.inputs.itertuples():
        x = 70 + (ids.index(row.buyer) + 0.5) * 55 / 3
        y = 77 + (ids.index(row.supplier) + 0.5) * 14
        radius = 6 * (row.amount / economy.inputs.amount.max()) ** 0.5
        color = BLUE if row.supplier == "c02.n02" else INK
        f.lines.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{radius:.2f}" fill="{color}"/>')
    f.line("M314 36V244", RULE, 0.8)
    f.text(346, 64, "Source|供应商", 14, anchor="start", color=GRAY)
    for j, buyer in enumerate(["c01.n02", "c03.n02"]):
        x = 544 + 151 * j
        f.text(x, 64, buyer, 16, bold=True)
        groups = economy.inputs.query("buyer == @buyer").set_index("supplier").group
        for i in range(4):
            source = f"c0{i + 1}.n02"
            y = 98 + 42 * i
            color = BLUE if i == 1 else INK
            if j == 0:
                f.text(346, y, source, 15, anchor="start", color=color, bold=i == 1)
            f.text(x, y, groups[source], 16, color=color, bold=i == 1)
    f.line("M342 75H774 M342 245H774", INK)
    f.line("M342 117H774 M342 159H774 M342 201H774", RULE, 0.75)
    f.write("economy")


def events(zh):
    f = Figure(zh, 241, "Shock and installation schedules|冲击与重建时序")
    f.text(8, 20, "a    Labor availability|a    劳动力可用比例", 17, anchor="start", bold=True)
    f.text(404, 20, "b    Installation lag|b    安装滞后", 17, anchor="start", bold=True)
    f.line("M381 35V228", RULE, 0.8)
    shock = LaborShock("A", 0.4, start=3, duration=2, recovery=2)
    for v in [100, 80, 60]:
        y = 55 + (100 - v) * 2.5
        f.line(f"M64 {y}H354", RULE, 0.8)
        f.text(53, y + 5, f"{v}%", 14, anchor="end")
    f.line("M64 44V185H354")
    points = []
    for t in range(8):
        x = 71 + 39 * t
        y = 55 + 100 * shock.intensity(t)
        points.append(f"{x},{y:.1f}")
        f.dot(x, y, 3.3)
        f.text(x, 204, str(t), 14)
    f.line("M" + "L".join(points), BLUE, 2)
    f.text(206, 231, "Step|期数", 14, color=GRAY)
    f.line("M420 124H764", arrow=True)
    for i, (name, time) in enumerate(
        [("Delivered|交付", "t"), ("Installing|安装中", "t + 1"), ("In use|投产", "t + 2")]
    ):
        x = 460 + 129 * i
        f.line(f"M{x} 90V148", RULE, 1)
        f.text(x, 77, name, 15, bold=True)
        f.dot(x, 124, 5, BLUE, hollow=i == 1)
        f.text(x, 165, time, 15)
    f.text(586, 213, "Example with lag = 2|示例中安装滞后为 2 期", 15, color=GRAY)
    f.write("events")


def simulation(zh):
    f = Figure(zh, 250, "The order and delivery cycle|订单和交付的时序")
    f.text(139, 21, "Opening of t|第 t 期期初", 16, bold=True)
    f.text(395, 21, "Production and allocation|生产与配给", 16, bold=True)
    f.text(663, 21, "Opening of t + 1|第 t + 1 期期初", 16, bold=True)
    for x in (139, 663):
        f.line(f"M{x} 34V216", RULE, 1, dash=True)
    for y, kind in [(80, "Supplier|供应商"), (188, "Buyer|买方")]:
        f.text(5, y + 5, kind, 16, bold=True, anchor="start")
        f.line(f"M91 {y}H767", arrow=True)
    f.line("M115 183L228 85", arrow=True)
    f.line("M342 86L462 182", BLUE, 1.8, arrow=True)
    f.line("M540 183L655 85", arrow=True)
    for x, y in [(115, 188), (232, 80), (342, 80), (466, 188), (540, 188), (660, 80)]:
        f.dot(x, y, 4.4, BLUE if x in (342, 466) else INK)
    f.text(186, 154, "Order|本期订单", 15)
    f.text(433, 119, "Delivery|交付", 15, color=BLUE)
    f.text(625, 162, "Next order|下期订单", 15)
    f.text(287, 63, "Feasible output|可实现的产出", 15, color=GRAY)
    f.text(238, 234, "Use opening stocks|消耗期初库存", 15, color=GRAY)
    f.text(503, 234, "Update stores|期末入库并补订", 15, color=GRAY)
    f.text(722, 63, "New capacity|更新产能", 15, color=GRAY)
    f.write("simulation")


def results(zh, result):
    f = Figure(zh, 309, "Value-added losses across regions|分地区增加值净缺口")
    f.text(4, 21, "Region|地区", 15, anchor="start", bold=True)
    f.text(
        97,
        21,
        "Cumulative gap in monetary units|累计缺口（货币单位）",
        16,
        anchor="start",
        bold=True,
    )
    f.text(769, 21, "% of baseline|占基准增加值比例", 15, anchor="end", bold=True)
    for i in range(4):
        x = 97 + 145 * i
        f.line(f"M{x} 36V199", RULE, 0.85)
        f.text(x, 222, f"{i * 10000:,}", 14, color=GRAY)
    for i, (region, row) in enumerate(result.losses().iterrows()):
        y = 58 + i * 40
        f.text(4, y + 5, region, 16, anchor="start")
        x = 97 + row.va_gap * 0.0145
        f.line(f"M97 {y}H{x:.1f}", BLUE, 2)
        f.dot(round(x, 1), y, 4)
        f.text(x + 12, y + 5, f"{row.va_gap:,.2f}", 15, anchor="start")
        f.text(769, y + 5, f"{row.va_gap_fraction:.2%}", 15, anchor="end")
    f.line("M4 241H770", RULE, 0.9)
    for y, left, middle, right in [
        (
            268,
            "Flow records|流量记录",
            "Baseline less actual|基准值减去实际值",
            "Sum over time|按期累计缺口",
        ),
        (
            298,
            "Asset records|资产记录",
            "Damage less installations|损毁额减去已安装额",
            "Balance at a date|取时点余额",
        ),
    ]:
        f.text(4, y, left, anchor="start", bold=True)
        f.line(f"M151 {y - 5}h83", arrow=True)
        f.text(375, y, middle)
        f.line(f"M511 {y - 5}h83", arrow=True)
        f.text(769, y, right, anchor="end")
    f.write("results")


def build():
    FIGURES.mkdir(exist_ok=True)
    economy_data = demo_economy()
    result = run_demo()
    for zh in (False, True):
        overview(zh, result)
        economy(zh, economy_data)
        events(zh)
        simulation(zh)
        results(zh, result)
    result.plot_recovery().figure.savefig(FIGURES / "recovery.png", dpi=160)


if __name__ == "__main__":
    build()
