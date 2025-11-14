import csv
import sqlite3
from pathlib import Path
from typing import Iterable, Sequence


DATA_DIR = Path("data")
DB_PATH = Path("ecom.db")


def load_csv(filename: str) -> list[dict[str, str]]:
    """Read a CSV file from DATA_DIR and return rows as dictionaries."""
    path = DATA_DIR / filename
    with path.open("r", encoding="utf-8", newline="") as csvfile:
        return list(csv.DictReader(csvfile))


def create_tables(conn: sqlite3.Connection) -> None:
    """Create tables with the expected schema."""
    statements = [
        """
        CREATE TABLE IF NOT EXISTS customers (
            customer_id INTEGER PRIMARY KEY,
            first_name TEXT NOT NULL,
            last_name TEXT NOT NULL,
            email TEXT NOT NULL,
            signup_date TEXT NOT NULL
        );
        """,
        """
        CREATE TABLE IF NOT EXISTS products (
            product_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            price REAL NOT NULL,
            stock_qty INTEGER NOT NULL
        );
        """,
        """
        CREATE TABLE IF NOT EXISTS orders (
            order_id INTEGER PRIMARY KEY,
            customer_id INTEGER NOT NULL,
            order_date TEXT NOT NULL,
            status TEXT NOT NULL,
            total_amount REAL NOT NULL,
            FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
        );
        """,
        """
        CREATE TABLE IF NOT EXISTS order_items (
            order_item_id INTEGER PRIMARY KEY,
            order_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            unit_price REAL NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders(order_id),
            FOREIGN KEY (product_id) REFERENCES products(product_id)
        );
        """,
        """
        CREATE TABLE IF NOT EXISTS payments (
            payment_id INTEGER PRIMARY KEY,
            order_id INTEGER NOT NULL,
            payment_date TEXT NOT NULL,
            amount REAL NOT NULL,
            method TEXT NOT NULL,
            status TEXT NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders(order_id)
        );
        """,
    ]
    cursor = conn.cursor()
    for statement in statements:
        cursor.execute(statement)
    conn.commit()


def insert_many(conn: sqlite3.Connection, sql: str, rows: Iterable[Sequence]) -> None:
    cursor = conn.cursor()
    cursor.executemany(sql, list(rows))
    conn.commit()


def main() -> None:
    customers = load_csv("customers.csv")
    products = load_csv("products.csv")
    orders = load_csv("orders.csv")
    order_items = load_csv("order_items.csv")
    payments = load_csv("payments.csv")

    conn = sqlite3.connect(DB_PATH)
    try:
        create_tables(conn)

        insert_many(
            conn,
            """
            INSERT OR REPLACE INTO customers (customer_id, first_name, last_name, email, signup_date)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                (
                    int(row["customer_id"]),
                    row["first_name"],
                    row["last_name"],
                    row["email"],
                    row["signup_date"],
                )
                for row in customers
            ),
        )

        insert_many(
            conn,
            """
            INSERT OR REPLACE INTO products (product_id, name, category, price, stock_qty)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                (
                    int(row["product_id"]),
                    row["name"],
                    row["category"],
                    float(row["price"]),
                    int(row["stock_qty"]),
                )
                for row in products
            ),
        )

        insert_many(
            conn,
            """
            INSERT OR REPLACE INTO orders (order_id, customer_id, order_date, status, total_amount)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                (
                    int(row["order_id"]),
                    int(row["customer_id"]),
                    row["order_date"],
                    row["status"],
                    float(row["total_amount"]),
                )
                for row in orders
            ),
        )

        insert_many(
            conn,
            """
            INSERT OR REPLACE INTO order_items (order_item_id, order_id, product_id, quantity, unit_price)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                (
                    int(row["order_item_id"]),
                    int(row["order_id"]),
                    int(row["product_id"]),
                    int(row["quantity"]),
                    float(row["unit_price"]),
                )
                for row in order_items
            ),
        )

        insert_many(
            conn,
            """
            INSERT OR REPLACE INTO payments (payment_id, order_id, payment_date, amount, method, status)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                (
                    int(row["payment_id"]),
                    int(row["order_id"]),
                    row["payment_date"],
                    float(row["amount"]),
                    row["method"],
                    row["status"],
                )
                for row in payments
            ),
        )
    finally:
        conn.commit()
        conn.close()


if __name__ == "__main__":
    main()

