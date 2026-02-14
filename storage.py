# storage.py
import sqlite3
from typing import Optional, List, Tuple, Dict, Any, Union

from menu import VIngredient, IVIngredient, dish


Ingredient = Union[VIngredient, IVIngredient]


class Storage:
    """
    SQLite-backed storage for:
      - ingredients (both V + IV in one table, distinguished by 'type')
      - dishes
      - dish_ingredients (many-to-many join)

    Notes:
      - For V ingredients, you typically care about:
          unit_weight (grams per portion/item) and cooktime (minutes), plus stock_weight (grams currently available).
      - For IV ingredients, you typically care about:
          canvaswait (seconds). (They’re assumed always on hand, so stock tracking is optional.)
    """

    def __init__(self, db_path: str = "menu.db"):
        self.db_path = db_path

    def connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def init_db(self) -> None:
        with self.connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS ingredients (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL UNIQUE,
                    type TEXT NOT NULL CHECK(type IN ('v', 'iv')),

                    -- For V ingredients (variable)
                    unit_weight REAL CHECK(unit_weight IS NULL OR unit_weight > 0),   -- grams per portion/item
                    cooktime INTEGER CHECK(cooktime IS NULL OR cooktime >= 0),        -- minutes
                    stock_weight REAL CHECK(stock_weight IS NULL OR stock_weight >= 0), -- grams currently available

                    -- For IV ingredients (invariable)
                    canvaswait INTEGER CHECK(canvaswait IS NULL OR canvaswait >= 0)   -- seconds
                );

                CREATE TABLE IF NOT EXISTS dishes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL UNIQUE
                );

                CREATE TABLE IF NOT EXISTS dish_ingredients (
                    dish_id INTEGER NOT NULL,
                    ingredient_id INTEGER NOT NULL,
                    quantity REAL NOT NULL DEFAULT 1 CHECK(quantity > 0),

                    PRIMARY KEY (dish_id, ingredient_id),
                    FOREIGN KEY (dish_id) REFERENCES dishes(id) ON DELETE CASCADE,
                    FOREIGN KEY (ingredient_id) REFERENCES ingredients(id) ON DELETE CASCADE
                );
                """
            )

    # --------------------------
    # Ingredient CRUD
    # --------------------------

    def add_vingredient(
        self,
        name: str,
        unit_weight: int,
        cooktime: int,
        stock_weight: int = 0,
    ) -> int:
        if not isinstance(name, str) or name.strip() == "":
            raise ValueError(
                "name must be a string and contain at least one letter")
        if unit_weight <= 0:
            raise ValueError("unit_weight must be > 0.")
        if cooktime < 0:
            raise ValueError("cooktime must be >= 0.")
        if stock_weight < 0:
            raise ValueError("stock_weight must be >= 0.")

        with self.connect() as conn:
            cur = conn.execute(
                """
                INSERT INTO ingredients (name, type, unit_weight, cooktime, stock_weight, canvaswait)
                VALUES (?, 'v', ?, ?, ?, NULL)
                """,
                (name, int(unit_weight), int(cooktime), int(stock_weight)),
            )
            # why just lastrowid? why not the full row?
            return int(cur.lastrowid)

    def add_ivingredient(self, name: str, canvaswait: int) -> int:
        if canvaswait < 0:
            raise ValueError("canvaswait must be >= 0.")

        with self.connect() as conn:
            cur = conn.execute(
                """
                INSERT INTO ingredients (name, type, unit_weight, cooktime, stock_weight, canvaswait)
                VALUES (?, 'iv', NULL, NULL, NULL, ?)
                """,
                (name, int(canvaswait)),
            )
            return int(cur.lastrowid)

    def upsert_vingredient(
        self,
        name: str,
        unit_weight: int,
        cooktime: int,
        stock_weight: Optional[int] = None,
    ) -> int:
        """
        Create or update a V ingredient by name.
        If stock_weight is None, existing stock_weight is preserved.
        Returns ingredient id.
        """
        if not isinstance(name, str) or name.strip() == "":  # double-check if name works
            raise ValueError(
                "name must be a string and have at least one letter")
        if unit_weight <= 0:
            raise ValueError("unit_weight must be > 0.")
        if cooktime < 0:
            raise ValueError("cooktime must be >= 0.")
        if stock_weight is not None and stock_weight < 0:
            raise ValueError("stock_weight must be >= 0.")

        with self.connect() as conn:
            row = conn.execute(
                "SELECT id, stock_weight FROM ingredients WHERE name = ?",
                (name,),
            ).fetchone()

            if row is None:
                return self.add_vingredient(
                    name=name,
                    unit_weight=unit_weight,
                    cooktime=cooktime,
                    stock_weight=0 if stock_weight is None else stock_weight,
                )

            new_stock = row["stock_weight"] if stock_weight is None else int(
                stock_weight)

            conn.execute(
                """
                UPDATE ingredients
                SET type='v', unit_weight=?, cooktime=?, stock_weight=?, canvaswait=NULL
                WHERE id=?
                """,
                (int(unit_weight), int(cooktime), new_stock, int(row["id"])),
            )
            return int(row["id"])

    def upsert_ivingredient(self, name: str, canvaswait: int) -> int:
        """
        Create or update an IV ingredient by name. Returns ingredient id.
        """
        if canvaswait < 0:
            raise ValueError("canvaswait must be >= 0.")

        with self.connect() as conn:
            row = conn.execute(
                "SELECT id FROM ingredients WHERE name = ?",
                (name,),
            ).fetchone()

            if row is None:
                return self.add_ivingredient(name=name, canvaswait=canvaswait)

            conn.execute(
                """
                UPDATE ingredients
                SET type='iv', canvaswait=?, unit_weight=NULL, cooktime=NULL, stock_weight=NULL
                WHERE id=?
                """,
                (int(canvaswait), int(row["id"])),
            )
            return int(row["id"])

    def get_ingredient_by_name(self, name: str) -> Optional[sqlite3.Row]:
        with self.connect() as conn:
            return conn.execute(
                "SELECT * FROM ingredients WHERE name = ?",
                (name,),
            ).fetchone()

    def list_ingredients(self) -> List[sqlite3.Row]:
        with self.connect() as conn:
            return conn.execute(
                "SELECT * FROM ingredients ORDER BY type, name"
            ).fetchall()

    def set_stock_weight(self, name: str, stock_weight: int) -> None:
        """
        Set current stock (grams) for a V ingredient.
        """
        if stock_weight < 0:
            raise ValueError("stock_weight must be >= 0.")

        with self.connect() as conn:
            row = conn.execute(
                "SELECT id, type FROM ingredients WHERE name = ?",
                (name,),
            ).fetchone()

            if row is None:
                raise KeyError(f"No ingredient named '{name}'")
            if row["type"] != "v":
                raise ValueError(
                    f"Ingredient '{name}' is not a V ingredient (type='v').")

            conn.execute(
                "UPDATE ingredients SET stock_weight = ? WHERE id = ?",
                (int(stock_weight), int(row["id"])),
            )

    def delete_ingredient(self, name: str) -> None:
        with self.connect() as conn:
            conn.execute("DELETE FROM ingredients WHERE name = ?", (name,))

    # --------------------------
    # Dish CRUD
    # --------------------------

    def add_dish(self, name: str) -> int:
        with self.connect() as conn:
            cur = conn.execute("INSERT INTO dishes (name) VALUES (?)", (name,))
            return int(cur.lastrowid)

    def get_dish_id(self, name: str) -> Optional[int]:
        with self.connect() as conn:
            row = conn.execute(
                "SELECT id FROM dishes WHERE name = ?",
                (name,),
            ).fetchone()
            return None if row is None else int(row["id"])

    def list_dishes(self) -> List[sqlite3.Row]:
        with self.connect() as conn:
            return conn.execute("SELECT * FROM dishes ORDER BY name").fetchall()

    def delete_dish(self, name: str) -> None:
        with self.connect() as conn:
            conn.execute("DELETE FROM dishes WHERE name = ?", (name,))

    # --------------------------
    # Dish ↔ Ingredients mapping
    # --------------------------

    def add_ingredient_to_dish(
        self,
        dish_name: str,
        ingredient_name: str,
        quantity: int = 1,
    ) -> None:
        """
        Link an ingredient to a dish with a quantity (default 1).
        You can interpret quantity however you like:
          - "1" chicken fillet
          - "15" grams of lettuce (if you choose to treat unit_weight differently)
        """
        if ingredient_name is not str or None:
            raise ValueError(
                "ingredient_name must be a string and must have at least one letter")
        if quantity <= 0:
            raise ValueError("quantity must be > 0.")

        with self.connect() as conn:
            dish_row = conn.execute(
                "SELECT id FROM dishes WHERE name = ?",
                (dish_name,),
            ).fetchone()
            if dish_row is None:
                raise KeyError(f"No dish named '{dish_name}'")

            ing_row = conn.execute(
                "SELECT id FROM ingredients WHERE name = ?",
                (ingredient_name,),
            ).fetchone()
            if ing_row is None:
                raise KeyError(f"No ingredient named '{ingredient_name}'")

            conn.execute(
                """
                INSERT INTO dish_ingredients (dish_id, ingredient_id, quantity)
                VALUES (?, ?, ?)
                ON CONFLICT(dish_id, ingredient_id) DO UPDATE SET quantity=excluded.quantity    ### ?????
                """,
                (int(dish_row["id"]), int(ing_row["id"]), int(quantity)),
            )

    def remove_ingredient_from_dish(self, dish_name: str, ingredient_name: str) -> None:
        with self.connect() as conn:
            dish_id = conn.execute(
                "SELECT id FROM dishes WHERE name=?",
                (dish_name,),
            ).fetchone()
            if dish_id is None:
                raise KeyError(f"No dish named '{dish_name}'")

            ing_id = conn.execute(
                "SELECT id FROM ingredients WHERE name=?",
                (ingredient_name,),
            ).fetchone()
            if ing_id is None:
                raise KeyError(f"No ingredient named '{ingredient_name}'")

            conn.execute(
                # is there potential for injection here?
                "DELETE FROM dish_ingredients WHERE dish_id=? AND ingredient_id=?",
                (int(dish_id["id"]), int(ing_id["id"])),
            )

    def get_dish_ingredients(self, dish_name: str) -> List[sqlite3.Row]:
        """
        Returns a list of joined rows with ingredient fields + quantity.
        """
        with self.connect() as conn:
            row = conn.execute(
                "SELECT id FROM dishes WHERE name=?",
                (dish_name,),
            ).fetchone()
            if row is None:
                raise KeyError(f"No dish named '{dish_name}'")

            return conn.execute(
                """
                SELECT i.*, di.quantity
                FROM dish_ingredients di
                JOIN ingredients i ON i.id = di.ingredient_id
                WHERE di.dish_id = ?
                ORDER BY i.type, i.name
                """,
                (int(row["id"]),),
            ).fetchall()

    # --------------------------
    # Convenience: rebuild your "dish" object from DB
    # --------------------------

    def load_dish_object(self, dish_name: str) -> dish:
        """
        Creates a menu.dish instance and fills it with VIngredient / IVIngredient objects.
        (Useful if you want the rest of your program to stay “object-oriented”.)
        """
        d = dish(dish_name)
        rows = self.get_dish_ingredients(dish_name)

        for r in rows:
            if r["type"] == "v":
                d.ingredients.append(
                    VIngredient(
                        name=r["name"], weight=r["unit_weight"], cooktime=r["cooktime"])
                )
            else:
                d.ingredients.append(
                    # do we need to do this for any other objects too?
                    IVIngredient(name=r["name"], canvaswait=r["canvaswait"])
                )

        return d
