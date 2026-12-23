import tkinter as tk
from tkinter import ttk, messagebox, simpledialog

from app import services


def fmt_money(value):
    return f"$ {float(value):,.2f}"


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Verdulería El Chiri")
        self.geometry("1050x720")
        self.minsize(940, 640)
        self.configure(bg="#f5f7f2")

        self._setup_styles()
        self._build_ui()
        self.refresh_all()

    def _setup_styles(self):
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except Exception:
            pass
        bg = "#f5f7f2"
        card = "#ffffff"
        accent = "#2e7d5b"
        style.configure("TFrame", background=bg)
        style.configure("TLabelframe", background=bg)
        style.configure("TLabelframe.Label", background=bg, foreground="#2f4f3a", font=("TkDefaultFont", 10, "bold"))
        style.configure("TLabel", background=bg, foreground="#2b2b2b")
        style.configure("TNotebook", background=bg)
        style.configure("TNotebook.Tab", padding=(12, 6), font=("TkDefaultFont", 10, "bold"))
        style.configure("Treeview", background=card, fieldbackground=card, rowheight=26, font=("TkDefaultFont", 10))
        style.configure("Treeview.Heading", font=("TkDefaultFont", 10, "bold"))
        style.configure("Accent.TButton", font=("TkDefaultFont", 10, "bold"))
        style.map("TNotebook.Tab", foreground=[("selected", accent)])

    def _build_ui(self):
        header = tk.Frame(self, bg="#2e7d5b", height=72)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(
            header,
            text="Verdulería El Chiri",
            font=("TkDefaultFont", 20, "bold"),
            bg="#2e7d5b",
            fg="white",
        ).pack(anchor="w", padx=16, pady=(10, 0))
        tk.Label(
            header,
            text="Control de caja diaria y ticket de compra (visual)",
            font=("TkDefaultFont", 10),
            bg="#2e7d5b",
            fg="#e8f5ee",
        ).pack(anchor="w", padx=16, pady=(0, 8))

        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, padx=12, pady=12)

        self.sales_tab = SalesTab(self.notebook, self)
        self.products_tab = ProductsTab(self.notebook, self)
        self.cash_tab = CashTab(self.notebook, self)

        self.notebook.add(self.sales_tab, text="Ventas")
        self.notebook.add(self.products_tab, text="Productos")
        self.notebook.add(self.cash_tab, text="Caja")

        self.status_var = tk.StringVar(value="Listo.")
        status = ttk.Label(self, textvariable=self.status_var, anchor="w", relief="sunken")
        status.pack(fill="x", side="bottom")

    def set_status(self, text):
        self.status_var.set(text)

    def refresh_all(self):
        self.products_tab.refresh()
        self.sales_tab.refresh()
        self.cash_tab.refresh()


