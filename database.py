"""
database.py
-----------
Small data-access layer for the billing app.

Two tables:
  bills       -> one row per invoice (header info + totals)
  bill_items  -> one row per line item on an invoice (foreign key -> bills.id)

Keeping header and line items in separate, related tables (instead of one
flat CSV) is what lets the analytics dashboard answer questions like
"what are the top-selling items" or "average items per bill" with simple
SQL / pandas groupbys, instead of re-parsing strings.
"""

import sqlite3
from datetime import datetime
from pathlib import Path

DB_PATH = Path(__file__).parent / "billing.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS bills (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT NOT NULL,
            address TEXT,
            phone TEXT,
            bill_date TEXT NOT NULL,
            bill_time TEXT NOT NULL,
            subtotal REAL NOT NULL,
            tax REAL NOT NULL,
            discount_pct REAL NOT NULL,
            discount_amount REAL NOT NULL,
            grand_total REAL NOT NULL
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS bill_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            bill_id INTEGER NOT NULL,
            item_name TEXT NOT NULL,
            price REAL NOT NULL,
            quantity INTEGER NOT NULL,
            total_price REAL NOT NULL,
            FOREIGN KEY (bill_id) REFERENCES bills (id)
        )
        """
    )

    conn.commit()
    conn.close()


def save_bill(customer_name, address, phone, items, subtotal, tax,
              discount_pct, discount_amount, grand_total, bill_datetime=None):
    """
    items: list of dicts like {"item_name": str, "price": float, "quantity": int, "total_price": float}
    Returns the new bill id.
    """
    if bill_datetime is None:
        bill_datetime = datetime.now()

    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        """
        INSERT INTO bills (customer_name, address, phone, bill_date, bill_time,
                            subtotal, tax, discount_pct, discount_amount, grand_total)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            customer_name, address, phone,
            bill_datetime.strftime("%Y-%m-%d"),
            bill_datetime.strftime("%H:%M:%S"),
            subtotal, tax, discount_pct, discount_amount, grand_total,
        ),
    )
    bill_id = cur.lastrowid

    for item in items:
        cur.execute(
            """
            INSERT INTO bill_items (bill_id, item_name, price, quantity, total_price)
            VALUES (?, ?, ?, ?, ?)
            """,
            (bill_id, item["item_name"], item["price"], item["quantity"], item["total_price"]),
        )

    conn.commit()
    conn.close()
    return bill_id


def get_all_bills_df():
    import pandas as pd
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM bills ORDER BY bill_date, bill_time", conn)
    conn.close()
    return df


def get_all_items_df():
    import pandas as pd
    conn = get_connection()
    df = pd.read_sql_query(
        """
        SELECT bi.*, b.bill_date, b.customer_name
        FROM bill_items bi
        JOIN bills b ON bi.bill_id = b.id
        """,
        conn,
    )
    conn.close()
    return df


def clear_all_data():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM bill_items")
    cur.execute("DELETE FROM bills")
    conn.commit()
    conn.close()
