import csv
import random
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path
from typing import List


DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)


@dataclass
class Customer:
    customer_id: int
    first_name: str
    last_name: str
    email: str
    signup_date: datetime


@dataclass
class Product:
    product_id: int
    name: str
    category: str
    price: float
    stock_qty: int


@dataclass
class Order:
    order_id: int
    customer_id: int
    order_date: datetime
    status: str
    total_amount: float


@dataclass
class OrderItem:
    order_item_id: int
    order_id: int
    product_id: int
    quantity: int
    unit_price: float


@dataclass
class Payment:
    payment_id: int
    order_id: int
    payment_date: datetime
    amount: float
    method: str
    status: str


FIRST_NAMES = ["Alex", "Jordan", "Sam", "Taylor", "Morgan", "Casey", "Riley", "Jamie", "Parker", "Drew"]
LAST_NAMES = ["Lee", "Kim", "Patel", "Garcia", "Chen", "Nguyen", "Lopez", "Singh", "Brown", "Davis"]
CATEGORIES = ["Electronics", "Home", "Beauty", "Fitness", "Books", "Toys"]
PRODUCTS = [
    ("Wireless Earbuds", "Electronics", 79.99),
    ("Smart Lamp", "Home", 49.5),
    ("Face Serum", "Beauty", 35.0),
    ("Yoga Mat", "Fitness", 25.0),
    ("Mystery Novel", "Books", 12.99),
    ("STEM Robot Kit", "Toys", 59.0),
    ("Portable Charger", "Electronics", 29.99),
    ("Air Purifier", "Home", 120.0),
    ("Fitness Tracker", "Fitness", 99.0),
    ("Cookbook", "Books", 18.5),
]
PAYMENT_METHODS = ["credit_card", "paypal", "apple_pay", "google_pay"]
PAYMENT_STATUSES = ["completed", "pending"]
ORDER_STATUSES = ["processing", "shipped", "delivered", "cancelled"]


def random_date(start: datetime, end: datetime) -> datetime:
    delta = end - start
    random_seconds = random.randint(0, int(delta.total_seconds()))
    return start + timedelta(seconds=random_seconds)


def generate_customers(count: int) -> List[Customer]:
    base_date = datetime.now() - timedelta(days=365)
    customers: List[Customer] = []
    for cid in range(1, count + 1):
        first = random.choice(FIRST_NAMES)
        last = random.choice(LAST_NAMES)
        email = f"{first.lower()}.{last.lower()}{cid}@example.com"
        signup = random_date(base_date, datetime.now())
        customers.append(Customer(cid, first, last, email, signup))
    return customers


def generate_products() -> List[Product]:
    products: List[Product] = []
    for pid, (name, category, price) in enumerate(PRODUCTS, start=1):
        stock = random.randint(20, 200)
        products.append(Product(pid, name, category, round(price, 2), stock))
    return products


def generate_orders(customers: List[Customer], count: int) -> List[Order]:
    orders: List[Order] = []
    for oid in range(1, count + 1):
        customer = random.choice(customers)
        order_date = random_date(customer.signup_date, datetime.now())
        status = random.choice(ORDER_STATUSES)
        orders.append(Order(oid, customer.customer_id, order_date, status, 0.0))
    return orders


def generate_order_items(orders: List[Order], products: List[Product]) -> List[OrderItem]:
    order_items: List[OrderItem] = []
    item_id = 1
    for order in orders:
        num_items = random.randint(1, 4)
        selected_products = random.sample(products, num_items)
        order_total = 0.0
        for product in selected_products:
            quantity = random.randint(1, 3)
            unit_price = product.price
            order_total += quantity * unit_price
            order_items.append(OrderItem(item_id, order.order_id, product.product_id, quantity, unit_price))
            item_id += 1
        order.total_amount = round(order_total, 2)
    return order_items


def generate_payments(orders: List[Order]) -> List[Payment]:
    payments: List[Payment] = []
    for pid, order in enumerate(orders, start=1):
        payment_date = order.order_date + timedelta(hours=random.randint(1, 72))
        amount = order.total_amount
        method = random.choice(PAYMENT_METHODS)
        status = "completed" if order.status != "cancelled" else random.choice(PAYMENT_STATUSES)
        if status == "pending":
            amount = round(amount * random.uniform(0.2, 0.8), 2)
        payments.append(Payment(pid, order.order_id, payment_date, round(amount, 2), method, status))
    return payments


def write_csv(filename: str, headers: List[str], rows: List[List[str]]) -> None:
    path = DATA_DIR / filename
    with path.open("w", newline="", encoding="utf-8") as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(headers)
        writer.writerows(rows)


def main() -> None:
    random.seed(42)
    customers = generate_customers(20)
    products = generate_products()
    orders = generate_orders(customers, 30)
    order_items = generate_order_items(orders, products)
    payments = generate_payments(orders)

    write_csv(
        "customers.csv",
        ["customer_id", "first_name", "last_name", "email", "signup_date"],
        [
            [c.customer_id, c.first_name, c.last_name, c.email, c.signup_date.isoformat()]
            for c in customers
        ],
    )

    write_csv(
        "products.csv",
        ["product_id", "name", "category", "price", "stock_qty"],
        [
            [p.product_id, p.name, p.category, f"{p.price:.2f}", p.stock_qty]
            for p in products
        ],
    )

    write_csv(
        "orders.csv",
        ["order_id", "customer_id", "order_date", "status", "total_amount"],
        [
            [o.order_id, o.customer_id, o.order_date.isoformat(), o.status, f"{o.total_amount:.2f}"]
            for o in orders
        ],
    )

    write_csv(
        "order_items.csv",
        ["order_item_id", "order_id", "product_id", "quantity", "unit_price"],
        [
            [i.order_item_id, i.order_id, i.product_id, i.quantity, f"{i.unit_price:.2f}"]
            for i in order_items
        ],
    )

    write_csv(
        "payments.csv",
        ["payment_id", "order_id", "payment_date", "amount", "method", "status"],
        [
            [p.payment_id, p.order_id, p.payment_date.isoformat(), f"{p.amount:.2f}", p.method, p.status]
            for p in payments
        ],
    )


if __name__ == "__main__":
    main()
    print("Files generated in:", Path.cwd())



