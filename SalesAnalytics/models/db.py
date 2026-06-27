"""
Lightweight MySQL connection helper.

A single connection is opened per request (stored on Flask's `g` object)
and closed automatically when the request ends. Keeping this in one place
means every route module talks to the database the same way.
"""
import mysql.connector
from flask import g, current_app


def get_db():
    if "db" not in g:
        g.db = mysql.connector.connect(
            host=current_app.config["MYSQL_HOST"],
            port=current_app.config["MYSQL_PORT"],
            user=current_app.config["MYSQL_USER"],
            password=current_app.config["MYSQL_PASSWORD"],
            database=current_app.config["MYSQL_DB"],
        )
    return g.db


def close_db(e=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def fetch_all(query, params=None):
    db = get_db()
    cur = db.cursor(dictionary=True)
    cur.execute(query, params or ())
    rows = cur.fetchall()
    cur.close()
    return rows


def fetch_one(query, params=None):
    db = get_db()
    cur = db.cursor(dictionary=True)
    cur.execute(query, params or ())
    row = cur.fetchone()
    cur.close()
    return row


def execute(query, params=None):
    """For INSERT / UPDATE / DELETE. Returns the last inserted row id."""
    db = get_db()
    cur = db.cursor()
    cur.execute(query, params or ())
    db.commit()
    last_id = cur.lastrowid
    cur.close()
    return last_id


def init_app(app):
    app.teardown_appcontext(close_db)
