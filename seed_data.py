"""
seed_data.py
------------
Generates realistic-looking demo bills so the Analytics Dashboard has
something to show right after cloning the repo (nice for a portfolio demo
/ GitHub README screenshot, without needing a real user to type in bills).

Run once with:
    python seed_data.py
"""

import random
from datetime import datetime, timedelta

from database import init_db, save_bill

random.seed(42)

CUSTOMERS = [
    ("Ravi Kumar", "Panipat, HR"), ("Priya Sharma", "Delhi"),
    ("Amit Verma", "Sonipat, HR"), ("Neha Singh", "Karnal, HR"),
    ("Suresh Patel", "Ambala, HR"), ("Anjali Gupta", "Panipat, HR"),
    ("Vikram Rao", "Chandigarh"), ("Pooja Mehta", "Rohtak, HR"),
]

PRODUCTS = [
    ("Rice 5kg", 350), ("Sunflower Oil 1L", 180), ("Wheat Flour 10kg", 420),
    ("Toor Dal 1kg", 150), ("Sugar 5kg", 240), ("Tea Powder 500g", 210),
    ("Detergent 1kg", 130), ("Toothpaste", 95), ("Shampoo 200ml", 160),
    ("Biscuits Pack", 40), ("Milk 1L", 60), ("Butter 500g", 260),
]

TAX_RATE = 18
DISCOUNT_TIERS = [
    (5_000, 10_000, 2), (10_000, 15_000, 5), (15_000, 50_000, 10),
    (50_000, 100_000, 15), (100_000, 99_999_999, 20),
]


def get_discount_pct(amount):
    for low, high, pct in DISCOUNT_TIERS:
        if low <= amount < high:
            return pct
    return 0


def seed_demo_data():
    """Populate the database with ~60 days of demo bills. Safe to call from the app UI."""
    init_db()
    today = datetime.now()

    for day_offset in range(60, -1, -1):
        bill_date = today - timedelta(days=day_offset)
        n_bills_today = random.randint(1, 5)

        for _ in range(n_bills_today):
            customer, address = random.choice(CUSTOMERS)
            phone = f"9{random.randint(100000000, 999999999)}"

            n_items = random.randint(1, 6)
            chosen = random.sample(PRODUCTS, n_items)
            items = []
            subtotal = 0
            for name, base_price in chosen:
                qty = random.randint(1, 10)
                price = base_price * random.uniform(0.95, 1.1)
                total_price = round(price * qty, 2)
                items.append({"item_name": name, "price": round(price, 2),
                              "quantity": qty, "total_price": total_price})
                subtotal += total_price

            tax = subtotal * TAX_RATE / 100
            gst_total = subtotal + tax
            discount_pct = get_discount_pct(gst_total)
            discount_amount = gst_total * discount_pct / 100
            grand_total = gst_total - discount_amount

            bill_time = bill_date.replace(
                hour=random.randint(9, 20), minute=random.randint(0, 59)
            )

            save_bill(
                customer, address, phone, items,
                subtotal, tax, discount_pct, discount_amount, grand_total,
                bill_datetime=bill_time,
            )

    print("Demo data seeded into billing.db")


if __name__ == "__main__":
    seed_demo_data()
