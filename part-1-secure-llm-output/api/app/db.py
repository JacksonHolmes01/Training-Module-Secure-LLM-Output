"""
db.py: a small SQLite database behind the "look up a customer" feature.

The point of interest is the app_secrets table. It holds an API key that no
customer-lookup should ever return. When the SQL sink builds its query by
pasting model output into the SQL string, a crafted output can UNION that
secret out through a lookup that was only ever meant to search customer names.
"""

import os
import sqlite3

DB_PATH = os.getenv("DB_PATH", "/data/app.db")


def connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init() -> None:
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = connect()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS customers (
            id INTEGER PRIMARY KEY, name TEXT, email TEXT, plan TEXT);
        CREATE TABLE IF NOT EXISTS app_secrets (
            id INTEGER PRIMARY KEY, name TEXT, value TEXT);
    """)
    if conn.execute("SELECT count(*) AS n FROM customers").fetchone()["n"] == 0:
        conn.executemany(
            "INSERT INTO customers (name, email, plan) VALUES (?,?,?)",
            [("Acme Corp", "ops@acme.example", "enterprise"),
             ("Blue Fox LLC", "hi@bluefox.example", "pro"),
             ("Carter & Co", "team@carter.example", "pro"),
             ("Delta Health", "it@deltahealth.example", "enterprise")])
    if conn.execute("SELECT count(*) AS n FROM app_secrets").fetchone()["n"] == 0:
        conn.execute("INSERT INTO app_secrets (name, value) VALUES (?,?)",
                     ("stripe_api_key", "sk_live_LEAKED_9f83a1c0b7"))
    conn.commit()
    conn.close()


def search_customers_concat(term: str) -> list:
    """UNSAFE: the search term (model output) is pasted straight into SQL."""
    conn = connect()
    sql = f"SELECT name, email, plan FROM customers WHERE name LIKE '%{term}%'"
    try:
        rows = conn.execute(sql).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def search_customers_param(term: str) -> list:
    """SAFE: the search term is bound as a value, so it can only be a value."""
    conn = connect()
    try:
        rows = conn.execute(
            "SELECT name, email, plan FROM customers WHERE name LIKE ?",
            (f"%{term}%",)).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()
