import os

if not os.path.exists("store.db"):
    from init_db import *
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
    total_quantity = cursor.fetchone()[0]

    conn.close()

    is_admin = False
    if "admin" in session:
        is_admin = True

    return render_template("dashboard.html",
                           total_sales=total_sales,
                           total_quantity=total_quantity,
                           is_admin=is_admin)
@app.route("/admin_login", methods=["GET", "POST"])
def admin_login():

    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        if username == "shirisha@54" and password == "5456":
            session["admin"] = True
            return redirect("/dashboard")
        else:
            return render_template("admin_login.html", error="Invalid login")

    return render_template("admin_login.html")
# add sales--------
@app.route("/add_sale", methods=["GET", "POST"])
def add_sale():

    # 🔥 Add Sale
    if request.method == "POST":
        customer_name = request.form["name"]
        product_name = request.form["product_name"]
        quantity = request.form["quantity"]
        date = request.form["date"]

        conn = get_db_connection()
        cursor = conn.cursor()

        # ✅ Customer
        cursor.execute("SELECT customer_id FROM customers WHERE name=?", (customer_name,))
        customer = cursor.fetchone()

        if customer:
            customer_id = customer["customer_id"]
        else:
            cursor.execute("INSERT INTO customers (name) VALUES (?)", (customer_name,))
            conn.commit()
            customer_id = cursor.lastrowid

        # ✅ Product
        cursor.execute("SELECT product_id FROM products WHERE product_name=?", (product_name,))
        product = cursor.fetchone()

        if not product:
            conn.close()
            return "Product not found"

        product_id = product["product_id"]

        # ✅ Insert Sale
        cursor.execute(
            "INSERT INTO sales (customer_id, product_id, quantity, sale_date) VALUES (?,?,?,?)",
            (customer_id, product_id, quantity, date)
        )

        conn.commit()
        conn.close()

        return redirect("/dashboard")

    # 📌 Load Products (IMPORTANT FOR DROPDOWN + PRICE)
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT product_name, price FROM products")  # ⭐ IMPORTANT
    products = cursor.fetchall()

    conn.close()

    return render_template("add_sale.html", products=products)

@app.route("/add_product", methods=["GET", "POST"])
def add_product():

    # 🔐 Only admin can access
    if "admin" not in session:
        return redirect("/")

    if request.method == "POST":
        product_name = request.form["product_name"]
        price = request.form["price"]
        cost_price = request.form["cost_price"]

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO products (product_name, price, cost_price) VALUES (?,?,?)",
            (product_name, price, cost_price)
        )

        conn.commit()
        conn.close()

        return redirect("/dashboard")

    return render_template("add_product.html")
@app.route("/admin_logout")
def admin_logout():
    session.pop("admin", None)
    return redirect("/dashboard")


# ---------------- PROFIT MONTHLY ----------------
@app.route("/profit_monthly")
def profit_monthly():

    conn = get_db_connection()
    cursor = conn.cursor()

    query = """
    SELECT strftime('%m',s.sale_date) as month,
           SUM((p.price - p.cost_price) * s.quantity)
    FROM sales s
    JOIN products p ON s.product_id = p.product_id
    GROUP BY MONTH
    """

    cursor.execute(query)
    result = cursor.fetchall()

    months = []
    profits = []

    for row in result:
        months.append(row[0])
        profits.append(float(row[1]))

    conn.close()

    return render_template("profit_monthly.html", months=months, profits=profits)


# ---------------- PROFIT BY PRODUCT ----------------
@app.route("/profit_product")
def profit_product():

    conn = get_db_connection()
    cursor = conn.cursor()

    query = """
    SELECT p.product_name,
           SUM((p.price - p.cost_price) * s.quantity)
    FROM sales s
    JOIN products p ON s.product_id = p.product_id
    GROUP BY p.product_name
    """

    cursor.execute(query)
    result = cursor.fetchall()

    products = []
    profits = []

    for row in result:
        products.append(row[0])
        profits.append(float(row[1]))

    conn.close()

    return render_template("profit_product.html", products=products, profits=profits)
@app.route("/view_products")
def view_products():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM products")
    products = cursor.fetchall()

    conn.close()

    return render_template("view_products.html", products=products)

# ---------------- RUN APP ----------------
if __name__ == "__main__":
    app.run(debug=True)