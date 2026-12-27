"""Conexión a SQLite y creación del esquema."""
import sqlite3

import click
from flask import current_app, g

SCHEMA = """
CREATE TABLE IF NOT EXISTS products (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT    NOT NULL,
    category    TEXT    NOT NULL DEFAULT 'General',
    quantity    INTEGER NOT NULL CHECK (quantity >= 0),
    min_stock   INTEGER NOT NULL DEFAULT 5 CHECK (min_stock >= 0),
    expiry_date TEXT,
    created_at  TEXT    NOT NULL DEFAULT (datetime('now'))
);
"""


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.executescript(SCHEMA)
    return g.db


def close_db(_e=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


@click.command("seed")
def seed_command():
    """Carga productos de ejemplo."""
    db = get_db()
    sample = [
        ("Ibuprofeno 400mg", "Medicamentos", 40, 10, "2027-03-15"),
        ("Alcohol en gel 250ml", "Higiene", 3, 8, "2028-01-01"),
        ("Amoxicilina 500mg", "Medicamentos", 12, 5, "2027-01-10"),
        ("Protector solar FPS50", "Dermocosmética", 6, 4, None),
        ("Vitamina C 1g", "Suplementos", 0, 5, "2026-12-30"),
    ]
    db.executemany(
        "INSERT INTO products (name, category, quantity, min_stock, expiry_date)"
        " VALUES (?, ?, ?, ?, ?)",
        sample,
    )
    db.commit()
    click.echo(f"Cargados {len(sample)} productos de ejemplo.")


def init_app(app):
    app.teardown_appcontext(close_db)
    app.cli.add_command(seed_command)
