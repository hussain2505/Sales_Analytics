from datetime import date

from flask import Blueprint, render_template, request, redirect, url_for, flash

from models.db import fetch_all, fetch_one, execute
from utils import login_required

sales_bp = Blueprint("sales", __name__, url_prefix="/sales")

PAYMENT_METHODS = ["Cash", "Card", "UPI", "Net Banking"]


@sales_bp.route("/")
@login_required
def index():
    date_from = request.args.get("date_from", "").strip()
    date_to = request.args.get("date_to", "").strip()
    customer_id = request.args.get("customer_id", "").strip()
    product_id = request.args.get("product_id", "").strip()
    payment_method = request.args.get("payment_method", "").strip()

    query = """
        SELECT s.*, c.name AS customer_name, p.product_name
        FROM sales s
        JOIN customers c ON s.customer_id = c.customer_id
        JOIN products p ON s.product_id = p.product_id
        WHERE 1=1
    """
    params = []
    if date_from:
        query += " AND s.sale_date >= %s"
        params.append(date_from)
    if date_to:
        query += " AND s.sale_date <= %s"
        params.append(date_to)
    if customer_id:
        query += " AND s.customer_id = %s"
        params.append(customer_id)
    if product_id:
        query += " AND s.product_id = %s"
        params.append(product_id)
    if payment_method:
        query += " AND s.payment_method = %s"
        params.append(payment_method)
    query += " ORDER BY s.sale_date DESC, s.sale_id DESC"

    sales = fetch_all(query, params)
    customers = fetch_all("SELECT customer_id, name FROM customers ORDER BY name")
    products = fetch_all("SELECT product_id, product_name FROM products ORDER BY product_name")

    filters = {
        "date_from": date_from,
        "date_to": date_to,
        "customer_id": customer_id,
        "product_id": product_id,
        "payment_method": payment_method,
    }
    return render_template(
        "sales.html",
        sales=sales,
        customers=customers,
        products=products,
        filters=filters,
        payment_methods=PAYMENT_METHODS,
    )


@sales_bp.route("/add", methods=["GET", "POST"])
@login_required
def add():
    customers = fetch_all("SELECT customer_id, name FROM customers ORDER BY name")
    products = fetch_all("SELECT product_id, product_name, price, stock FROM products ORDER BY product_name")

    if request.method == "POST":
        customer_id = request.form.get("customer_id")
        product_id = request.form.get("product_id")
        quantity_raw = request.form.get("quantity", "0")
        sale_date = request.form.get("sale_date") or date.today().isoformat()
        payment_method = request.form.get("payment_method", "Cash")

        product = fetch_one("SELECT * FROM products WHERE product_id = %s", (product_id,)) if product_id else None

        errors = []
        if not customer_id:
            errors.append("Please select a customer.")
        if not product:
            errors.append("Please select a valid product.")

        quantity = 0
        try:
            quantity = int(quantity_raw)
            if quantity <= 0:
                errors.append("Quantity must be greater than zero.")
        except ValueError:
            errors.append("Quantity must be a valid whole number.")

        if product and quantity > 0 and quantity > product["stock"]:
            errors.append(f'Only {product["stock"]} unit(s) of "{product["product_name"]}" are in stock.')

        if errors:
            for err in errors:
                flash(err, "danger")
        else:
            price = float(product["price"])
            total = round(price * quantity, 2)
            execute(
                """INSERT INTO sales (customer_id, product_id, quantity, price, total, sale_date, payment_method)
                   VALUES (%s, %s, %s, %s, %s, %s, %s)""",
                (customer_id, product_id, quantity, price, total, sale_date, payment_method),
            )
            execute(
                "UPDATE products SET stock = stock - %s WHERE product_id = %s",
                (quantity, product_id),
            )
            flash(f"Sale recorded successfully. Total: \u20b9{total:,.2f}", "success")
            return redirect(url_for("sales.index"))

    return render_template(
        "sale_form.html",
        customers=customers,
        products=products,
        today=date.today().isoformat(),
        payment_methods=PAYMENT_METHODS,
    )


@sales_bp.route("/delete/<int:sale_id>", methods=["POST"])
@login_required
def delete(sale_id):
    sale = fetch_one("SELECT * FROM sales WHERE sale_id = %s", (sale_id,))
    if sale:
        execute(
            "UPDATE products SET stock = stock + %s WHERE product_id = %s",
            (sale["quantity"], sale["product_id"]),
        )
        execute("DELETE FROM sales WHERE sale_id = %s", (sale_id,))
        flash("Sale deleted and stock restored.", "success")
    else:
        flash("Sale not found.", "danger")
    return redirect(url_for("sales.index"))
