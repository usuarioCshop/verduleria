import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "verduleria.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def _column_names(conn, table):
    rows = conn.execute(f"PRAGMA table_info({table})").fetchall()
    return {r["name"] for r in rows}


def init_db():
    conn = get_connection()
    cur = conn.cursor()
    cur.executescript(
        """
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            purchase_price REAL NOT NULL DEFAULT 0 CHECK(purchase_price >= 0),
            profit_percent REAL NOT NULL DEFAULT 0 CHECK(profit_percent >= 0),
            price REAL NOT NULL CHECK(price >= 0),
            unit TEXT NOT NULL CHECK(unit IN ('kg', 'unidad'))
        );

        CREATE TABLE IF NOT EXISTS cash_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            opened_at TEXT NOT NULL,
            closed_at TEXT,
            opening_amount REAL NOT NULL CHECK(opening_amount >= 0),
            closing_counted REAL,
            status TEXT NOT NULL CHECK(status IN ('open', 'closed'))
        );

        CREATE TABLE IF NOT EXISTS sales (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id INTEGER,
            created_at TEXT NOT NULL,
            total REAL NOT NULL CHECK(total >= 0),
            FOREIGN KEY(session_id) REFERENCES cash_sessions(id)
        );

        CREATE TABLE IF NOT EXISTS cash_movements (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id INTEGER NOT NULL,
            created_at TEXT NOT NULL,
            type TEXT NOT NULL CHECK(type IN ('sale', 'income', 'expense')),
            amount REAL NOT NULL,
            description TEXT NOT NULL,
            sale_id INTEGER,
            FOREIGN KEY(session_id) REFERENCES cash_sessions(id),
            FOREIGN KEY(sale_id) REFERENCES sales(id)
        );

        CREATE TABLE IF NOT EXISTS sale_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sale_id INTEGER NOT NULL,
            product_name TEXT NOT NULL,
            unit TEXT NOT NULL,
            quantity REAL NOT NULL CHECK(quantity > 0),
            unit_price REAL NOT NULL CHECK(unit_price >= 0),
            subtotal REAL NOT NULL CHECK(subtotal >= 0),
            FOREIGN KEY(sale_id) REFERENCES sales(id)
        );
        """
    )
    # Migration for existing DBs that predate purchase_price/profit_percent.
    cols = _column_names(conn, "products")
    if "purchase_price" not in cols:
        cur.execute("ALTER TABLE products ADD COLUMN purchase_price REAL NOT NULL DEFAULT 0")
        cur.execute("UPDATE products SET purchase_price = price WHERE purchase_price = 0")
    if "profit_percent" not in cols:
        cur.execute("ALTER TABLE products ADD COLUMN profit_percent REAL NOT NULL DEFAULT 0")
    conn.commit()
    conn.close()
