from flask import Flask

from config import Config
from models import db

from routes.auth import auth_bp
from routes.customer import customer_bp
from routes.product import product_bp
from routes.sales import sales_bp
from routes.dashboard import dashboard_bp


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)

    app.register_blueprint(dashboard_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(customer_bp)
    app.register_blueprint(product_bp)
    app.register_blueprint(sales_bp)

    @app.template_filter("currency")
    def currency_filter(value):
        try:
            return f"\u20b9{float(value):,.2f}"
        except (TypeError, ValueError):
            return value

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
