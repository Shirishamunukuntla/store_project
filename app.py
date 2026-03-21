import init_db   # 🔥 IMPORTANT (auto create DB)

from flask import Flask, render_template, request, redirect, session
from db import get_db_connection

app = Flask(__name__)
app.secret_key = "secret123"

# ---------------- HOME ----------------
@app.route("/")
def home():
    return render_template("login.html")

# ---------------- DASHBOARD ----------------
@app.route("/dashboard")
def dashboard():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM sales")
    total_sales = cursor.fetchone()[0]

    cursor.execute("SELECT SUM(quantity) FROM sales")
    total_quantity = cursor.fetchone()[0] or 0

    conn.close()

    return render_template("dashboard.html",
                           total_sales=total_sales,
                           total_quantity=total_quantity)

# ---------------- ADMIN LOGIN ----------------
@app.route("/admin_login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        if request.form["username"] == "shirisha@54" and request.form["password"] == "5456":
            session["admin"] = True
            return redirect("/dashboard")
        else:
            return render_template("admin_login.html", error="Invalid login")

    return render_template("admin_login.html")

# ---------------- ADD PRODUCT ----------------
@app.route("/add_product", methods=["GET", "POST"])
def add_product():
    if "admin" not in session:
        return redirect("/")

    if request.method == "POST":
        name = request.form["product_name"]
        price = request.form["price"]
        cost = request.form["cost_price"]

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO products (product_name, price, cost_price) VALUES (?,?,?)",
            (name, price, cost)
        )

        conn.commit()
        conn.close()

        return redirect("/dashboard")

    return render_template("add_product.html")

# ---------------- ADD SALE ----------------
@app.route("/add_sale", methods=["GET", "POST"])
def add_sale():

    if request.method == "POST":
        name = request.form["name"]
        product_name = request.form["product_name"]
        qty = request.form["quantity"]
        date = request.form["date"]

        conn = get_db_connection()
        cursor = conn.cursor()

        # Customer
        cursor.execute("SELECT customer_id FROM customers WHERE name=?", (name,))
        customer = cursor.fetchone()

        if customer:
            customer_id = customer["customer_id"]
        else:
            cursor.execute("INSERT INTO customers (name) VALUES (?)", (name,))
            conn.commit()
            customer_id = cursor.lastrowid

        # Product
        cursor.execute("SELECT product_id FROM products WHERE product_name=?", (product_name,))
        product = cursor.fetchone()

        if not product:
            return "Product not found"

        product_id = product["product_id"]

        # Insert sale
        cursor.execute(
            "INSERT INTO sales (customer_id, product_id, quantity, sale_date) VALUES (?,?,?,?)",
            (customer_id, product_id, qty, date)
        )

        conn.commit()
        conn.close()

        return redirect("/dashboard")

    # Load products
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT product_name, price FROM products")
    products = cursor.fetchall()

    conn.close()

    return render_template("add_sale.html", products=products)

# ---------------- VIEW PRODUCTS ----------------
@app.route("/view_products")
def view_products():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM products")
    products = cursor.fetchall()

    conn.close()

    return render_template("view_products.html", products=products)

# ---------------- PROFIT MONTHLY ----------------
@app.route("/profit_monthly")
def profit_monthly():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT strftime('%m', sale_date),
           SUM((p.price - p.cost_price) * s.quantity)
    FROM sales s
    JOIN products p ON s.product_id = p.product_id
    GROUP BY strftime('%m', sale_date)
    """)

    data = cursor.fetchall()

    months = [row[0] for row in data]
    profits = [float(row[1]) for row in data]

    return render_template("profit_monthly.html", months=months, profits=profits)

# ---------------- PROFIT PRODUCT ----------------
@app.route("/profit_product")
def profit_product():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT p.product_name,
           SUM((p.price - p.cost_price) * s.quantity)
    FROM sales s
    JOIN products p ON s.product_id = p.product_id
    GROUP BY p.product_name
    """)

    data = cursor.fetchall()

    products = [row[0] for row in data]
    profits = [float(row[1]) for row in data]

    return render_template("profit_product.html", products=products, profits=profits)

# ---------------- RUN ----------------
if __name__ == "__main__":
    app.run(debug=True)