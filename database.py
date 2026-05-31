import os
import sqlite3
from datetime import datetime
from typing import Dict, List

DB_PATH = os.path.join(os.path.dirname(__file__), "database.db")


def _connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_db() -> None:
    conn = _connect()
    cursor = conn.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS receipts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            store_name TEXT,
            date TEXT,
            amount REAL,
            category TEXT,
            raw_text TEXT,
            image_path TEXT,
            created_at TEXT
        )
        """
    )
    conn.commit()
    conn.close()


def add_receipt(store_name: str, date: str, amount: float, category: str, raw_text: str, image_path: str) -> None:
    conn = _connect()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO receipts (store_name, date, amount, category, raw_text, image_path, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (store_name, date, amount, category, raw_text, image_path, datetime.now().isoformat()),
    )
    conn.commit()
    conn.close()


def fetch_all_receipts() -> List[sqlite3.Row]:
    conn = _connect()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM receipts ORDER BY id DESC")
    rows = cursor.fetchall()
    conn.close()
    return rows


def fetch_monthly_summary(year: int, month: int) -> Dict[str, object]:
    conn = _connect()
    cursor = conn.cursor()
    start = f"{year:04d}-{month:02d}-01"
    cursor.execute(
        "SELECT SUM(amount) AS total FROM receipts WHERE date LIKE ?",
        (f"{year:04d}-{month:02d}%",),
    )
    total = cursor.fetchone()["total"] or 0.0

    cursor.execute(
        "SELECT category, SUM(amount) AS sum FROM receipts WHERE date LIKE ? GROUP BY category",
        (f"{year:04d}-{month:02d}%",),
    )
    category_data = {row[0]: row[1] for row in cursor.fetchall()}
    conn.close()
    return {"total": total, "by_category": category_data}
