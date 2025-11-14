import sqlite3
from typing import Iterable, Sequence

DB_PATH = "ecom.db"

# Your SQL query goes here
QUERY = """
SELECT orders.order_id,
       customers.first_name,
       payments.amount
FROM orders
JOIN customers ON orders.customer_id = customers.customer_id
JOIN payments ON orders.order_id = payments.order_id
LIMIT 10;
"""

def format_rows(headers: Sequence[str], rows: Iterable[Sequence]) -> str:
    """Return a simple table string."""
    widths = [len(h) for h in headers]
    buffered_rows = []
    for row in rows:
        str_row = ["" if value is None else str(value) for value in row]
        buffered_rows.append(str_row)
        widths = [max(widths[i], len(str_row[i])) for i in range(len(headers))]

    def format_line(values: Sequence[str]) -> str:
        return " | ".join(value.ljust(widths[i]) for i, value in enumerate(values))

    divider = "-+-".join("-" * width for width in widths)
    output_lines = [format_line(headers), divider]
    for str_row in buffered_rows:
        output_lines.append(format_line(str_row))
    if not buffered_rows:
        output_lines.append("(no results)")

    return "\n".join(output_lines)

def run_query(query: str) -> None:
    conn = sqlite3.connect(DB_PATH)
    try:
        cursor = conn.execute(query)
        # ⭐ FIXED: cursor.keys() does NOT exist in Python 3.14
        headers = [col[0] for col in cursor.description]
        rows = cursor.fetchall()
    finally:
        conn.close()

    print(format_rows(headers, rows))

if __name__ == "__main__":
    run_query(QUERY.strip())
