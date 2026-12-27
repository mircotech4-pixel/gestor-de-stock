"""Rutas web y API REST."""
from datetime import date, timedelta

from flask import Blueprint, abort, current_app, jsonify, render_template, request

from .db import get_db

bp = Blueprint("stock", __name__)

FIELDS = ("name", "category", "quantity", "min_stock", "expiry_date")


def _status(row):
    """Devuelve el estado del producto: vencido, por_vencer, stock_bajo u ok."""
    today = date.today()
    if row["expiry_date"]:
        expiry = date.fromisoformat(row["expiry_date"])
        if expiry < today:
            return "vencido"
        if expiry <= today + timedelta(days=current_app.config["ALERT_DAYS"]):
            return "por_vencer"
    if row["quantity"] <= row["min_stock"]:
        return "stock_bajo"
    return "ok"


def _to_dict(row):
    data = dict(row)
    data["status"] = _status(row)
    return data


def _validate(payload, partial=False):
    """Valida los datos de un producto. Devuelve (datos_limpios, errores)."""
    errors, clean = {}, {}
    for field in FIELDS:
        if field not in payload:
            if not partial and field in ("name", "quantity"):
                errors[field] = "Campo obligatorio"
            continue
        value = payload[field]
        if field == "name":
            value = str(value).strip()
            if not value:
                errors[field] = "No puede estar vacío"
        elif field == "category":
            value = str(value).strip() or "General"
        elif field in ("quantity", "min_stock"):
            try:
                value = int(value)
                if value < 0:
                    raise ValueError
            except (TypeError, ValueError):
                errors[field] = "Debe ser un número entero mayor o igual a 0"
        elif field == "expiry_date":
            if value in (None, ""):
                value = None
            else:
                try:
                    date.fromisoformat(value)
                except (TypeError, ValueError):
                    errors[field] = "Formato de fecha inválido (AAAA-MM-DD)"
        clean[field] = value
    return clean, errors


def _get_or_404(product_id):
    row = get_db().execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
    if row is None:
        abort(404, description="Producto no encontrado")
    return row


@bp.errorhandler(404)
def not_found(e):
    return jsonify(error=e.description), 404


@bp.get("/")
def index():
    return render_template("index.html")


@bp.get("/api/products")
def list_products():
    q = request.args.get("q", "").strip()
    status = request.args.get("status")
    sql, params = "SELECT * FROM products", []
    if q:
        sql += " WHERE name LIKE ? OR category LIKE ?"
        params = [f"%{q}%", f"%{q}%"]
    sql += " ORDER BY name"
    products = [_to_dict(r) for r in get_db().execute(sql, params)]
    if status:
        products = [p for p in products if p["status"] == status]
    return jsonify(products)


@bp.get("/api/products/<int:product_id>")
def get_product(product_id):
    return jsonify(_to_dict(_get_or_404(product_id)))


@bp.post("/api/products")
def create_product():
    data, errors = _validate(request.get_json(silent=True) or {})
    if errors:
        return jsonify(errors=errors), 400
    cols = ", ".join(data)
    marks = ", ".join("?" for _ in data)
    db = get_db()
    cur = db.execute(f"INSERT INTO products ({cols}) VALUES ({marks})", list(data.values()))
    db.commit()
    return jsonify(_to_dict(_get_or_404(cur.lastrowid))), 201


@bp.put("/api/products/<int:product_id>")
def update_product(product_id):
    _get_or_404(product_id)
    data, errors = _validate(request.get_json(silent=True) or {}, partial=True)
    if errors:
        return jsonify(errors=errors), 400
    if data:
        sets = ", ".join(f"{k} = ?" for k in data)
        db = get_db()
        db.execute(f"UPDATE products SET {sets} WHERE id = ?", [*data.values(), product_id])
        db.commit()
    return jsonify(_to_dict(_get_or_404(product_id)))


@bp.delete("/api/products/<int:product_id>")
def delete_product(product_id):
    _get_or_404(product_id)
    db = get_db()
    db.execute("DELETE FROM products WHERE id = ?", (product_id,))
    db.commit()
    return "", 204


@bp.get("/api/summary")
def summary():
    products = [_to_dict(r) for r in get_db().execute("SELECT * FROM products")]
    counts = {"total": len(products), "vencido": 0, "por_vencer": 0, "stock_bajo": 0, "ok": 0}
    for p in products:
        counts[p["status"]] += 1
    return jsonify(counts)
