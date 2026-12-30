from datetime import datetime, timedelta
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


def _normalize_promo(promo_enabled, promo_quantity, promo_price):
    promo_enabled = 1 if promo_enabled else 0
    promo_quantity = float(promo_quantity or 0)
    promo_price = float(promo_price or 0)
    if promo_quantity < 0:
        raise ValueError("La cantidad de promoción no puede ser negativa.")
    if promo_price < 0:
        raise ValueError("El precio de promoción no puede ser negativo.")
    if promo_enabled:
        if promo_quantity <= 0:
            raise ValueError("La cantidad de promoción debe ser mayor a 0.")
        if promo_price <= 0:
            raise ValueError("El precio de promoción debe ser mayor a 0.")
    else:
        # keep values as-is or normalize; keep simple
        pass
    return promo_enabled, promo_quantity, promo_price


def add_product(name, purchase_price, profit_percent, unit, promo_enabled=False, promo_quantity=0, promo_price=0):
    name = (name or "").strip()
    if not name:
        raise ValueError("El nombre del producto es obligatorio.")
    if unit not in ("kg", "unidad"):
        raise ValueError("La unidad debe ser 'kg' o 'unidad'.")
    sale_price = compute_sale_price(purchase_price, profit_percent)
    promo_enabled, promo_quantity, promo_price = _normalize_promo(promo_enabled, promo_quantity, promo_price)
    conn = get_connection()
    try:
        conn.execute(
            """
            INSERT INTO products (name, purchase_price, profit_percent, price, unit, promo_enabled, promo_quantity, promo_price)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (name, float(purchase_price), float(profit_percent), sale_price, unit, promo_enabled, promo_quantity, promo_price),
        )
        conn.commit()
    finally:
        conn.close()


def update_product(product_id, name, purchase_price, profit_percent, unit, promo_enabled=False, promo_quantity=0, promo_price=0):
    name = (name or "").strip()
    if not name:
        raise ValueError("El nombre del producto es obligatorio.")
    if unit not in ("kg", "unidad"):
        raise ValueError("La unidad debe ser 'kg' o 'unidad'.")
    sale_price = compute_sale_price(purchase_price, profit_percent)
    promo_enabled, promo_quantity, promo_price = _normalize_promo(promo_enabled, promo_quantity, promo_price)
    conn = get_connection()
    try:
        conn.execute(
            """
            UPDATE products
            SET name = ?, purchase_price = ?, profit_percent = ?, price = ?, unit = ?,
                promo_enabled = ?, promo_quantity = ?, promo_price = ?
            WHERE id = ?
            """,
            (name, float(purchase_price), float(profit_percent), sale_price, unit,
             promo_enabled, promo_quantity, promo_price, product_id),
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


# --- Reports ---

def list_closed_cash_sessions(date_from=None, date_to=None, today=None):
    """
    Returns closed cash sessions with summary fields.
    If date_from and date_to are not provided, defaults to last 30 days.
    Dates are 'YYYY-MM-DD' strings and filter by closed_at date.
    """
    if today is None:
        today_dt = datetime.now().date()
    else:
        today_dt = datetime.strptime(str(today), "%Y-%m-%d").date()

    df = (str(date_from).strip() if date_from else "")
    dt = (str(date_to).strip() if date_to else "")

    if not df and not dt:
        dt_obj = today_dt
        df_obj = today_dt - timedelta(days=30)
        df = df_obj.strftime("%Y-%m-%d")
        dt = dt_obj.strftime("%Y-%m-%d")

    # if only one bound provided, use it as both? better require/handle simply
    if df and not dt:
        dt = df
    if dt and not df:
        df = dt

    # validate format
    try:
        datetime.strptime(df, "%Y-%m-%d")
        datetime.strptime(dt, "%Y-%m-%d")
    except Exception:
        raise ValueError("Las fechas deben tener formato YYYY-MM-DD.")

    conn = get_connection()
    rows = conn.execute(
        """
        SELECT * FROM cash_sessions
        WHERE status = 'closed'
          AND date(closed_at) >= date(?)
          AND date(closed_at) <= date(?)
        ORDER BY closed_at DESC, id DESC
        """,
        (df, dt),
    ).fetchall()
    conn.close()

    result = []
    for s in rows:
        summary = get_cash_summary(s["id"])
        counted = summary.get("closing_counted")
        expected = summary.get("expected")
        diff = (float(counted) - float(expected)) if counted is not None else None
        result.append({
            "id": s["id"],
            "opened_at": s["opened_at"],
            "closed_at": s["closed_at"],
            "opening_amount": float(s["opening_amount"]),
            "sales_total": summary["sales_total"],
            "income_total": summary["income_total"],
            "expense_total": summary["expense_total"],
            "expected": expected,
            "closing_counted": counted,
            "difference": diff,
        })
    return result


def get_top_selling_products(limit=10):
    try:
        limit = int(limit)
    except Exception:
        raise ValueError("La cantidad de productos a mostrar debe ser un número entero.")
    if limit <= 0:
        raise ValueError("La cantidad de productos a mostrar debe ser mayor a 0.")
    conn = get_connection()
    rows = conn.execute(
        """
        SELECT
            product_name,
            unit,
            SUM(quantity) AS total_quantity,
            SUM(subtotal) AS total_amount
        FROM sale_items
        GROUP BY product_name, unit
        ORDER BY total_quantity DESC, total_amount DESC, product_name ASC
        LIMIT ?
        """,
        (limit,),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]
