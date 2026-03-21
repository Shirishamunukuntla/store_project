import sqlite3

conn = sqlite3.connect("store.db")
cursor = conn.cursor()

# Customers
cursor.execute("""
CREATE TABLE IF NOT EXISTS customers (
    customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT
)
""")

# Products
cursor.execute("""
CREATE TABLE IF NOT EXISTS products (
    product_id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_name TEXT,
    price REAL,
    cost_price REAL
)
""")

# Sales
cursor.execute("""
CREATE TABLE IF NOT EXISTS sales (
    sale_id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER,
    product_id INTEGER,
    quantity INTEGER,
    sale_date TEXT
)
""")

# ✅ Always insert default products
cursor.execute("SELECT COUNT(*) FROM products")
count = cursor.fetchone()[0]
if count == 0:
 cursor.execute("INSERT INTO products (product_name, price, cost_price) VALUES ('Laptop', 55000, 50000)")
 cursor.execute("INSERT INTO products (product_name, price, cost_price) VALUES ('Mouse', 500, 300)")
 cursor.execute("INSERT INTO products (product_name, price, cost_price) VALUES ('Keyboard', 1500, 1000)")

conn.commit()
conn.close()