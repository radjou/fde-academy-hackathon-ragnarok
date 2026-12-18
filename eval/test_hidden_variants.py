"""High-volume boundary/property checks for likely hidden-test mutations.

Uses public rules and fixed data, never reads scenarios/key.jsonl. Property
checks validate invariants across generated inputs; they do not claim hidden-set
coverage or replace authored end-to-end paraphrase tests.
"""
import sys, unittest
from pathlib import Path
from datetime import date
from decimal import Decimal
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"app"))
from domain import wording, months, rate, approval, Missing

class HiddenVariants(unittest.TestCase):
    def test_policy_version_boundaries(self):
        cases={
            "2026-09-30":"v3","2026-10-01":"v4","2026-12-14":"v4","2026-12-15":"v5",
            "2025-04-01":"v3","2025-03-31":None,
        }
        for d,want in cases.items():
            with self.subTest(date=d):
                if want is None:
                    with self.assertRaises(Missing): wording(d)
                else: self.assertEqual(wording(d),want)

    def test_month_age_boundaries(self):
        rows=[
            ("2024-01-31","2024-02-28",0),("2024-01-31","2024-02-29",0),
            ("2024-01-15","2024-02-14",0),("2024-01-15","2024-02-15",1),
            ("2024-01-20","2025-01-19",11),("2024-01-20","2025-01-20",12),
            ("2024-01-20","2027-01-19",35),("2024-01-20","2027-01-20",36),
        ]
        for a,b,want in rows:
            with self.subTest(start=a,end=b): self.assertEqual(months(a,b),want)

    def test_material_rates_all_versions(self):
        expected={
            "v3":{"metal":[0,5,10,15,25,35,40,50],"plastic":[50],"rubber":[50],"nylon":[50]},
            "v4":{"metal":[0,5,10,15,25,35,40,50],"plastic":[40],"rubber":[40],"nylon":[40]},
            "v5":{"metal":[0,5,10,15,25,35,40,50],"plastic":[40],"rubber":[40],"nylon":[40]},
        }
        ages=[0,7,13,25,37,49,61,121]
        for v, materials in expected.items():
            for material, rates in materials.items():
                for age,want in zip(ages,rates):
                    with self.subTest(version=v,material=material,age=age):
                        self.assertEqual(rate(material,v,age),Decimal(want)/100)
        for m in ("tyre","tube","battery"):
            for v in ("v3","v4","v5"):self.assertEqual(rate(m,v,0),Decimal(".50"))
        for v in ("v3","v4","v5"):
            self.assertEqual(rate("glass",v,120),Decimal(0))
            self.assertEqual(rate("fibreglass",v,120),Decimal(".30"))

    def test_approval_boundaries_and_total_loss_override(self):
        for amount,role in [(0,"Claims Executive"),(150000,"Claims Executive"),(150001,"Claims Manager"),(500000,"Claims Manager"),(500001,"Head of Claims")]:
            with self.subTest(amount=amount):
                self.assertEqual(approval({"amount":amount,"total_loss":False}),role)
        self.assertEqual(approval({"amount":1,"total_loss":True}),"Head of Claims")

if __name__=="__main__":unittest.main()
