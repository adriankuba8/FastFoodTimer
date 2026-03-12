import os
import tempfile
import unittest

from storage import Storage


class TestStorage(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.tmpdir.name, "test.db")
        self.store = Storage(self.db_path)
        self.store.init_db()

    def tearDown(self):
        # Delete the temporary database file after each test
        self.tmpdir.cleanup()

    def test_add_and_get_vingredient(self):
        self.store.add_vingredient(
            name="Chicken", unit_weight=100, cooktime=8, stock_weight=500)

        row = self.store.get_ingredient_by_name("Chicken")
        self.assertIsNotNone(row)
        self.assertEqual(row["name"], "Chicken")
        self.assertEqual(row["type"], "v")
        self.assertEqual(row["unit_weight"], 100)
        self.assertEqual(row["cooktime"], 8)
        self.assertEqual(row["stock_weight"], 500)
        self.assertIsNone(row["canvaswait"])

    def test_add_and_get_ivingredient(self):
        self.store.add_ivingredient(name="Salt", canvaswait=30)

        row = self.store.get_ingredient_by_name("Salt")
        self.assertIsNotNone(row)
        self.assertEqual(row["type"], "iv")
        self.assertEqual(row["canvaswait"], 30)
        self.assertIsNone(row["unit_weight"])
        self.assertIsNone(row["cooktime"])
        self.assertIsNone(row["stock_weight"])

    def test_set_stock_weight_only_for_v(self):
        self.store.add_vingredient("Lettuce", 20, 0, 100)
        self.store.set_stock_weight("Lettuce", 250)

        row = self.store.get_ingredient_by_name("Lettuce")
        self.assertEqual(row["stock_weight"], 250)

    def test_set_stock_weight_raises_for_iv(self):
        self.store.add_ivingredient("Ketchup", 10)
        with self.assertRaises(ValueError):
            self.store.set_stock_weight("Ketchup", 100)

    def test_upsert_preserves_stock_when_none(self):
        self.store.add_vingredient("Chicken", 100, 8, 500)
        self.store.upsert_vingredient(
            "Chicken", unit_weight=120, cooktime=9, stock_weight=None)

        row = self.store.get_ingredient_by_name("Chicken")
        self.assertEqual(row["unit_weight"], 120)
        self.assertEqual(row["cooktime"], 9)
        self.assertEqual(row["stock_weight"], 500)  # unchanged

    def test_add_dish_and_link_ingredient(self):
        self.store.add_dish("Burger")
        self.store.add_vingredient("Patty", 100, 5, 1000)

        self.store.add_ingredient_to_dish("Burger", "Patty", quantity=2)

        rows = self.store.get_dish_ingredients("Burger")
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["name"], "Patty")
        self.assertEqual(rows[0]["quantity"], 2)

    def test_remove_ingredient_from_dish(self):
        self.store.add_dish("Burger")
        self.store.add_vingredient("Patty", 100, 5, 1000)
        self.store.add_ingredient_to_dish("Burger", "Patty", quantity=2)

        self.store.remove_ingredient_from_dish("Burger", "Patty")
        rows = self.store.get_dish_ingredients("Burger")
        self.assertEqual(rows, [])  # nothing linked now


if __name__ == "__main__":
    unittest.main()
