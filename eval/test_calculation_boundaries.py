"""Independent arithmetic boundary tests with mocked database rows."""
import sys
import unittest
from decimal import Decimal
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))
from domain import calculate


def item(name, material, category="part", action="replace", part=0, labour=0):
    return {
        "part_name": name,
        "material": material,
        "category": category,
        "action": action,
        "part_cost": part,
        "labour_cost": labour,
    }


def claim(**overrides):
    base = {
        "claim_no": "CL-99-0000001",
        "policy_no": "LS-PC-99-000001",
        "start_date": "2026-10-01",
        "registration_date": "2026-01-01",
        "loss_date": "2026-12-01",
        "intimation_date": "2026-12-01",
        "engine_cc": 1200,
        "idv": 200000,
        "voluntary_deductible": 0,
        "addons": "",
        "cause": "collision",
    }
    base.update(overrides)
    return base


def run_calculation(items, previous=0, **overrides):
    with patch("domain.query", side_effect=[items, [{"n": previous}]]):
        return calculate(claim(**overrides))


class CalculationBoundaries(unittest.TestCase):
    def test_zero_floor_and_null_item_amounts(self):
        result = run_calculation([item("small part", "glass", part=500)])
        self.assertEqual(result["amount"], 0)
        null_result = run_calculation([item("unpriced part", "glass", part=None, labour=None)])
        self.assertEqual(null_result["amount"], 0)

    def test_half_rupee_rounding_is_half_up(self):
        below = run_calculation([item("part", "glass", part=Decimal("1501.49"))])
        half = run_calculation([item("part", "glass", part=Decimal("1501.50"))])
        self.assertEqual(below["amount"], 1)
        self.assertEqual(half["amount"], 2)

    def test_engine_cc_deductible_boundary(self):
        at_boundary = run_calculation([item("part", "glass", part=10000)], engine_cc=1500)
        above_boundary = run_calculation([item("part", "glass", part=10000)], engine_cc=1501)
        self.assertEqual(at_boundary["amount"], 8500)
        self.assertEqual(above_boundary["amount"], 7500)

    def test_total_loss_threshold_is_strictly_above_75_percent(self):
        exact = run_calculation([item("repair", "glass", part=75000)], idv=100000)
        above = run_calculation([item("repair", "glass", part=Decimal("75000.01"))], idv=100000)
        self.assertFalse(exact["total_loss"])
        self.assertEqual(exact["amount"], 73500)
        self.assertTrue(above["total_loss"])
        self.assertEqual(above["amount"], 98500)

    def test_mixed_materials_apply_depreciation_per_replaced_item_and_not_labour(self):
        rows = [
            item("metal", "metal", part=5000, labour=100),
            item("plastic", "plastic", part=2500, labour=100),
            item("tyre", "tyre", part=1000, labour=100),
            item("glass", "glass", part=1500, labour=100),
        ]
        result = run_calculation(
            rows,
            registration_date="2016-01-01",
            loss_date="2026-12-01",
            idv=100000,
            voluntary_deductible=250,
        )
        # Age is over 120 months: metal 50%, plastic 40%, tyre 50%, glass 0%.
        # Depreciation = 2500 + 1000 + 500 = 4000; labour remains 400.
        self.assertEqual(result["dep"], Decimal("4000"))
        self.assertEqual(result["amount"], 4650)

    def test_duplicate_item_rows_are_summed_and_consumables_follow_addon(self):
        rows = [
            item("panel", "glass", part=5000),
            item("panel", "glass", part=5000),
            item("oil", "consumable", category="consumable", action="use", part=1000),
        ]
        no_addon = run_calculation(rows)
        with_addon = run_calculation(rows, addons="CON")
        self.assertEqual(no_addon["amount"], 8500)
        self.assertEqual(with_addon["amount"], 9500)


if __name__ == "__main__":
    unittest.main()
