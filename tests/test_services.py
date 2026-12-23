import os
import tempfile
import unittest
from pathlib import Path


class TempDBTestCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        import app.db as db

        self._orig_db_path = db.DB_PATH
        db.DB_PATH = Path(self.tmp.name) / "test.db"
        db.init_db()

    def tearDown(self):
        import app.db as db

        db.DB_PATH = self._orig_db_path
        self.tmp.cleanup()


class TestPricing(TempDBTestCase):
    def test_sale_price_from_purchase_plus_profit(self):
        from app import services

        services.add_product("Tomate", purchase_price=100, profit_percent=30, unit="kg")
        products = services.list_products()
        self.assertEqual(len(products), 1)
        p = products[0]
        self.assertAlmostEqual(p["purchase_price"], 100.0)
        self.assertAlmostEqual(p["profit_percent"], 30.0)
        self.assertAlmostEqual(p["price"], 130.0)  # precio de venta calculado

    def test_sale_price_zero_profit(self):
        from app import services

        services.add_product("Lechuga", purchase_price=50, profit_percent=0, unit="unidad")
        p = services.list_products()[0]
        self.assertAlmostEqual(p["price"], 50.0)


class TestPaymentChange(TempDBTestCase):
    def test_calculate_change(self):
        from app import services

        change = services.calculate_change(total=130.0, paid=200.0)
        self.assertAlmostEqual(change, 70.0)

    def test_calculate_change_insufficient_payment_raises(self):
        from app import services

        with self.assertRaises(ValueError):
            services.calculate_change(total=130.0, paid=100.0)


if __name__ == "__main__":
    unittest.main()
