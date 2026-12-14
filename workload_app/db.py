"""SQLite connection helpers and database bootstrap."""

import sqlite3

import click
from flask import current_app, g


def get_db() -> sqlite3.Connection:
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(_exception=None) -> None:
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db() -> None:
    db = get_db()
    with current_app.open_resource("schema.sql") as f:
        db.executescript(f.read().decode("utf-8"))
    count = db.execute("SELECT COUNT(*) FROM teacher").fetchone()[0]
    if count == 0:
        with current_app.open_resource("seed.sql") as f:
            db.executescript(f.read().decode("utf-8"))
    db.commit()


@click.command("init-db")
def init_db_command() -> None:
    """Create tables and load example data if the database is empty."""
    init_db()
    click.echo("Initialized the database.")


def init_app(app) -> None:
    app.teardown_appcontext(close_db)
    app.cli.add_command(init_db_command)