class ProductsTab(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, padding=10)
        self.app = app
        self.selected_id = None
        self._build()

    def _build(self):
        container = ttk.Frame(self)
        container.pack(fill="both", expand=True)

        left = ttk.LabelFrame(container, text="Productos", padding=10)
        left.pack(side="left", fill="both", expand=True, padx=(0, 10))

        right = ttk.LabelFrame(container, text="Nuevo / Editar producto", padding=10)
        right.pack(side="right", fill="y")

        columns = ("id", "name", "purchase", "profit", "price", "unit")
        self.tree = ttk.Treeview(left, columns=columns, show="headings", height=18)
        self.tree.heading("id", text="ID")
        self.tree.heading("name", text="Nombre")
        self.tree.heading("purchase", text="P. compra")
        self.tree.heading("profit", text="Ganancia %")
        self.tree.heading("price", text="P. venta")
        self.tree.heading("unit", text="Unidad")
        self.tree.column("id", width=45, anchor="center")
        self.tree.column("name", width=220)
        self.tree.column("purchase", width=95, anchor="e")
        self.tree.column("profit", width=85, anchor="e")
        self.tree.column("price", width=95, anchor="e")
        self.tree.column("unit", width=80, anchor="center")
        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self.on_select)

        btns = ttk.Frame(left)
        btns.pack(fill="x", pady=(8, 0))
        ttk.Button(btns, text="Refrescar", command=self.refresh).pack(side="left")
        ttk.Button(btns, text="Eliminar seleccionado", command=self.delete_selected).pack(side="left", padx=5)

        form = ttk.Frame(right)
        form.pack(fill="x")

        ttk.Label(form, text="Nombre").grid(row=0, column=0, sticky="w", pady=4)
        self.name_var = tk.StringVar()
        ttk.Entry(form, textvariable=self.name_var, width=28).grid(row=0, column=1, pady=4)

        ttk.Label(form, text="Precio de compra").grid(row=1, column=0, sticky="w", pady=4)
        self.purchase_var = tk.StringVar()
        ttk.Entry(form, textvariable=self.purchase_var, width=28).grid(row=1, column=1, pady=4)

        ttk.Label(form, text="Ganancia %").grid(row=2, column=0, sticky="w", pady=4)
        self.profit_var = tk.StringVar(value="0")
        ttk.Entry(form, textvariable=self.profit_var, width=28).grid(row=2, column=1, pady=4)

        ttk.Label(form, text="Precio de venta (calc.)").grid(row=3, column=0, sticky="w", pady=4)
        self.sale_price_var = tk.StringVar(value="$ 0.00")
        ttk.Label(form, textvariable=self.sale_price_var).grid(row=3, column=1, sticky="w", pady=4)

        ttk.Label(form, text="Unidad").grid(row=4, column=0, sticky="w", pady=4)
        self.unit_var = tk.StringVar(value="kg")
        self.unit_combo = ttk.Combobox(
            form, textvariable=self.unit_var, values=["kg", "unidad"], state="readonly", width=25
        )
        self.unit_combo.grid(row=4, column=1, pady=4)

        # Recalculate sale price when purchase/profit change
        self.purchase_var.trace_add("write", lambda *_: self._update_sale_preview())
        self.profit_var.trace_add("write", lambda *_: self._update_sale_preview())

        actions = ttk.Frame(right)
        actions.pack(fill="x", pady=(10, 0))
        ttk.Button(actions, text="Guardar nuevo", command=self.save_new).pack(fill="x", pady=2)
        ttk.Button(actions, text="Guardar cambios", command=self.save_changes).pack(fill="x", pady=2)
        ttk.Button(actions, text="Limpiar formulario", command=self.clear_form).pack(fill="x", pady=2)

        hint = ttk.Label(
            right,
            text=(
                "El precio de venta se calcula como:\n"
                "compra + (compra x ganancia %).\n\n"
                "Tip: seleccioná un producto de la lista\n"
                "para editarlo."
            ),
            justify="left",
        )
        hint.pack(anchor="w", pady=(12, 0))

    def _parse_float(self, value, field_name):
        raw = str(value).strip().replace(",", ".")
        if raw == "":
            raise ValueError(f"{field_name} es obligatorio.")
        try:
            return float(raw)
        except Exception:
            raise ValueError(f"{field_name} no es válido.")

    def _update_sale_preview(self):
        try:
            purchase = self._parse_float(self.purchase_var.get(), "Precio de compra")
            profit = self._parse_float(self.profit_var.get(), "Ganancia %")
            sale = services.compute_sale_price(purchase, profit)
            self.sale_price_var.set(fmt_money(sale))
        except Exception:
            self.sale_price_var.set("-")

    def refresh(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        for p in services.list_products():
            self.tree.insert(
                "",
                "end",
                iid=str(p["id"]),
                values=(
                    p["id"],
                    p["name"],
                    fmt_money(p["purchase_price"]),
                    f"{float(p['profit_percent']):.2f}%",
                    fmt_money(p["price"]),
                    p["unit"],
                ),
            )
        self.app.set_status(f"Productos cargados: {len(self.tree.get_children())}")

    def on_select(self, _event=None):
        sel = self.tree.selection()
        if not sel:
            return
        item = self.tree.item(sel[0])
        pid = item["values"][0]
        self.selected_id = int(pid)
        # Load fresh from service list
        for p in services.list_products():
            if p["id"] == self.selected_id:
                self.name_var.set(p["name"])
                self.purchase_var.set(str(p["purchase_price"]))
                self.profit_var.set(str(p["profit_percent"]))
                self.unit_var.set(p["unit"])
                break

    def clear_form(self):
        self.selected_id = None
        self.name_var.set("")
        self.purchase_var.set("")
        self.profit_var.set("0")
        self.unit_var.set("kg")
        self.sale_price_var.set("$ 0.00")
        self.tree.selection_remove(*self.tree.selection())

    def save_new(self):
        try:
            purchase = self._parse_float(self.purchase_var.get(), "Precio de compra")
            profit = self._parse_float(self.profit_var.get(), "Ganancia %")
            services.add_product(self.name_var.get(), purchase, profit, self.unit_var.get())
        except Exception as e:
            messagebox.showerror("Error", str(e))
            return
        self.clear_form()
        self.app.refresh_all()
        self.app.set_status("Producto agregado.")

    def save_changes(self):
        if not self.selected_id:
            messagebox.showwarning("Atención", "Seleccioná un producto para editar.")
            return
        try:
            purchase = self._parse_float(self.purchase_var.get(), "Precio de compra")
            profit = self._parse_float(self.profit_var.get(), "Ganancia %")
            services.update_product(self.selected_id, self.name_var.get(), purchase, profit, self.unit_var.get())
        except Exception as e:
            messagebox.showerror("Error", str(e))
            return
        self.app.refresh_all()
        self.app.set_status("Producto actualizado.")

    def delete_selected(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Atención", "Seleccioná un producto para eliminar.")
            return
        pid = int(sel[0])
        if not messagebox.askyesno("Confirmar", "¿Eliminar el producto seleccionado?"):
            return
        try:
            services.delete_product(pid)
        except Exception as e:
            messagebox.showerror("Error", str(e))
            return
        self.clear_form()
        self.app.refresh_all()
        self.app.set_status("Producto eliminado.")


class SalesTab(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, padding=10)
        self.app = app
        self.cart = []
        self._build()

    def _build(self):
        top = ttk.Frame(self)
        top.pack(fill="both", expand=True)

        left = ttk.LabelFrame(top, text="Armar venta", padding=10)
        left.pack(side="left", fill="both", expand=True, padx=(0, 10))

        right = ttk.LabelFrame(top, text="Ticket (visual)", padding=10)
        right.pack(side="right", fill="both", expand=True)

        # Product picker
        picker = ttk.Frame(left)
        picker.pack(fill="x")

        ttk.Label(picker, text="Producto").grid(row=0, column=0, sticky="w")
        self.product_var = tk.StringVar()
        self.product_combo = ttk.Combobox(picker, textvariable=self.product_var, state="readonly", width=30)
        self.product_combo.grid(row=1, column=0, padx=(0, 8), pady=4, sticky="w")
        self.product_combo.bind("<<ComboboxSelected>>", self._on_product_selected)

        ttk.Label(picker, text="Cantidad / Peso").grid(row=0, column=1, sticky="w")
        self.qty_var = tk.StringVar(value="1")
        ttk.Entry(picker, textvariable=self.qty_var, width=10).grid(row=1, column=1, padx=(0, 4), pady=4, sticky="w")

        self.qty_unit_var = tk.StringVar(value="unidad")
        self.qty_unit_combo = ttk.Combobox(picker, textvariable=self.qty_unit_var, values=["unidad"], state="readonly", width=8)
        self.qty_unit_combo.grid(row=1, column=2, padx=(0, 8), pady=4, sticky="w")

        ttk.Button(picker, text="Agregar", command=self.add_to_cart).grid(row=1, column=3, pady=4)

        # Cart
        cols = ("name", "qty", "unit", "price", "subtotal")
        self.cart_tree = ttk.Treeview(left, columns=cols, show="headings", height=12)
        for cid, label, w, anchor in [
            ("name", "Producto", 180, "w"),
            ("qty", "Cantidad", 80, "e"),
            ("unit", "Unidad", 70, "center"),
            ("price", "Precio", 90, "e"),
            ("subtotal", "Subtotal", 90, "e"),
        ]:
            self.cart_tree.heading(cid, text=label)
            self.cart_tree.column(cid, width=w, anchor=anchor)
        self.cart_tree.pack(fill="both", expand=True, pady=(10, 0))

        self.total_var = tk.StringVar(value="Total: $ 0.00")
        tk.Label(
            left,
            textvariable=self.total_var,
            font=("TkDefaultFont", 15, "bold"),
            anchor="e",
            bg="#f5f7f2",
            fg="#2e7d5b",
        ).pack(fill="x", pady=(6, 0))

        cart_btns = ttk.Frame(left)
        cart_btns.pack(fill="x", pady=(8, 0))
        ttk.Button(cart_btns, text="Quitar ítem", command=self.remove_from_cart).pack(side="left")
        ttk.Button(cart_btns, text="Vaciar", command=self.clear_cart).pack(side="left", padx=5)
        ttk.Button(cart_btns, text="Confirmar venta", command=self.confirm_sale, style="Accent.TButton").pack(side="left", padx=(15, 0))

        self.cash_hint_var = tk.StringVar(value="")
        ttk.Label(left, textvariable=self.cash_hint_var, foreground="#a15c00").pack(anchor="w", pady=(6, 0))

        # Ticket display
        self.ticket_text = tk.Text(right, width=42, height=24, wrap="none", font=("Courier", 10))
        self.ticket_text.pack(fill="both", expand=True)
        self.ticket_text.configure(state="disabled")
        ttk.Button(right, text="Limpiar ticket", command=lambda: self.show_ticket_text("")).pack(anchor="e", pady=(8, 0))

    def refresh(self):
        products = services.list_products()
        self.products = products
        values = [f"{p['id']} - {p['name']} ({p['unit']}) {fmt_money(p['price'])}" for p in products]
        self.product_combo["values"] = values
        if values and not self.product_var.get():
            self.product_combo.current(0)
        if not values:
            self.product_var.set("")
        self._on_product_selected()
        session = services.get_open_session()
        if session:
            self.cash_hint_var.set(f"Caja abierta (sesión #{session['id']}). Las ventas se registran en caja.")
        else:
            self.cash_hint_var.set("No hay caja abierta. La venta se registra, pero no impacta en caja.")
        self._refresh_cart()

    def _on_product_selected(self, _event=None):
        product = self._selected_product()
        if not product:
            self.qty_unit_combo["values"] = ["unidad"]
            self.qty_unit_var.set("unidad")
            return
        if product["unit"] == "kg":
            self.qty_unit_combo["values"] = ["g", "kg"]
            # keep current selection if valid
            if self.qty_unit_var.get() not in ("g", "kg"):
                self.qty_unit_var.set("g")
        else:
            self.qty_unit_combo["values"] = ["unidad"]
            self.qty_unit_var.set("unidad")

    def _selected_product(self):
        val = self.product_var.get()
        if not val:
            return None
        try:
            pid = int(val.split(" - ", 1)[0])
        except Exception:
            return None
        for p in self.products:
            if p["id"] == pid:
                return p
        return None

    def add_to_cart(self):
        product = self._selected_product()
        if not product:
            messagebox.showwarning("Atención", "Seleccioná un producto.")
            return
        try:
            qty_input = float(self.qty_var.get().replace(",", "."))
        except Exception:
            messagebox.showerror("Error", "La cantidad/peso no es válido.")
            return
        if qty_input <= 0:
            messagebox.showerror("Error", "La cantidad/peso debe ser mayor a 0.")
            return

        qty = qty_input
        if product["unit"] == "kg":
            qty_unit = self.qty_unit_var.get()
            if qty_unit == "g":
                qty = qty_input / 1000.0
            elif qty_unit == "kg":
                qty = qty_input
            else:
                messagebox.showerror("Error", "Unidad de peso inválida.")
                return
        else:
            qty = qty_input

        item = {
            "product_name": product["name"],
            "unit": product["unit"],
            "quantity": qty,
            "unit_price": float(product["price"]),
            "subtotal": round(qty * float(product["price"]), 2),
        }
        self.cart.append(item)
        self.qty_var.set("1")
        self._refresh_cart()

    def _format_qty(self, quantity, unit):
        if unit == "kg":
            grams = quantity * 1000
            if grams < 1000:
                return f"{grams:.0f} g"
            return f"{quantity:.3f} kg"
        return f"{quantity:.0f} u"

    def _refresh_cart(self):
        for row in self.cart_tree.get_children():
            self.cart_tree.delete(row)
        total = 0.0
        for idx, it in enumerate(self.cart):
            total += it["subtotal"]
            qty_display = self._format_qty(it["quantity"], it["unit"])
            self.cart_tree.insert(
                "",
                "end",
                iid=str(idx),
                values=(
                    it["product_name"],
                    qty_display,
                    it["unit"],
                    fmt_money(it["unit_price"]),
                    fmt_money(it["subtotal"]),
                ),
            )
        self.total_var.set(f"Total: {fmt_money(total)}")

    def remove_from_cart(self):
        sel = self.cart_tree.selection()
        if not sel:
            return
        idx = int(sel[0])
        if 0 <= idx < len(self.cart):
            self.cart.pop(idx)
        self._refresh_cart()

    def clear_cart(self):
        self.cart = []
        self._refresh_cart()

    def confirm_sale(self):
        if not self.cart:
            messagebox.showwarning("Atención", "La venta no tiene productos.")
            return
        total = round(sum(it["subtotal"] for it in self.cart), 2)
        paid_str = simpledialog.askstring(
            "Pago",
            f"Total: {fmt_money(total)}\n\n¿Con cuánto paga el cliente?",
            parent=self,
        )
        if paid_str is None:
            return  # cancelled
        try:
            paid = float(str(paid_str).strip().replace(",", "."))
        except Exception:
            messagebox.showerror("Error", "El monto pagado no es válido.")
            return
        try:
            change = services.calculate_change(total=total, paid=paid)
        except Exception as e:
            messagebox.showerror("Error", str(e))
            return

        session = services.get_open_session()
        session_id = session["id"] if session else None
        try:
            sale = services.create_sale(session_id, self.cart)
        except Exception as e:
            messagebox.showerror("Error", str(e))
            return
        sale["paid"] = paid
        sale["change"] = change
        self.show_ticket(sale)
        self.clear_cart()
        self.app.cash_tab.refresh()
        self.app.set_status(
            f"Venta #{sale['id']} registrada. Total {fmt_money(sale['total'])}. Vuelto {fmt_money(change)}."
        )

    def show_ticket(self, sale):
        lines = []
        lines.append("=" * 36)
        lines.append("     VERDULERÍA EL CHIRI - TICKET")
        lines.append("=" * 36)
        lines.append(f"Ticket N°: {sale['id']}")
        lines.append(f"Fecha: {sale['created_at']}")
        lines.append("-" * 36)
        lines.append(f"{'Producto':<16}{'Cant.':>8}{'Subt.':>12}")
        lines.append("-" * 36)
        for it in sale["items"]:
            name = it["product_name"][:16]
            if it["unit"] == "kg":
                grams = it["quantity"] * 1000
                qty = f"{grams:.0f}g" if grams < 1000 else f"{it['quantity']:.3f}kg"
            else:
                qty = f"{int(it['quantity'])}u"
            lines.append(f"{name:<16}{qty:>8}{fmt_money(it['subtotal']):>12}")
        lines.append("-" * 36)
        lines.append(f"{'TOTAL':<24}{fmt_money(sale['total']):>12}")
        paid = sale.get("paid")
        change = sale.get("change")
        if paid is not None:
            lines.append(f"{'Paga con':<24}{fmt_money(paid):>12}")
        if change is not None:
            lines.append(f"{'Vuelto':<24}{fmt_money(change):>12}")
        lines.append("=" * 36)
        lines.append("     Ticket visual (sin impresión)")
        lines.append("=" * 36)
        self.show_ticket_text("\n".join(lines))

    def show_ticket_text(self, text):
        self.ticket_text.configure(state="normal")
        self.ticket_text.delete("1.0", "end")
        self.ticket_text.insert("1.0", text)
        self.ticket_text.configure(state="disabled")


class CashTab(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, padding=10)
        self.app = app
        self._build()

    def _build(self):
        top = ttk.Frame(self)
        top.pack(fill="x")

        self.status_var = tk.StringVar(value="Caja: sin información")
        self.status_label = tk.Label(top, textvariable=self.status_var, font=("TkDefaultFont", 12, "bold"), bg="#f5f7f2", fg="#555555")
        self.status_label.pack(side="left")

        actions = ttk.LabelFrame(self, text="Acciones de caja", padding=10)
        actions.pack(fill="x", pady=10)

        # Open
        open_box = ttk.Frame(actions)
        open_box.pack(side="left", padx=(0, 20))
        ttk.Label(open_box, text="Monto inicial").grid(row=0, column=0, sticky="w")
        self.open_amount_var = tk.StringVar(value="0")
        ttk.Entry(open_box, textvariable=self.open_amount_var, width=12).grid(row=1, column=0, padx=(0, 6))
        ttk.Button(open_box, text="Abrir caja", command=self.open_cash).grid(row=1, column=1)

        # Manual movement
        mov_box = ttk.Frame(actions)
        mov_box.pack(side="left", padx=(0, 20))
        ttk.Label(mov_box, text="Movimiento manual").grid(row=0, column=0, sticky="w")
        self.mov_type_var = tk.StringVar(value="Ingreso")
        ttk.Combobox(mov_box, textvariable=self.mov_type_var, values=["Ingreso", "Gasto"], state="readonly", width=10).grid(row=1, column=0, padx=(0, 6))
        self.mov_amount_var = tk.StringVar()
        ttk.Entry(mov_box, textvariable=self.mov_amount_var, width=10).grid(row=1, column=1, padx=(0, 6))
        self.mov_desc_var = tk.StringVar()
        ttk.Entry(mov_box, textvariable=self.mov_desc_var, width=20).grid(row=1, column=2, padx=(0, 6))
        ttk.Button(mov_box, text="Registrar", command=self.add_movement).grid(row=1, column=3)
        ttk.Label(mov_box, text="Elegí Ingreso o Gasto. Descripción opcional.").grid(row=2, column=0, columnspan=4, sticky="w")

        # Close
        close_box = ttk.Frame(actions)
        close_box.pack(side="left")
        ttk.Label(close_box, text="Monto contado (cierre)").grid(row=0, column=0, sticky="w")
        self.close_amount_var = tk.StringVar()
        ttk.Entry(close_box, textvariable=self.close_amount_var, width=12).grid(row=1, column=0, padx=(0, 6))
        ttk.Button(close_box, text="Cerrar caja", command=self.close_cash).grid(row=1, column=1)

        mid = ttk.Frame(self)
        mid.pack(fill="both", expand=True)

        summary_box = ttk.LabelFrame(mid, text="Resumen", padding=10)
        summary_box.pack(side="left", fill="y", padx=(0, 10))

        self.summary_labels = {}
        for key, label in [
            ("opened_at", "Apertura"),
            ("opening_amount", "Monto inicial"),
            ("sales_total", "Ventas"),
            ("income_total", "Ingresos"),
            ("expense_total", "Gastos"),
            ("expected", "Esperado en caja"),
            ("closing_counted", "Contado al cierre"),
            ("difference", "Diferencia"),
            ("closed_at", "Cierre"),
        ]:
            row = ttk.Frame(summary_box)
            row.pack(fill="x", pady=2)
            ttk.Label(row, text=label + ":", width=20, anchor="w").pack(side="left")
            var = tk.StringVar(value="-")
            ttk.Label(row, textvariable=var, width=18, anchor="e").pack(side="left")
            self.summary_labels[key] = var

        movs_box = ttk.LabelFrame(mid, text="Movimientos", padding=10)
        movs_box.pack(side="left", fill="both", expand=True)

        cols = ("id", "time", "type", "amount", "desc")
        self.tree = ttk.Treeview(movs_box, columns=cols, show="headings", height=14)
        for cid, label, w in [("id", "ID", 50), ("time", "Fecha/Hora", 150), ("type", "Tipo", 90), ("amount", "Monto", 110), ("desc", "Descripción", 260)]:
            self.tree.heading(cid, text=label)
            self.tree.column(cid, width=w, anchor="w" if cid in ("time", "desc", "type") else "e")
        self.tree.tag_configure("sale", foreground="#1f6f43")
        self.tree.tag_configure("income", foreground="#1a73a8")
        self.tree.tag_configure("expense", foreground="#c0392b")
        self.tree.pack(fill="both", expand=True)

        ttk.Button(movs_box, text="Refrescar", command=self.refresh).pack(anchor="w", pady=(8, 0))

    def refresh(self):
        session = services.get_open_session()
        for row in self.tree.get_children():
            self.tree.delete(row)
        if not session:
            self.status_var.set("Caja: CERRADA (no hay sesión abierta)")
            self.status_label.configure(fg="#c0392b")
            for k in self.summary_labels:
                self.summary_labels[k].set("-")
            return
        self.status_var.set(f"Caja: ABIERTA (sesión #{session['id']})")
        self.status_label.configure(fg="#2e7d5b")
        summary = services.get_cash_summary(session["id"])
        self._set_summary(summary)
        for m in services.list_cash_movements(session["id"]):
            type_label = {"sale": "Venta", "income": "Ingreso", "expense": "Gasto"}.get(m["type"], m["type"])
            self.tree.insert(
                "",
                "end",
                values=(m["id"], m["created_at"], type_label, fmt_money(m["amount"]), m["description"]),
                tags=(m["type"],),
            )

    def _set_summary(self, summary):
        self.summary_labels["opened_at"].set(summary.get("opened_at") or "-")
        self.summary_labels["opening_amount"].set(fmt_money(summary["opening_amount"]))
        self.summary_labels["sales_total"].set(fmt_money(summary["sales_total"]))
        self.summary_labels["income_total"].set(fmt_money(summary["income_total"]))
        self.summary_labels["expense_total"].set(fmt_money(summary["expense_total"]))
        self.summary_labels["expected"].set(fmt_money(summary["expected"]))
        counted = summary.get("closing_counted")
        if counted is None:
            self.summary_labels["closing_counted"].set("-")
            self.summary_labels["difference"].set("-")
        else:
            self.summary_labels["closing_counted"].set(fmt_money(counted))
            diff = float(counted) - float(summary["expected"])
            self.summary_labels["difference"].set(fmt_money(diff))
        self.summary_labels["closed_at"].set(summary.get("closed_at") or "-")

    def open_cash(self):
        try:
            amount = float(self.open_amount_var.get().replace(",", "."))
        except Exception:
            messagebox.showerror("Error", "Monto inicial inválido.")
            return
        try:
            services.open_cash_session(amount)
        except Exception as e:
            messagebox.showerror("Error", str(e))
            return
        self.app.refresh_all()
        self.app.set_status("Caja abierta.")

    def add_movement(self):
        session = services.get_open_session()
        if not session:
            messagebox.showwarning("Atención", "No hay caja abierta.")
            return
        try:
            amount = float(self.mov_amount_var.get().replace(",", "."))
        except Exception:
            messagebox.showerror("Error", "Monto inválido.")
            return
        desc = self.mov_desc_var.get().strip()
        kind_label = self.mov_type_var.get()
        kind_map = {"Ingreso": "income", "Gasto": "expense"}
        kind = kind_map.get(kind_label)
        if not kind:
            messagebox.showerror("Error", "Tipo de movimiento inválido.")
            return
        if kind == "income" and not desc:
            desc = "Ingreso manual"
        if kind == "expense" and not desc:
            desc = "Gasto manual"
        try:
            services.add_cash_movement(session["id"], kind, amount, desc)
        except Exception as e:
            messagebox.showerror("Error", str(e))
            return
        self.mov_amount_var.set("")
        self.mov_desc_var.set("")
        self.refresh()
        self.app.set_status(f"{kind_label} registrado.")

    def close_cash(self):
        session = services.get_open_session()
        if not session:
            messagebox.showwarning("Atención", "No hay caja abierta.")
            return
        try:
            counted = float(self.close_amount_var.get().replace(",", "."))
        except Exception:
            messagebox.showerror("Error", "Monto contado inválido.")
            return
        summary = services.get_cash_summary(session["id"])
        expected = summary["expected"]
        diff = counted - expected
        if not messagebox.askyesno(
            "Confirmar cierre",
            f"Esperado: {fmt_money(expected)}\nContado: {fmt_money(counted)}\nDiferencia: {fmt_money(diff)}\n\n¿Cerrar caja?",
        ):
            return
        try:
            result = services.close_cash_session(session["id"], counted)
        except Exception as e:
            messagebox.showerror("Error", str(e))
            return
        self.close_amount_var.set("")
        self._set_summary(result)
        self.status_var.set(f"Caja: CERRADA (sesión #{session['id']})")
        self.status_label.configure(fg="#c0392b")
        self.app.sales_tab.refresh()
        self.app.set_status("Caja cerrada.")
