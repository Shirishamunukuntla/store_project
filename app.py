from flask import Flask, render_template, request, redirect
from db import get_db_connection

app = Flask(__name__)


@app.route("/")
def home():
    return render_template("login.html")


@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")


@app.route("/add_sale", methods=["GET","POST"])
def add_sale():

    if request.method == "POST":

        customer_id = request.form["customer_id"]
        product_id = request.form["product_id"]
        quantity = request.form["quantity"]
        date = request.form["date"]

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(
        "INSERT INTO sales (customer_id, product_id, quantity, sale_date) VALUES (%s,%s,%s,%s)",
        (customer_id, product_id, quantity, date)
        )

        conn.commit()
        conn.close()

        return redirect("/dashboard")

    return render_template("add_sale.html")
@app.route("/profit_monthly")
def profit_monthly():

    conn = get_db_connection()
    cursor = conn.cursor()

    query = """
    SELECT MONTH(s.sale_date),
           SUM((p.price - p.cost_price) * s.quantity)
    FROM sales s
    JOIN products p ON s.product_id = p.product_id
    GROUP BY MONTH(s.sale_date)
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
if __name__ == "__main__":
    app.run(debug=True)