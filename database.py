"""SQLite database layer: table creation and all SQL operations."""
import sqlite3
from contextlib import contextmanager

DB_PATH = "products.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS products (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,   -- unique product identifier
    name         TEXT    NOT NULL,
    price        REAL    NOT NULL CHECK (price >= 0),
    availability TEXT,
    url          TEXT    NOT NULL UNIQUE               -- UNIQUE prevents duplicates
);
"""


@contextmanager
def get_conn(db_path=DB_PATH):
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except sqlite3.Error:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db(db_path=DB_PATH):
    with get_conn(db_path) as conn:
        conn.executescript(SCHEMA)


# ---------- CREATE ----------
def insert_product(name, price, availability, url, db_path=DB_PATH):
    """Insert a product. Returns True if inserted, False if duplicate URL."""
    with get_conn(db_path) as conn:
        cur = conn.execute(
            "INSERT OR IGNORE INTO products (name, price, availability, url) "
            "VALUES (?, ?, ?, ?)",
            (name, price, availability, url),
        )
        return cur.rowcount == 1


# ---------- READ ----------
def get_all(db_path=DB_PATH):
    with get_conn(db_path) as conn:
        return conn.execute("SELECT * FROM products ORDER BY id").fetchall()


def get_by_id(product_id, db_path=DB_PATH):
    with get_conn(db_path) as conn:
        return conn.execute(
            "SELECT * FROM products WHERE id = ?", (product_id,)
        ).fetchone()


def count_products(db_path=DB_PATH):
    with get_conn(db_path) as conn:
        return conn.execute("SELECT COUNT(*) FROM products").fetchone()[0]


# ---------- UPDATE ----------
def update_product(product_id, name=None, price=None, availability=None, db_path=DB_PATH):
    fields, values = [], []
    if name is not None:
        fields.append("name = ?"); values.append(name)
    if price is not None:
        fields.append("price = ?"); values.append(price)
    if availability is not None:
        fields.append("availability = ?"); values.append(availability)
    if not fields:
        return False
    values.append(product_id)
    with get_conn(db_path) as conn:
        cur = conn.execute(
            f"UPDATE products SET {', '.join(fields)} WHERE id = ?", values
        )
        return cur.rowcount == 1


# ---------- DELETE ----------
def delete_product(product_id, db_path=DB_PATH):
    with get_conn(db_path) as conn:
        cur = conn.execute("DELETE FROM products WHERE id = ?", (product_id,))
        return cur.rowcount == 1


# ---------- SEARCH / FILTER ----------
def search_by_name(keyword, db_path=DB_PATH):
    with get_conn(db_path) as conn:
        return conn.execute(
            "SELECT * FROM products WHERE name LIKE ? ORDER BY name",
            (f"%{keyword}%",),
        ).fetchall()


def filter_by_price(min_price=0, max_price=1e9, db_path=DB_PATH):
    with get_conn(db_path) as conn:
        return conn.execute(
            "SELECT * FROM products WHERE price BETWEEN ? AND ? ORDER BY price",
            (min_price, max_price),
        ).fetchall()


def search_and_filter(keyword="", min_price=0, max_price=1e9, db_path=DB_PATH):
    with get_conn(db_path) as conn:
        return conn.execute(
            "SELECT * FROM products WHERE name LIKE ? AND price BETWEEN ? AND ? "
            "ORDER BY price",
            (f"%{keyword}%", min_price, max_price),
        ).fetchall()


# ---------- AGGREGATES ----------
def cheapest(db_path=DB_PATH):
    with get_conn(db_path) as conn:
        return conn.execute(
            "SELECT * FROM products WHERE price = (SELECT MIN(price) FROM products)"
        ).fetchall()


def most_expensive(db_path=DB_PATH):
    with get_conn(db_path) as conn:
        return conn.execute(
            "SELECT * FROM products WHERE price = (SELECT MAX(price) FROM products)"
        ).fetchall()


def average_price(db_path=DB_PATH):
    with get_conn(db_path) as conn:
        return conn.execute("SELECT AVG(price) FROM products").fetchone()[0]
