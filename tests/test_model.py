"""Analytical checks on a short chain and regression checks on the 12-agent demo."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

from disaster_footprint import (
    Config,
    Damage,
    DemandShock,
    Economy,
    LaborShock,
    Rules,
    Simulation,
    TransportShock,
    __version__,
    copy_demo,
    demo_economy,
    run_case,
    run_demo,
)


def chain(essential=1):
    # A has no intermediate inputs. B needs 0.5 units of A per unit of output.
    register = pd.DataFrame(
        [["A", "Up", "grain", 10, 100], ["B", "Down", "food", 10, 200]],
        columns=["id", "region", "sector", "value_added", "capital"],
    )
    inputs = pd.DataFrame(
        [["A", "B", 10, essential]], columns=["supplier", "buyer", "amount", "essential"]
    )
    final = pd.DataFrame([["B", "Down", 20]], columns=["supplier", "destination", "amount"])
    return Economy(register, inputs, final)


class Accounts(unittest.TestCase):
    def test_benchmark(self):
        e = demo_economy()
        self.assertEqual(e.output.sum(), 40000)
        self.assertEqual(e.producers.value_added.sum(), 20000)
        self.assertEqual(len(list(e.groups())), 38)
        for mode in ("none", "fixed", "adaptive"):
            s = Simulation(e, 40, Config(trace=True, substitution=mode))
            r = s.run()
            np.testing.assert_allclose(r.production.output_gap, 0, atol=1e-8)
            np.testing.assert_allclose(r.inventory.closing, r.inventory.opening)
            np.testing.assert_allclose(r.summary(), 0, atol=1e-8)

    def test_mrio_labels_and_rates(self):
        p = chain().producers.reset_index()
        z = pd.DataFrame([[10, 0], [0, 0]], index=["A", "B"], columns=["B", "A"])
        y = pd.DataFrame(
            [[20], [0]], index=["B", "A"], columns=pd.MultiIndex.from_tuples([("Down", "food")])
        )
        e = Economy.from_mrio(p, z, y, periods_per_year=10)
        self.assertEqual(e.output.to_dict(), {"A": 1, "B": 2})
        self.assertEqual(e.producers.capital["B"], 200)
        self.assertEqual(e.final.category.iloc[0], "food")
        self.assertEqual(e.network()["A"]["B"]["weight"], 1)

    def test_input_checks(self):
        e = chain()
        p = e.producers.reset_index()
        with self.assertRaisesRegex(ValueError, "Unbalanced"):
            Economy(p, e.inputs, e.final.assign(amount=21))
        with self.assertRaisesRegex(ValueError, "non-negative"):
            Economy(p, e.inputs.assign(amount=-1), e.final)
        with self.assertRaisesRegex(ValueError, "Unknown producer"):
            Economy(p, e.inputs.assign(buyer="C"), e.final)
        with self.assertRaises(ValueError):
            Config(restock_steps=0)
        with self.assertRaises(ValueError):
            Simulation(e, 2).run([LaborShock("A", -0.2)])
        with self.assertRaises(ValueError):
            Simulation(e, 2).run([DemandShock("Down", -1, category="missing")])

    def test_currency_units_do_not_hide_invalid_accounts_or_damage(self):
        e = chain()
        p = e.producers.reset_index()
        unit = 1e-13
        p[["value_added", "capital"]] = p[["value_added", "capital"]] * unit
        inputs = e.inputs.assign(amount=10 * unit)
        with self.assertRaisesRegex(ValueError, "Unbalanced"):
            Economy(p, inputs, e.final.assign(amount=21 * unit))
        scaled = Economy(p, inputs, e.final.assign(amount=20 * unit))
        with self.assertRaisesRegex(ValueError, "exceeds"):
            Simulation(scaled, 1).run([Damage("B", 201 * unit, {"A": 1})])
        events = [TransportShock("Up", "Down", 0.5, duration=3)]
        normal = Simulation(e, 10).run(events)
        small = Simulation(scaled, 10).run(events)
        np.testing.assert_allclose(small.production.output / unit, normal.production.output)
        self.assertEqual(small.production.binding.tolist(), normal.production.binding.tolist())


class TextCases(unittest.TestCase):
    def test_cli_does_not_mix_a_previous_plot_with_new_data(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            (path / "recovery.png").write_bytes(b"existing plot")
            command = [sys.executable, "-m", "disaster_footprint.cli", "demo", "-o", tmp]
            result = subprocess.run(command, capture_output=True, text=True, check=False)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("--plot", result.stderr)
            self.assertFalse((path / "summary.csv").exists())
            self.assertEqual((path / "recovery.png").read_bytes(), b"existing plot")

    def test_copy_reproduces_each_demo(self):
        expected = {"labor": 45495.59, "transport": 34920.62, "rebuild": 10087.35}
        for name, gap in expected.items():
            with self.subTest(case=name), tempfile.TemporaryDirectory() as tmp:
                path = Path(tmp) / name
                copy_demo(path, name)
                self.assertEqual(
                    {p.name for p in path.iterdir()},
                    {"producers.csv", "inputs.csv", "final.csv", "scenario.json"},
                )
                original = run_demo(name)
                result = run_case(path)
                self.assertAlmostEqual(result.summary().net_va_gap, gap, places=2)
                pd.testing.assert_frame_equal(result.production, original.production)
                pd.testing.assert_frame_equal(result.reconstruction, original.reconstruction)

    def test_edit_preserves_bundled_inputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "case1"
            copy_demo(path)
            config = path / "scenario.json"
            settings = json.loads(config.read_text(encoding="utf-8"))
            settings["events"][0]["reduction"] = 0
            config.write_text(json.dumps(settings), encoding="utf-8")
            with self.assertRaises(FileExistsError):
                copy_demo(path)
            self.assertEqual(run_case(path).summary().net_va_gap, 0)
            self.assertGreater(run_demo().summary().net_va_gap, 0)

    def test_unknown_case(self):
        with self.assertRaisesRegex(ValueError, "Choose one"):
            run_demo("missing")

    def test_reject_ambiguous_json(self):
        invalid = [
            ('"steps":3,"steps":4', "Duplicate field"),
            ('"steps":2,"events":{}', "array"),
            ('"steps":2,"events":[null]', "events"),
            ('"steps":2,"config":{"trace":"false"}', "trace"),
            ('"steps":2,"config":{"inventory_by_group":[]}', "inventory_by_group"),
            ('"steps":2,"config":{"inventory_steps":true}', "Stock cover"),
            ('"steps":2,"config":{"inventory_steps":NaN}', "valid JSON number"),
            (
                (
                    '"steps":2,"events":[{"type":"Damage","target":"c02.n02","amount":4,'
                    '"builders":[]}]'
                ),
                "builders",
            ),
            (
                '"steps":2,"events":[{"type":"LaborShock","producer":"c02.n02","reduction":true}]',
                "reduction",
            ),
            (
                (
                    '"steps":2,"events":[{"type":"LaborShock","producer":"c02.n02",'
                    '"reduction":0.7,"reduction":0}]'
                ),
                "Duplicate field",
            ),
        ]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "case"
            copy_demo(path)
            for fields, error in invalid:
                with self.subTest(fields=fields), self.assertRaisesRegex(ValueError, error):
                    (path / "scenario.json").write_text("{" + fields + "}", encoding="utf-8")
                    run_case(path)

    def test_csv_rejects_duplicate_headers_and_shifted_rows(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "case"
            copy_demo(path)
            for table in (
                "supplier,buyer,amount,amount\na,b,3,4\n",
                "supplier,buyer,amount\na,b,3,4\n",
            ):
                (path / "inputs.csv").write_text(table, encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "inputs.csv"):
                    run_case(path)


class Dynamics(unittest.TestCase):
    def test_earliest_propagation(self):
        model = Simulation(chain(), 4, Config(inventory_steps=1, trace=True))
        r = model.run([LaborShock("A", 1, duration=2)])
        b = r.production.query("producer == 'B'")
        self.assertEqual(b.output.tolist()[:3], [20, 0, 0])
        self.assertIn("stock/grain", b.binding.iloc[1])
        self.assertEqual(r.inventory.opening.tolist()[1:3], [0, 0])
        self.assertEqual(model.run().summary().sum(), 0)

    def test_nonessential_input_account(self):
        r = Simulation(chain(0), 2, Config(inventory_steps=1)).run([LaborShock("A", 1)])
        self.assertEqual(r.production.omitted_input.sum(), 10)
        self.assertEqual(r.production.query("producer == 'B'").output.sum(), 40)

    def test_route_only_once(self):
        r = Simulation(chain(), 1, Config(trace=True)).run([TransportShock("Up", "Down", 0.4)])
        self.assertEqual(r.trade.query("supplier == 'A'").delivered.item(), 6)
        self.assertEqual(r.production.query("producer == 'A'").capacity.item(), 10)

    def test_multiplication_and_linear_recovery(self):
        r = Simulation(chain(), 3).run([LaborShock("A", 0.5, recovery=2), LaborShock("A", 0.5)])
        self.assertEqual(r.production.query("producer == 'A'").labor.tolist(), [0.25, 0.75, 1.0])

    def test_demand_and_recovery(self):
        model = Simulation(chain(), 4)
        r = model.run([DemandShock("Down", -1, start=1)])
        self.assertEqual(r.consumption.requested.tolist(), [20, 0, 20, 20])
        self.assertEqual(r.recovery_step(region="Down"), 2)
        self.assertEqual(r.summary().unmet_final_orders, 0)
        self.assertIsNone(model.run([LaborShock("B", 1, start=3)]).recovery_step())
        self.assertEqual(model.run().recovery_step(), 0)

    def test_installation_delay(self):
        r = Simulation(chain(), 5, Config(rationing="rebuild")).run(
            [Damage("B", 10, {"A": 1}, lag=2), TransportShock("Up", "Down", 1)]
        )
        self.assertEqual(r.reconstruction.installed.tolist(), [0, 0, 0, 10, 10])
        self.assertEqual(
            r.production.query("producer == 'B'").capital_fraction.tolist(),
            [0.95, 0.95, 0.95, 1, 1],
        )
        self.assertEqual(r.summary().productive_damage, 10)

    def test_household_and_compound_damage(self):
        model = Simulation(chain(), 5)
        r = model.run([Damage("Down", 100, {"A": 1}, kind="household")])
        self.assertTrue(r.production.capital_fraction.eq(1).all())
        self.assertEqual(r.summary().household_damage, 100)
        with self.assertRaisesRegex(ValueError, "exceeds"):
            model.run([Damage("A", 55, {"A": 1}), Damage("A", 50, {"B": 1})])
        with self.assertRaisesRegex(ValueError, "sum to one"):
            Damage("A", 50, {"B": 0.5})

    def test_allocations_conserve(self):
        for rule in ("rebuild", "intermediate", "final", "proportional"):
            config = Config(trace=True, rationing=rule, max_overproduction=1.1)
            r = Simulation(chain(), 12, config).run(
                [
                    Damage("B", 45, {"A": 0.4, "B": 0.6}, lag=2, rebuild_steps=3),
                    DemandShock("Down", 0.2, duration=4),
                ]
            )
            t = r.trade.groupby(["step", "supplier"]).delivered.sum()
            p = r.production.set_index(["step", "producer"]).sort_index()
            np.testing.assert_allclose(t, p.output)
            self.assertTrue((r.trade.delivered <= r.trade.feasible + 1e-9).all())
            self.assertTrue(p.expansion.between(1, 1.1).all())
            a = r.reconstruction
            np.testing.assert_allclose(a.installed + a.installing + a.outstanding, 45)
            i = r.inventory
            np.testing.assert_allclose(i.opening - i.used + i.receipts, i.closing)
            self.assertTrue(i.closing.ge(0).all())
            s = r.summary()
            self.assertAlmostEqual(s.net_va_gap, s.gross_va_loss - s.gross_va_gain)

    def test_adaptive_sources(self):
        shock = TransportShock("c02", "c03", 1, sector="n02", duration=2)
        shares = []
        for mode in ("fixed", "adaptive"):
            r = Simulation(demo_economy(), 2, Config(trace=True, substitution=mode)).run([shock])
            z = r.trade.query("step == 1 and buyer == 'c03.n02' and label == 'p2'")
            shares.append(z.query("supplier == 'c02.n02'").amount.item() / z.amount.sum())
        self.assertLess(shares[1], shares[0])

    def test_custom_rule_guard(self):
        rules = Rules(allocate=lambda orders, output, kinds, config: orders * 2)
        with self.assertRaisesRegex(ValueError, "conserve"):
            Simulation(chain(), 2, rules=rules).run()


class Reproducibility(unittest.TestCase):
    def test_version_and_numpy_scalars_in_export(self):
        event = LaborShock("A", np.float32(0.5))
        run = Simulation(chain(), 2, Config(inventory_steps=np.int64(2))).run([event])
        with tempfile.TemporaryDirectory() as tmp:
            run.export(tmp)
            info = json.loads((Path(tmp) / "settings.json").read_text(encoding="utf-8"))
            self.assertEqual(info["package_version"], __version__)
            self.assertEqual(info["events"][0]["reduction"], 0.5)
            self.assertEqual(info["config"]["inventory_steps"], 2)

    def test_documented_example(self):
        model = Simulation(demo_economy(), steps=40)
        event = LaborShock("c02.n02", 0.6, start=3, duration=15, recovery=4)
        result = model.run([event])
        self.assertAlmostEqual(result.losses("step").output[3], 36400)
        self.assertAlmostEqual(result.summary().net_va_gap, 45495.59, places=2)
        self.assertEqual(result.recovery_step(), 21)
        self.assertTrue(result.trade.empty)
        self.assertTrue(result.inventory.empty)

    def test_producer_order_independence(self):
        e = demo_economy()
        reordered = Economy(e.producers.iloc[::-1].reset_index(), e.inputs, e.final)
        events = [LaborShock("c02.n02", 0.8, duration=3)]
        expected = Simulation(e, 12).run(events)
        actual = Simulation(reordered, 12).run(events)
        np.testing.assert_allclose(actual.losses("region"), expected.losses("region"), atol=1e-8)

    def test_single_node_with_no_intermediate_inputs(self):
        p = pd.DataFrame([{"id": "001", "sector": "service", "region": "R", "value_added": 10}])
        z = pd.DataFrame(columns=["supplier", "buyer", "amount"])
        y = pd.DataFrame([{"supplier": "001", "destination": "R", "amount": 10}])
        e = Economy(p, z, y)
        result = Simulation(e, 3).run([DemandShock("R", -0.5)])
        self.assertEqual(result.production.output.tolist(), [5, 10, 10])
        self.assertTrue(np.isinf(result.production.stock_limit).all())
