from flask import Blueprint, render_template, request, redirect, url_for, flash

from models.db import fetch_all, fetch_one, execute
from utils import login_required

product_bp = Blueprint("product", __name__, url_prefix="/products")


@product_bp.route("/")
@login_required
def index():
    search = request.args.get("q", "").strip()
    category = request.args.get("category", "").strip()

    query = "SELECT * FROM products WHERE 1=1"
    params = []
    if search:
        query += " AND (product_name LIKE %s OR category LIKE %s)"
        like = f"%{search}%"
        params.extend([like, like])
    if category:
        query += " AND category = %s"
        params.append(category)
    query += " ORDER BY product_id DESC"

    products = fetch_all(query, params)
    categories = fetch_all(
        "SELECT DISTINCT category FROM products WHERE category IS NOT NULL AND category != '' ORDER BY category"
    )
    return render_template(
        "products.html",
        products=products,
        categories=categories,
        search=search,
        selected_category=category,
    )


@product_bp.route("/add", methods=["GET", "POST"])
@login_required
def add():
    if request.method == "POST":
        name = request.form.get("product_name", "").strip()
        category = request.form.get("category", "").strip()
        price_raw = request.form.get("price", "0")
        stock_raw = request.form.get("stock", "0")

        if not name:
            flash("Product name is required.", "danger")
        else:
            try:
                price = float(price_raw)
                stock = int(stock_raw)
                execute(
                    "INSERT INTO products (product_name, category, price, stock) VALUES (%s, %s, %s, %s)",
                    (name, category, price, stock),
                )
                flash("Product added successfully.", "success")
                return redirect(url_for("product.index"))
            except ValueError:
                flash("Price and stock must be valid numbers.", "danger")

    return render_template("product_form.html", product=None)


@product_bp.route("/edit/<int:product_id>", methods=["GET", "POST"])
@login_required
def edit(product_id):
    product = fetch_one("SELECT * FROM products WHERE product_id = %s", (product_id,))
    if not product:
        flash("Product not found.", "danger")
        return redirect(url_for("product.index"))

    if request.method == "POST":
        name = request.form.get("product_name", "").strip()
        category = request.form.get("category", "").strip()
        price_raw = request.form.get("price", "0")
        stock_raw = request.form.get("stock", "0")

        if not name:
            flash("Product name is required.", "danger")
        else:
            try:
                price = float(price_raw)
                stock = int(stock_raw)
                execute(
                    "UPDATE products SET product_name=%s, category=%s, price=%s, stock=%s WHERE product_id=%s",
                    (name, category, price, stock, product_id),
                )
                flash("Product updated successfully.", "success")
                return redirect(url_for("product.index"))
            except ValueError:
                flash("Price and stock must be valid numbers.", "danger")

    return render_template("product_form.html", product=product)


@product_bp.route("/delete/<int:product_id>", methods=["POST"])
@login_required
def delete(product_id):
    try:
        execute("DELETE FROM products WHERE product_id = %s", (product_id,))
        flash("Product deleted successfully.", "success")
    except Exception:
        flash("Cannot delete this product because it has existing sales records.", "danger")
    return redirect(url_for("product.index"))
