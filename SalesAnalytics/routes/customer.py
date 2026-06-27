from flask import Blueprint, render_template, request, redirect, url_for, flash

from models.db import fetch_all, fetch_one, execute
from utils import login_required

customer_bp = Blueprint("customer", __name__, url_prefix="/customers")


@customer_bp.route("/")
@login_required
def index():
    search = request.args.get("q", "").strip()

    query = "SELECT * FROM customers WHERE 1=1"
    params = []
    if search:
        query += " AND (name LIKE %s OR email LIKE %s OR phone LIKE %s)"
        like = f"%{search}%"
        params.extend([like, like, like])
    query += " ORDER BY customer_id DESC"

    customers = fetch_all(query, params)
    return render_template("customers.html", customers=customers, search=search)


@customer_bp.route("/add", methods=["GET", "POST"])
@login_required
def add():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        phone = request.form.get("phone", "").strip()
        address = request.form.get("address", "").strip()

        if not name:
            flash("Customer name is required.", "danger")
        else:
            execute(
                "INSERT INTO customers (name, email, phone, address) VALUES (%s, %s, %s, %s)",
                (name, email, phone, address),
            )
            flash("Customer added successfully.", "success")
            return redirect(url_for("customer.index"))

    return render_template("customer_form.html", customer=None)


@customer_bp.route("/edit/<int:customer_id>", methods=["GET", "POST"])
@login_required
def edit(customer_id):
    customer = fetch_one("SELECT * FROM customers WHERE customer_id = %s", (customer_id,))
    if not customer:
        flash("Customer not found.", "danger")
        return redirect(url_for("customer.index"))

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        phone = request.form.get("phone", "").strip()
        address = request.form.get("address", "").strip()

        if not name:
            flash("Customer name is required.", "danger")
        else:
            execute(
                "UPDATE customers SET name=%s, email=%s, phone=%s, address=%s WHERE customer_id=%s",
                (name, email, phone, address, customer_id),
            )
            flash("Customer updated successfully.", "success")
            return redirect(url_for("customer.index"))

    return render_template("customer_form.html", customer=customer)


@customer_bp.route("/delete/<int:customer_id>", methods=["POST"])
@login_required
def delete(customer_id):
    try:
        execute("DELETE FROM customers WHERE customer_id = %s", (customer_id,))
        flash("Customer deleted successfully.", "success")
    except Exception:
        flash("Cannot delete this customer because they have existing sales records.", "danger")
    return redirect(url_for("customer.index"))
