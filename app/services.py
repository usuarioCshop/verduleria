from datetime import datetime
from app.db import get_connection


def now_str():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def compute_sale_price(purchase_price, profit_percent):
    purchase_price = float(purchase_price)
    profit_percent = float(profit_percent)
    if purchase_price < 0:
        raise ValueError("El precio de compra no puede ser negativo.")
    if profit_percent < 0:
        raise ValueError("El porcentaje de ganancia no puede ser negativo.")
    return round(purchase_price * (1 + profit_percent / 100), 2)


def calculate_change(total, paid):
    total = float(total)
    paid = float(paid)
    if paid < 0:
        raise ValueError("El monto pagado no puede ser negativo.")
    if paid < total:
        raise ValueError("El monto pagado no alcanza para cubrir el total.")
    return round(paid - total, 2)


# --- Products ---

def list_products():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM products ORDER BY name").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def add_product(name, purchase_price, profit_percent, unit):
    name = (name or "").strip()
    if not name:
        raise ValueError("El nombre del producto es obligatorio.")
    if unit not in ("kg", "unidad"):
        raise ValueError("La unidad debe ser 'kg' o 'unidad'.")
    sale_price = compute_sale_price(purchase_price, profit_percent)
    conn = get_connection()
    try:
        conn.execute(
            """
            INSERT INTO products (name, purchase_price, profit_percent, price, unit)
            VALUES (?, ?, ?, ?, ?)
            """,
            (name, float(purchase_price), float(profit_percent), sale_price, unit),
        )
        conn.commit()
    finally:
        conn.close()


def update_product(product_id, name, purchase_price, profit_percent, unit):
    name = (name or "").strip()
    if not name:
        raise ValueError("El nombre del producto es obligatorio.")
    if unit not in ("kg", "unidad"):
        raise ValueError("La unidad debe ser 'kg' o 'unidad'.")
    sale_price = compute_sale_price(purchase_price, profit_percent)
    conn = get_connection()
    try:
        conn.execute(
            """
            UPDATE products
            SET name = ?, purchase_price = ?, profit_percent = ?, price = ?, unit = ?
            WHERE id = ?
            """,
            (name, float(purchase_price), float(profit_percent), sale_price, unit, product_id),
        )
        conn.commit()
    finally:
        conn.close()


def delete_product(product_id):
    conn = get_connection()
    try:
        conn.execute("DELETE FROM products WHERE id = ?", (product_id,))
        conn.commit()
    finally:
        conn.close()


# --- Cash sessions ---

def get_open_session():
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM cash_sessions WHERE status = 'open' ORDER BY id DESC LIMIT 1"
    ).fetchone()
    conn.close()
    return dict(row) if row else None


def open_cash_session(opening_amount):
    opening_amount = float(opening_amount)
    if opening_amount < 0:
        raise ValueError("El monto inicial no puede ser negativo.")
    if get_open_session():
        raise ValueError("Ya hay una caja abierta.")
    conn = get_connection()
    try:
        cur = conn.execute(
            "INSERT INTO cash_sessions (opened_at, opening_amount, status) VALUES (?, ?, 'open')",
            (now_str(), opening_amount),
        )
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()


