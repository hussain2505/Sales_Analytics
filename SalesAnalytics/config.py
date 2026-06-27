import os


class Config:
    """
    App configuration. Values can be overridden with environment variables,
    but sane defaults are provided for a typical local XAMPP/MySQL setup.
    """

    SECRET_KEY = os.environ.get("SECRET_KEY", "sapms-sales-analytics-dev-secret-key")

    # MySQL / XAMPP connection settings
    MYSQL_HOST = os.environ.get("MYSQL_HOST", "localhost")
    MYSQL_PORT = int(os.environ.get("MYSQL_PORT", 3306))
    MYSQL_USER = os.environ.get("MYSQL_USER", "root")
    MYSQL_PASSWORD = os.environ.get("MYSQL_PASSWORD", "YourPassword123!")
    MYSQL_DB = os.environ.get("MYSQL_DB", "sales_analytics")

    # Misc
    LOW_STOCK_THRESHOLD = int(os.environ.get("LOW_STOCK_THRESHOLD", 10))
