import unittest, tempfile
from pharmacy.db import init_db
from pharmacy.catalog import add_medicine
from pharmacy.inventory import receive, issue, stock
from pharmacy.prescriptions import create_prescription, fulfill_prescription

class PharmacyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        init_db()
        try: add_medicine("Тестовый препарат", "Тест", 100, min_stock=2)
        except Exception: pass

    def test_receipt_increases_stock(self):
        before = sum(x["quantity"] for x in stock(1,1))
        receive(1,1,7,"2027-12-31",50,"2026-12-01")
        after = sum(x["quantity"] for x in stock(1,1))
        self.assertEqual(after-before,7)

    def test_prevent_negative_stock(self):
        with self.assertRaises(ValueError):
            issue(1,1,10**6,"2026-12-01")

    def test_prescription_consumes_stock(self):
        receive(1,1,10,"2027-12-31",50,"2026-12-01")
        before = sum(x["quantity"] for x in stock(1,1))
        pid = create_prescription("TEST-01","Петров П.П.","2026-12-01",[(1,3)])
        fulfill_prescription(pid,1,"2026-12-01")
        after = sum(x["quantity"] for x in stock(1,1))
        self.assertEqual(before-after,3)

if __name__ == "__main__":
    unittest.main()