def add_cash_movement(session_id, movement_type, amount, description, sale_id=None):
    if movement_type not in ("sale", "income", "expense"):
        raise ValueError("Tipo de movimiento inválido.")
    amount = float(amount)
    if amount <= 0:
        raise ValueError("El monto debe ser mayor a 0.")
    description = (description or "").strip() or movement_type
    conn = get_connection()
    try:
        conn.execute(
            """
            INSERT INTO cash_movements (session_id, created_at, type, amount, description, sale_id)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (session_id, now_str(), movement_type, amount, description, sale_id),
        )
        conn.commit()
    finally:
        conn.close()


def list_cash_movements(session_id):
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM cash_movements WHERE session_id = ? ORDER BY id DESC",
        (session_id,),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_cash_summary(session_id):
    conn = get_connection()
    session = conn.execute(
        "SELECT * FROM cash_sessions WHERE id = ?", (session_id,)
    ).fetchone()
    if not session:
        conn.close()
        raise ValueError("Sesión de caja no encontrada.")
    rows = conn.execute(
        """
        SELECT type, COALESCE(SUM(amount), 0) as total
        FROM cash_movements WHERE session_id = ?
        GROUP BY type
        """,
        (session_id,),
    ).fetchall()
    conn.close()
    totals = {r["type"]: float(r["total"]) for r in rows}
    sales_total = totals.get("sale", 0.0)
    income_total = totals.get("income", 0.0)
    expense_total = totals.get("expense", 0.0)
    opening = float(session["opening_amount"])
    expected = opening + sales_total + income_total - expense_total
    return {
        "opening_amount": opening,
        "sales_total": sales_total,
        "income_total": income_total,
        "expense_total": expense_total,
        "expected": expected,
        "status": session["status"],
        "closing_counted": session["closing_counted"],
        "opened_at": session["opened_at"],
        "closed_at": session["closed_at"],
    }


def close_cash_session(session_id, counted_amount):
    counted_amount = float(counted_amount)
    if counted_amount < 0:
        raise ValueError("El monto contado no puede ser negativo.")
    conn = get_connection()
    try:
        session = conn.execute(
            "SELECT * FROM cash_sessions WHERE id = ?", (session_id,)
        ).fetchone()
        if not session:
            raise ValueError("Sesión de caja no encontrada.")
        if session["status"] != "open":
            raise ValueError("La caja ya está cerrada.")
        conn.execute(
            "UPDATE cash_sessions SET closed_at = ?, closing_counted = ?, status = 'closed' WHERE id = ?",
            (now_str(), counted_amount, session_id),
        )
        conn.commit()
    finally:
        conn.close()
    return get_cash_summary(session_id)


# --- Sales ---

def create_sale(session_id, items):
    """
    items: list of dicts with keys: product_name, unit, quantity, unit_price
    Returns dict with sale data and items.
    """
    if not items:
        raise ValueError("La venta debe tener al menos un producto.")
    cleaned = []
    total = 0.0
    for it in items:
        name = (it.get("product_name") or "").strip()
        unit = it.get("unit")
        qty = float(it.get("quantity", 0))
        price = float(it.get("unit_price", 0))
        if not name:
            raise ValueError("Producto inválido en la venta.")
        if unit not in ("kg", "unidad"):
            raise ValueError("Unidad inválida en la venta.")
        if qty <= 0:
            raise ValueError(f"La cantidad de '{name}' debe ser mayor a 0.")
        if price < 0:
            raise ValueError(f"El precio de '{name}' no puede ser negativo.")
        subtotal = round(qty * price, 2)
        total += subtotal
        cleaned.append(
            {
                "product_name": name,
                "unit": unit,
                "quantity": qty,
                "unit_price": price,
                "subtotal": subtotal,
            }
        )
    total = round(total, 2)
    created_at = now_str()
    conn = get_connection()
    try:
        cur = conn.execute(
            "INSERT INTO sales (session_id, created_at, total) VALUES (?, ?, ?)",
            (session_id, created_at, total),
        )
        sale_id = cur.lastrowid
        for it in cleaned:
            conn.execute(
                """
                INSERT INTO sale_items (sale_id, product_name, unit, quantity, unit_price, subtotal)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    sale_id,
                    it["product_name"],
                    it["unit"],
                    it["quantity"],
                    it["unit_price"],
                    it["subtotal"],
                ),
            )
        if session_id is not None:
            conn.execute(
                """
                INSERT INTO cash_movements (session_id, created_at, type, amount, description, sale_id)
                VALUES (?, ?, 'sale', ?, ?, ?)
                """,
                (session_id, created_at, total, f"Venta #{sale_id}", sale_id),
            )
        conn.commit()
    finally:
        conn.close()
    return {"id": sale_id, "created_at": created_at, "total": total, "items": cleaned}


def get_sale(sale_id):
    conn = get_connection()
    sale = conn.execute("SELECT * FROM sales WHERE id = ?", (sale_id,)).fetchone()
    if not sale:
        conn.close()
        return None
    items = conn.execute(
        "SELECT * FROM sale_items WHERE sale_id = ? ORDER BY id", (sale_id,)
    ).fetchall()
    conn.close()
    return {"sale": dict(sale), "items": [dict(i) for i in items]}
