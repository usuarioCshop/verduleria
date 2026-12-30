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


class TestReports(TempDBTestCase):
    def test_top_selling_products(self):
        from app import services

        # two products, different units
        services.add_product("Tomate", purchase_price=100, profit_percent=0, unit="kg")
        services.add_product("Naranja", purchase_price=50, profit_percent=0, unit="unidad")
        products = {p["name"]: p for p in services.list_products()}

        session_id = services.open_cash_session(0)
        # sale 1: 2kg tomate, 3 unidades naranja
        services.create_sale(session_id, [
            {"product_name": "Tomate", "unit": "kg", "quantity": 2, "unit_price": products["Tomate"]["price"]},
            {"product_name": "Naranja", "unit": "unidad", "quantity": 3, "unit_price": products["Naranja"]["price"]},
        ])
        # sale 2: 5kg tomate, 1 unidad naranja
        services.create_sale(session_id, [
            {"product_name": "Tomate", "unit": "kg", "quantity": 5, "unit_price": products["Tomate"]["price"]},
            {"product_name": "Naranja", "unit": "unidad", "quantity": 1, "unit_price": products["Naranja"]["price"]},
        ])

        top = services.get_top_selling_products(limit=2)
        self.assertEqual(len(top), 2)
        # Tomate total 7kg, Naranja total 4 unidades
        self.assertEqual(top[0]["product_name"], "Tomate")
        self.assertEqual(top[0]["unit"], "kg")
        self.assertAlmostEqual(top[0]["total_quantity"], 7.0)
        self.assertAlmostEqual(top[0]["total_amount"], 700.0)

        self.assertEqual(top[1]["product_name"], "Naranja")
        self.assertEqual(top[1]["unit"], "unidad")
        self.assertAlmostEqual(top[1]["total_quantity"], 4.0)
        self.assertAlmostEqual(top[1]["total_amount"], 200.0)

        # limit works
        top1 = services.get_top_selling_products(limit=1)
        self.assertEqual(len(top1), 1)
        self.assertEqual(top1[0]["product_name"], "Tomate")


class TestCashClosingsReport(TempDBTestCase):
    def test_list_closed_sessions_filters_and_default_last_30_days(self):
        from app import services, db

        # create closed sessions with controlled dates
        conn = db.get_connection()
        conn.execute(
            "INSERT INTO cash_sessions (id, opened_at, closed_at, opening_amount, closing_counted, status) VALUES (1,'2026-11-01 08:00:00','2026-11-01 20:00:00',100,150,'closed')"
        )
        conn.execute(
            "INSERT INTO cash_sessions (id, opened_at, closed_at, opening_amount, closing_counted, status) VALUES (2,'2026-12-10 08:00:00','2026-12-10 20:00:00',200,260,'closed')"
        )
        conn.execute(
            "INSERT INTO cash_sessions (id, opened_at, closed_at, opening_amount, closing_counted, status) VALUES (3,'2026-12-20 08:00:00','2026-12-20 20:00:00',300,390,'closed')"
        )
        # open session should not appear
        conn.execute(
            "INSERT INTO cash_sessions (id, opened_at, closed_at, opening_amount, closing_counted, status) VALUES (4,'2026-12-25 08:00:00',NULL,50,NULL,'open')"
        )
        conn.commit()
        conn.close()

        # explicit filter
        rows = services.list_closed_cash_sessions(date_from="2026-12-01", date_to="2026-12-15")
        self.assertEqual([r["id"] for r in rows], [2])

        # no filter => last 30 days relative to "today" (most recent first)
        rows = services.list_closed_cash_sessions(today="2026-12-26")
        self.assertEqual([r["id"] for r in rows], [3, 2])


class TestProductPromotion(TempDBTestCase):
    def test_product_promo_fields_saved_and_listed(self):
        from app import services

        services.add_product(
            "Tomate",
            purchase_price=3000,
            profit_percent=0,
            unit="kg",
            promo_enabled=True,
            promo_quantity=2,
            promo_price=5000,
        )
        p = services.list_products()[0]
        self.assertEqual(p["name"], "Tomate")
        self.assertAlmostEqual(p["price"], 3000.0)  # normal sale price
        self.assertEqual(bool(p["promo_enabled"]), True)
        self.assertAlmostEqual(p["promo_quantity"], 2.0)
        self.assertAlmostEqual(p["promo_price"], 5000.0)

    def test_product_promo_defaults_off(self):
        from app import services

        services.add_product("Papa", purchase_price=100, profit_percent=0, unit="kg")
        p = services.list_products()[0]
        self.assertEqual(bool(p["promo_enabled"]), False)
        self.assertAlmostEqual(p["promo_quantity"], 0.0)
        self.assertAlmostEqual(p["promo_price"], 0.0)
