from datetime import date, timedelta

from flask import Blueprint, render_template, current_app

from models.db import fetch_one, fetch_all
from utils import login_required

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/")
@dashboard_bp.route("/dashboard")
@login_required
def index():
    today = date.today()
    week_start = today - timedelta(days=today.weekday())
    month_start = today.replace(day=1)

    total_sales = fetch_one("SELECT COALESCE(SUM(total), 0) AS value FROM sales")["value"]
    today_sales = fetch_one(
        "SELECT COALESCE(SUM(total), 0) AS value FROM sales WHERE sale_date = %s", (today,)
    )["value"]
    weekly_sales = fetch_one(
        "SELECT COALESCE(SUM(total), 0) AS value FROM sales WHERE sale_date >= %s", (week_start,)
    )["value"]
    monthly_sales = fetch_one(
        "SELECT COALESCE(SUM(total), 0) AS value FROM sales WHERE sale_date >= %s", (month_start,)
    )["value"]

    total_customers = fetch_one("SELECT COUNT(*) AS value FROM customers")["value"]
    total_products = fetch_one("SELECT COUNT(*) AS value FROM products")["value"]
    total_orders = fetch_one("SELECT COUNT(*) AS value FROM sales")["value"]

    recent_sales = fetch_all(
        """
        SELECT s.sale_id, c.name AS customer_name, p.product_name, s.quantity,
               s.total, s.sale_date, s.payment_method
        FROM sales s
        JOIN customers c ON s.customer_id = c.customer_id
        JOIN products p ON s.product_id = p.product_id
        ORDER BY s.sale_date DESC, s.sale_id DESC
        LIMIT 5
        """
    )

    threshold = current_app.config.get("LOW_STOCK_THRESHOLD", 10)
    low_stock = fetch_all(
        "SELECT * FROM products WHERE stock <= %s ORDER BY stock ASC", (threshold,)
    )

    stats = {
        "total_sales": total_sales,
        "today_sales": today_sales,
        "weekly_sales": weekly_sales,
        "monthly_sales": monthly_sales,
        "total_customers": total_customers,
        "total_products": total_products,
        "total_orders": total_orders,
    }
    return render_template(
        "dashboard.html", stats=stats, recent_sales=recent_sales, low_stock=low_stock
    )
