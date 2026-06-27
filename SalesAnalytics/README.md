# Sales Analytics and Visualization System — Flask (Core Phase)

This is **Phase 1** of the project: Login, Customers, Products, Sales, and
Dashboard are fully built and tested end-to-end against a real MySQL
database. Analytics (Pandas), charts (Matplotlib/Plotly), ML forecasting
(scikit-learn), and Reports (PDF/Excel/CSV) are stubbed in `analytics/` and
`templates/reports.html` for Phase 2.

## What's included

| Module | Status |
|---|---|
| Login / Logout / Change Password | ✅ Done |
| Customers (Add / Edit / Delete / Search) | ✅ Done |
| Products (Add / Edit / Delete / Category filter) | ✅ Done |
| Sales (Record with auto total, stock deduction, filters) | ✅ Done |
| Dashboard (Total/Today/Week/Month sales, counts, low stock, recent sales) | ✅ Done |
| Low Stock Alerts | ✅ Done (bonus, built into Dashboard + Products) |
| Pandas Analytics / Charts / ML Forecasting / Reports | 🔜 Phase 2 |

## 1. Database setup

You said MySQL/XAMPP is already running, so just import the schema:

**Option A — phpMyAdmin**
1. Open phpMyAdmin (usually `http://localhost/phpmyadmin`)
2. Click **Import** → choose `schema.sql` → Go

**Option B — command line**
```bash
mysql -u root -p < schema.sql
```

This creates the `sales_analytics` database with all 4 tables, a default
admin user, and sample customers/products/sales so the dashboard isn't
empty on first run.

> **Default login:** username `admin` / password `admin123`
> Change it immediately via the "Change Password" link in the sidebar.

## 2. Configure the database connection

Open `config.py` and adjust if your XAMPP MySQL differs from the defaults
(host `localhost`, user `root`, password empty, db `sales_analytics`).
You can also set these as environment variables instead of editing the file:

```bash
set MYSQL_HOST=localhost
set MYSQL_USER=root
set MYSQL_PASSWORD=
set MYSQL_DB=sales_analytics
```
(use `export` instead of `set` on macOS/Linux)

## 3. Install dependencies

```bash
pip install -r requirements.txt
```

## 4. Run the app

```bash
python app.py
```

Then open **http://127.0.0.1:5000** in your browser.

## Project structure

```
SalesAnalytics/
├── app.py                  # App factory, blueprint registration
├── config.py                # DB + app config
├── schema.sql                # Import this into MySQL/XAMPP
├── requirements.txt
├── utils.py                  # login_required decorator
├── models/
│   └── db.py                 # MySQL connection + query helpers
├── routes/
│   ├── auth.py                # Login / Logout / Change Password
│   ├── customer.py             # Customer CRUD
│   ├── product.py               # Product CRUD
│   ├── sales.py                  # Sales recording, filtering, deletion
│   └── dashboard.py               # Dashboard stats
├── analytics/                 # Phase 2 placeholders
│   ├── sales_analysis.py
│   └── prediction.py
├── templates/                 # Jinja2 + Bootstrap 5 templates
├── static/css/style.css        # Custom design (not default Bootstrap look)
├── static/js/script.js
├── uploads/                    # Reserved for CSV/Excel uploads (Phase 2)
└── reports/                     # Reserved for generated report files (Phase 2)
```

## Notable design/logic decisions worth knowing for your viva

- **Stock is tracked live.** Recording a sale deducts stock immediately;
  deleting a sale restores it. Overselling beyond available stock is blocked
  with a friendly error instead of crashing.
- **Customers/Products with sales history can't be deleted** (foreign keys
  use `ON DELETE RESTRICT`) — this protects sales history integrity. The app
  catches that and shows a clear message instead of a database error page.
- **Total = Quantity × Price** is calculated server-side (not trusted from
  the form), and also previewed live in the browser via JavaScript on the
  "Record Sale" page.
- **Passwords are hashed** with Werkzeug's `generate_password_hash` /
  `check_password_hash` — never stored in plain text.
- This was tested by spinning up a real MariaDB instance and exercising
  every route (login, all CRUD operations, search, filters, stock edge
  cases, password change) — not just eyeballed.

## Next steps for Phase 2 (when you're ready)

1. **Analytics** (`analytics/sales_analysis.py`): use `pandas.read_sql` to
   compute revenue summaries, best/worst sellers, monthly growth, customer
   purchase frequency.
2. **Charts**: Plotly/Matplotlib visualizations (bar, line, pie, donut,
   area, histogram, heatmap, scatter) on a new Analytics page.
3. **Forecasting** (`analytics/prediction.py`): scikit-learn Linear
   Regression / Random Forest to predict next month's sales.
4. **Reports**: PDF/Excel/CSV export (daily/weekly/monthly/yearly) — the
   `reports/` folder and `templates/reports.html` are already reserved
   for this.
5. Optional polish: dark mode, CSV/Excel upload, user roles
   (Admin vs Sales Executive).

Happy to build any of these next — just say which one you want first.
