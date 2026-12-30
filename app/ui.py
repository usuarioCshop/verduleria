from PySide6.QtCore import QDate, Qt
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDateEdit,
    QFormLayout,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QInputDialog,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QSpinBox,
    QTableWidget,
    QTableWidgetItem,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from app import services


def fmt_money(value):
    return f"$ {float(value):,.2f}"


class App(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Verdulería El Chiri")
        self.resize(1120, 740)
        self.setMinimumSize(980, 640)

        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)

        title = QLabel("Verdulería El Chiri")
        title_font = QFont()
        title_font.setPointSize(18)
        title_font.setBold(True)
        title.setFont(title_font)
        title.setAlignment(Qt.AlignCenter)
        root.addWidget(title)

        subtitle = QLabel("Control de caja diaria y ticket de compra (visual)")
        subtitle.setAlignment(Qt.AlignCenter)
        root.addWidget(subtitle)

        self.tabs = QTabWidget()
        root.addWidget(self.tabs)

        self.sales_tab = SalesTab(self)
        self.products_tab = ProductsTab(self)
        self.cash_tab = CashTab(self)
        self.reports_tab = ReportsTab(self)

        self.tabs.addTab(self.sales_tab, "Ventas")
        self.tabs.addTab(self.products_tab, "Productos")
        self.tabs.addTab(self.cash_tab, "Caja")
        self.tabs.addTab(self.reports_tab, "Informes")

        self.statusBar().showMessage("Listo.")
        self._apply_style()
        self.refresh_all()

    def _apply_style(self):
        self.setStyleSheet("""
            QMainWindow, QWidget { background: #f6f8fb; color: #1f2d3d; }
            QGroupBox {
                font-weight: bold;
                border: 1px solid #d7dde5;
                border-radius: 8px;
                margin-top: 10px;
                padding-top: 10px;
                background: #ffffff;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 4px;
                color: #2c5f2d;
            }
            QLabel { background: transparent; }
            QLineEdit, QComboBox, QSpinBox, QDateEdit, QPlainTextEdit, QTableWidget {
                background: #ffffff;
                border: 1px solid #cfd8e3;
                border-radius: 4px;
                padding: 4px;
            }
            QTableWidget::item:selected { background: #dbeafe; color: #1f2d3d; }
            QHeaderView::section {
                background: #e8eef5;
                padding: 4px;
                border: 1px solid #d7dde5;
                font-weight: bold;
            }
            QPushButton {
                background: #e9eef5;
                border: 1px solid #c7d3e0;
                border-radius: 6px;
                padding: 6px 10px;
            }
            QPushButton:hover { background: #dfe8f2; }
            QPushButton[variant="primary"] {
                background: #2e7d32;
                color: white;
                border: 1px solid #256628;
                font-weight: bold;
            }
            QPushButton[variant="primary"]:hover { background: #256628; }
            QPushButton[variant="danger"] {
                background: #c62828;
                color: white;
                border: 1px solid #a61f1f;
            }
            QPushButton[variant="danger"]:hover { background: #a61f1f; }
            QTabWidget::pane {
                border: 1px solid #d7dde5;
                background: #f6f8fb;
            }
            QTabBar::tab {
                background: #e6ebf1;
                padding: 8px 14px;
                border: 1px solid #d7dde5;
                border-bottom: none;
                border-top-left-radius: 6px;
                border-top-right-radius: 6px;
                margin-right: 2px;
            }
            QTabBar::tab:selected {
                background: #ffffff;
                color: #2c5f2d;
                font-weight: bold;
            }
        """)

    def set_status(self, text):
        self.statusBar().showMessage(text)

    def refresh_all(self):
        self.products_tab.refresh()
        self.sales_tab.refresh()
        self.cash_tab.refresh()


class ProductsTab(QWidget):
    def __init__(self, app: App):
        super().__init__()
        self.app = app
        self.selected_id = None
        self._build()

    def _build(self):
        layout = QHBoxLayout(self)

        left = QGroupBox("Productos")
        left_layout = QVBoxLayout(left)
        layout.addWidget(left, stretch=3)

        right = QGroupBox("Nuevo / Editar producto")
        right_layout = QVBoxLayout(right)
        layout.addWidget(right, stretch=2)

        self.table = QTableWidget(0, 7)
        self.table.setHorizontalHeaderLabels(["ID", "Nombre", "P. compra", "Ganancia %", "P. venta", "Unidad", "Promo"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QTableWidget.SingleSelection)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.itemSelectionChanged.connect(self.on_select)
        self.table.cellClicked.connect(self.on_select)
        left_layout.addWidget(self.table)

        btns = QHBoxLayout()
        left_layout.addLayout(btns)
        refresh_btn = QPushButton("Refrescar")
        refresh_btn.clicked.connect(self.refresh)
        btns.addWidget(refresh_btn)
        delete_btn = QPushButton("Eliminar seleccionado")
        delete_btn.setProperty("variant", "danger")
        delete_btn.clicked.connect(self.delete_selected)
        btns.addWidget(delete_btn)
        btns.addStretch()

        form = QFormLayout()
        right_layout.addLayout(form)

        self.name_input = QLineEdit()
        self.purchase_input = QLineEdit()
        self.profit_input = QLineEdit("0")
        self.sale_price_label = QLabel("$ 0.00")
        self.unit_combo = QComboBox()
        self.unit_combo.addItems(["kg", "unidad"])
        self.promo_check = QCheckBox("Producto en promoción")
        self.promo_qty_input = QLineEdit("0")
        self.promo_price_input = QLineEdit("0")

        form.addRow("Nombre", self.name_input)
        form.addRow("Precio de compra", self.purchase_input)
        form.addRow("Ganancia %", self.profit_input)
        form.addRow("Precio de venta (calc.)", self.sale_price_label)
        form.addRow("Unidad", self.unit_combo)
        form.addRow("", self.promo_check)
        form.addRow("Promo: cantidad", self.promo_qty_input)
        form.addRow("Promo: precio total", self.promo_price_input)

        self.purchase_input.textChanged.connect(self._update_sale_preview)
        self.profit_input.textChanged.connect(self._update_sale_preview)

        actions = QVBoxLayout()
        right_layout.addLayout(actions)
        save_new_btn = QPushButton("Guardar nuevo")
        save_new_btn.setProperty("variant", "primary")
        save_new_btn.clicked.connect(self.save_new)
        actions.addWidget(save_new_btn)
        save_changes_btn = QPushButton("Guardar cambios")
        save_changes_btn.setProperty("variant", "primary")
        save_changes_btn.clicked.connect(self.save_changes)
        actions.addWidget(save_changes_btn)
        clear_btn = QPushButton("Limpiar formulario")
        clear_btn.clicked.connect(self.clear_form)
        actions.addWidget(clear_btn)

        hint = QLabel(
            "El precio de venta se calcula como:\n"
            "compra + (compra x ganancia %).\n\n"
            "Tip: seleccioná un producto de la lista\n"
            "para editarlo."
        )
        hint.setWordWrap(True)
        right_layout.addWidget(hint)
        right_layout.addStretch()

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
            purchase = self._parse_float(self.purchase_input.text(), "Precio de compra")
            profit = self._parse_float(self.profit_input.text(), "Ganancia %")
            sale = services.compute_sale_price(purchase, profit)
            self.sale_price_label.setText(fmt_money(sale))
        except Exception:
            self.sale_price_label.setText("-")

    def refresh(self):
        products = services.list_products()
        self.table.setRowCount(0)
        for p in products:
            row = self.table.rowCount()
            self.table.insertRow(row)
            promo_text = ""
            if p.get("promo_enabled"):
                qty = float(p.get("promo_quantity", 0))
                qty_txt = f"{qty:.3f}" if p.get("unit") == "kg" else (str(int(qty)) if qty.is_integer() else str(qty))
                promo_text = f"{qty_txt} {p.get('unit')} x {fmt_money(p.get('promo_price', 0))}"
            values = [
                str(p["id"]),
                p["name"],
                fmt_money(p["purchase_price"]),
                f"{float(p['profit_percent']):.2f}%",
                fmt_money(p["price"]),
                p["unit"],
                promo_text,
            ]
            for col, val in enumerate(values):
                item = QTableWidgetItem(val)
                if col in (0, 2, 3, 4):
                    item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
                if col == 0:
                    item.setData(Qt.UserRole, int(p["id"]))
                self.table.setItem(row, col, item)
        self.app.set_status(f"Productos cargados: {len(products)}")

    def on_select(self, *_args):
        row = self.table.currentRow()
        if row < 0:
            return
        id_item = self.table.item(row, 0)
        if not id_item:
            return
        self.selected_id = int(id_item.data(Qt.UserRole))
        for p in services.list_products():
            if p["id"] == self.selected_id:
                self.name_input.setText(p["name"])
                self.purchase_input.setText(str(p["purchase_price"]))
                self.profit_input.setText(str(p["profit_percent"]))
                idx = self.unit_combo.findText(p["unit"])
                if idx >= 0:
                    self.unit_combo.setCurrentIndex(idx)
                self.promo_check.setChecked(bool(p.get("promo_enabled")))
                self.promo_qty_input.setText(str(p.get("promo_quantity", 0)))
                self.promo_price_input.setText(str(p.get("promo_price", 0)))
                break

    def clear_form(self):
        self.selected_id = None
        self.name_input.clear()
        self.purchase_input.clear()
        self.profit_input.setText("0")
        self.unit_combo.setCurrentIndex(0)
        self.promo_check.setChecked(False)
        self.promo_qty_input.setText("0")
        self.promo_price_input.setText("0")
        self.sale_price_label.setText("$ 0.00")
        self.table.clearSelection()

    def save_new(self):
        try:
            purchase = self._parse_float(self.purchase_input.text(), "Precio de compra")
            profit = self._parse_float(self.profit_input.text(), "Ganancia %")
            promo_enabled = self.promo_check.isChecked()
            promo_qty = self._parse_float(self.promo_qty_input.text(), "Cantidad promo") if self.promo_qty_input.text().strip() else 0.0
            promo_price = self._parse_float(self.promo_price_input.text(), "Precio promo") if self.promo_price_input.text().strip() else 0.0
            services.add_product(
                self.name_input.text(), purchase, profit, self.unit_combo.currentText(),
                promo_enabled=promo_enabled, promo_quantity=promo_qty, promo_price=promo_price,
            )
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
            return
        self.clear_form()
        self.app.refresh_all()
        self.app.set_status("Producto agregado.")

    def save_changes(self):
        if not self.selected_id:
            QMessageBox.warning(self, "Atención", "Seleccioná un producto para editar.")
            return
        try:
            purchase = self._parse_float(self.purchase_input.text(), "Precio de compra")
            profit = self._parse_float(self.profit_input.text(), "Ganancia %")
            promo_enabled = self.promo_check.isChecked()
            promo_qty = self._parse_float(self.promo_qty_input.text(), "Cantidad promo") if self.promo_qty_input.text().strip() else 0.0
            promo_price = self._parse_float(self.promo_price_input.text(), "Precio promo") if self.promo_price_input.text().strip() else 0.0
            services.update_product(
                self.selected_id,
                self.name_input.text(),
                purchase,
                profit,
                self.unit_combo.currentText(),
                promo_enabled=promo_enabled,
                promo_quantity=promo_qty,
                promo_price=promo_price,
            )
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
            return
        self.app.refresh_all()
        self.app.set_status("Producto actualizado.")

    def delete_selected(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Atención", "Seleccioná un producto para eliminar.")
            return
        id_item = self.table.item(row, 0)
        if not id_item:
            return
        pid = int(id_item.data(Qt.UserRole))
        res = QMessageBox.question(self, "Confirmar", "¿Eliminar el producto seleccionado?")
        if res != QMessageBox.Yes:
            return
        try:
            services.delete_product(pid)
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
            return
        self.clear_form()
        self.app.refresh_all()
        self.app.set_status("Producto eliminado.")


class SalesTab(QWidget):
    def __init__(self, app: App):
        super().__init__()
        self.app = app
        self.cart = []
        self.products = []
        self._build()

    def _build(self):
        layout = QHBoxLayout(self)

        left = QGroupBox("Armar venta")
        left_layout = QVBoxLayout(left)
        layout.addWidget(left, stretch=3)

        right = QGroupBox("Ticket (visual)")
        right_layout = QVBoxLayout(right)
        layout.addWidget(right, stretch=2)

        picker = QGridLayout()
        left_layout.addLayout(picker)
        picker.addWidget(QLabel("Producto"), 0, 0)
        picker.addWidget(QLabel("Cantidad"), 0, 1)
        picker.addWidget(QLabel("Unidad"), 0, 2)
        self.price_label = QLabel("Precio (unitario)")
        picker.addWidget(self.price_label, 0, 3)

        self.product_combo = QComboBox()
        self.product_combo.setMinimumWidth(260)
        self.product_combo.setMaxVisibleItems(12)
        self.product_combo.currentTextChanged.connect(self._on_product_changed)
        self.qty_input = QLineEdit("1")
        self.qty_unit_label = QLabel("-")
        self.price_input = QLineEdit("")
        self.promo_sale_check = QCheckBox("Usar promoción")
        self.promo_sale_check.toggled.connect(self._on_promo_toggled)
        add_btn = QPushButton("Agregar")
        add_btn.setProperty("variant", "primary")
        add_btn.clicked.connect(self.add_to_cart)

        picker.addWidget(self.product_combo, 1, 0)
        picker.addWidget(self.qty_input, 1, 1)
        picker.addWidget(self.qty_unit_label, 1, 2)
        picker.addWidget(self.price_input, 1, 3)
        picker.addWidget(self.promo_sale_check, 1, 4)
        picker.addWidget(add_btn, 1, 5)
        picker.setColumnStretch(0, 3)
        picker.setColumnStretch(1, 1)
        picker.setColumnStretch(3, 1)

        self.cart_table = QTableWidget(0, 5)
        self.cart_table.setHorizontalHeaderLabels(["Producto", "Cantidad", "Unidad", "Precio", "Subtotal"])
        self.cart_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.cart_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.cart_table.setEditTriggers(QTableWidget.NoEditTriggers)
        left_layout.addWidget(self.cart_table)

        cart_btns = QHBoxLayout()
        left_layout.addLayout(cart_btns)
        remove_btn = QPushButton("Quitar ítem")
        remove_btn.clicked.connect(self.remove_from_cart)
        cart_btns.addWidget(remove_btn)
        clear_btn = QPushButton("Vaciar")
        clear_btn.clicked.connect(self.clear_cart)
        cart_btns.addWidget(clear_btn)
        cart_btns.addStretch()

        bottom = QHBoxLayout()
        left_layout.addLayout(bottom)
        self.total_label = QLabel("Total: $ 0.00")
        total_font = QFont()
        total_font.setPointSize(14)
        total_font.setBold(True)
        self.total_label.setFont(total_font)
        bottom.addWidget(self.total_label)
        bottom.addStretch()
        confirm_btn = QPushButton("Confirmar venta")
        confirm_btn.setProperty("variant", "primary")
        confirm_btn.clicked.connect(self.confirm_sale)
        bottom.addWidget(confirm_btn)

        self.cash_hint = QLabel("")
        self.cash_hint.setStyleSheet("color: #a15c00;")
        left_layout.addWidget(self.cash_hint)

        self.ticket_text = QPlainTextEdit()
        self.ticket_text.setReadOnly(True)
        mono = QFont("Monospace")
        mono.setStyleHint(QFont.Monospace)
        self.ticket_text.setFont(mono)
        right_layout.addWidget(self.ticket_text)

        clear_ticket_btn = QPushButton("Limpiar ticket")
        clear_ticket_btn.clicked.connect(lambda: self.ticket_text.setPlainText(""))
        right_layout.addWidget(clear_ticket_btn, alignment=Qt.AlignRight)

    def refresh(self):
        self.products = services.list_products()
        current = self.product_combo.currentText()
        self.product_combo.blockSignals(True)
        self.product_combo.clear()
        for p in self.products:
            self.product_combo.addItem(f"{p['id']} - {p['name']} ({p['unit']}) {fmt_money(p['price'])}")
        # try to keep selection
        if current:
            idx = self.product_combo.findText(current)
            if idx >= 0:
                self.product_combo.setCurrentIndex(idx)
        elif self.product_combo.count() > 0:
            self.product_combo.setCurrentIndex(0)
        self.product_combo.blockSignals(False)
        self._on_product_changed()
        session = services.get_open_session()
        if session:
            self.cash_hint.setText(f"Caja abierta (sesión #{session['id']}). Las ventas se registran en caja.")
        else:
            self.cash_hint.setText("No hay caja abierta. La venta se registra, pero no impacta en caja.")
        self._refresh_cart()

    def _on_product_changed(self, _text=None):
        product = self._selected_product()
        if not product:
            self.qty_unit_label.setText("-")
            self.price_input.setText("")
            self.promo_sale_check.setChecked(False)
            return
        if product["unit"] == "kg":
            self.qty_unit_label.setText("kg (peso)")
        else:
            self.qty_unit_label.setText("unidad(es)")

        # default: normal price
        self.price_input.setText(str(product["price"]))
        self.price_label.setText("Precio (unitario)")
        if product.get("promo_enabled"):
            self.promo_sale_check.setChecked(True)
            self.qty_input.setText(str(product.get("promo_quantity") or 1))
            self.price_input.setText(str(product.get("promo_price") or product["price"]))
            self.price_label.setText("Precio promo (total)")
        else:
            self.promo_sale_check.setChecked(False)
            self.price_label.setText("Precio (unitario)")
            # keep qty as-is unless empty
            if not self.qty_input.text().strip():
                self.qty_input.setText("1")

    def _on_promo_toggled(self, checked):
        product = self._selected_product()
        if not product:
            return
        if checked:
            self.price_label.setText("Precio promo (total)")
            if product.get("promo_enabled"):
                self.qty_input.setText(str(product.get("promo_quantity") or 1))
                self.price_input.setText(str(product.get("promo_price") or product["price"]))
            # if no configured promo, leave fields for manual entry
        else:
            self.price_label.setText("Precio (unitario)")
            # restore normal price; keep quantity
            self.price_input.setText(str(product["price"]))

    def _selected_product(self):
        val = self.product_combo.currentText()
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
            QMessageBox.warning(self, "Atención", "Seleccioná un producto.")
            return
        try:
            qty = float(self.qty_input.text().replace(",", "."))
        except Exception:
            QMessageBox.critical(self, "Error", "La cantidad no es válida.")
            return
        if qty <= 0:
            QMessageBox.critical(self, "Error", "La cantidad debe ser mayor a 0.")
            return

        is_promo = self.promo_sale_check.isChecked()
        try:
            entered_price = float(self.price_input.text().replace(",", "."))
        except Exception:
            QMessageBox.critical(self, "Error", "El precio no es válido.")
            return
        if entered_price < 0:
            QMessageBox.critical(self, "Error", "El precio no puede ser negativo.")
            return

        if is_promo:
            # Promo: entered price is the total promo price for the entered quantity
            subtotal = round(entered_price, 2)
            unit_price = round(entered_price / qty, 4) if qty else 0.0
            name = f"{product['name']} (promo)"
        else:
            # Normal: entered price is unit price
            unit_price = entered_price
            subtotal = round(qty * unit_price, 2)
            name = product["name"]

        item = {
            "product_name": name,
            "unit": product["unit"],
            "quantity": qty,
            "unit_price": unit_price,
            "subtotal": subtotal,
        }
        self.cart.append(item)
        self.qty_input.setText("1")
        # restore normal price/promo state for selected product
        self._on_product_changed()
        self._refresh_cart()

    def _refresh_cart(self):
        self.cart_table.setRowCount(0)
        total = 0.0
        for it in self.cart:
            total += it["subtotal"]
            row = self.cart_table.rowCount()
            self.cart_table.insertRow(row)
            qty_display = f"{it['quantity']:.3f}" if it["unit"] == "kg" else f"{it['quantity']:.0f}"
            values = [
                it["product_name"],
                qty_display,
                it["unit"],
                fmt_money(it["unit_price"]),
                fmt_money(it["subtotal"]),
            ]
            for col, val in enumerate(values):
                item = QTableWidgetItem(val)
                if col in (1, 3, 4):
                    item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
                self.cart_table.setItem(row, col, item)
        self.total_label.setText(f"Total: {fmt_money(total)}")

    def remove_from_cart(self):
        row = self.cart_table.currentRow()
        if row < 0:
            return
        if 0 <= row < len(self.cart):
            self.cart.pop(row)
        self._refresh_cart()

    def clear_cart(self):
        self.cart = []
        self._refresh_cart()

    def confirm_sale(self):
        if not self.cart:
            QMessageBox.warning(self, "Atención", "La venta no tiene productos.")
            return
        total = round(sum(it["subtotal"] for it in self.cart), 2)
        paid_str, ok = QInputDialog.getText(
            self,
            "Pago",
            f"Total: {fmt_money(total)}\n\n¿Con cuánto paga el cliente?",
        )
        if not ok:
            return
        try:
            paid = float(str(paid_str).strip().replace(",", "."))
        except Exception:
            QMessageBox.critical(self, "Error", "El monto pagado no es válido.")
            return
        try:
            change = services.calculate_change(total=total, paid=paid)
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
            return

        session = services.get_open_session()
        session_id = session["id"] if session else None
        try:
            sale = services.create_sale(session_id, self.cart)
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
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
                qty = f"{it['quantity']:.3f}kg"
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
        self.ticket_text.setPlainText("\n".join(lines))


class CashTab(QWidget):
    def __init__(self, app: App):
        super().__init__()
        self.app = app
        self._build()

    def _build(self):
        layout = QVBoxLayout(self)

        self.status_label = QLabel("Caja: sin información")
        status_font = QFont()
        status_font.setPointSize(12)
        status_font.setBold(True)
        self.status_label.setFont(status_font)
        layout.addWidget(self.status_label)

        actions = QGroupBox("Acciones de caja")
        actions_layout = QHBoxLayout(actions)
        layout.addWidget(actions)

        # Open
        open_box = QGroupBox("Abrir caja")
        open_form = QGridLayout(open_box)
        open_form.addWidget(QLabel("Monto inicial"), 0, 0)
        self.open_amount_input = QLineEdit("0")
        open_form.addWidget(self.open_amount_input, 1, 0)
        open_btn = QPushButton("Abrir caja")
        open_btn.setProperty("variant", "primary")
        open_btn.clicked.connect(self.open_cash)
        open_form.addWidget(open_btn, 1, 1)
        actions_layout.addWidget(open_box)

        # Manual movement
        mov_box = QGroupBox("Movimiento manual")
        mov_form = QGridLayout(mov_box)
        mov_form.addWidget(QLabel("Tipo"), 0, 0)
        mov_form.addWidget(QLabel("Monto"), 0, 1)
        mov_form.addWidget(QLabel("Descripción"), 0, 2)
        self.mov_type_combo = QComboBox()
        self.mov_type_combo.addItems(["income", "expense"])
        self.mov_amount_input = QLineEdit()
        self.mov_desc_input = QLineEdit()
        reg_btn = QPushButton("Registrar")
        reg_btn.setProperty("variant", "primary")
        reg_btn.clicked.connect(self.add_movement)
        mov_form.addWidget(self.mov_type_combo, 1, 0)
        mov_form.addWidget(self.mov_amount_input, 1, 1)
        mov_form.addWidget(self.mov_desc_input, 1, 2)
        mov_form.addWidget(reg_btn, 1, 3)
        mov_form.addWidget(QLabel("income=ingreso, expense=egreso. Descripción opcional."), 2, 0, 1, 4)
        actions_layout.addWidget(mov_box, stretch=2)

        # Close
        close_box = QGroupBox("Cerrar caja")
        close_form = QGridLayout(close_box)
        close_form.addWidget(QLabel("Monto contado (cierre)"), 0, 0)
        self.close_amount_input = QLineEdit()
        close_form.addWidget(self.close_amount_input, 1, 0)
        close_btn = QPushButton("Cerrar caja")
        close_btn.setProperty("variant", "danger")
        close_btn.clicked.connect(self.close_cash)
        close_form.addWidget(close_btn, 1, 1)
        actions_layout.addWidget(close_box)

        mid = QHBoxLayout()
        layout.addLayout(mid, stretch=1)

        summary_box = QGroupBox("Resumen")
        summary_layout = QFormLayout(summary_box)
        mid.addWidget(summary_box, stretch=1)
        self.summary_labels = {}
        for key, label in [
            ("opened_at", "Apertura"),
            ("opening_amount", "Monto inicial"),
            ("sales_total", "Ventas"),
            ("income_total", "Ingresos"),
            ("expense_total", "Egresos"),
            ("expected", "Esperado en caja"),
            ("closing_counted", "Contado al cierre"),
            ("difference", "Diferencia"),
            ("closed_at", "Cierre"),
        ]:
            lbl = QLabel("-")
            lbl.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.summary_labels[key] = lbl
            summary_layout.addRow(label + ":", lbl)

        movs_box = QGroupBox("Movimientos")
        movs_layout = QVBoxLayout(movs_box)
        mid.addWidget(movs_box, stretch=2)
        self.movements_table = QTableWidget(0, 5)
        self.movements_table.setHorizontalHeaderLabels(["ID", "Fecha/Hora", "Tipo", "Monto", "Descripción"])
        self.movements_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.movements_table.setEditTriggers(QTableWidget.NoEditTriggers)
        movs_layout.addWidget(self.movements_table)
        refresh_btn = QPushButton("Refrescar")
        refresh_btn.clicked.connect(self.refresh)
        movs_layout.addWidget(refresh_btn, alignment=Qt.AlignLeft)

        # History of closings
        history_box = QGroupBox("Historial de cierres diarios")
        history_layout = QVBoxLayout(history_box)
        layout.addWidget(history_box, stretch=1)

        filters = QHBoxLayout()
        history_layout.addLayout(filters)
        filters.addWidget(QLabel("Desde:"))
        self.close_from_input = QDateEdit()
        self.close_from_input.setCalendarPopup(True)
        self.close_from_input.setDisplayFormat("yyyy-MM-dd")
        self.close_from_input.setDate(QDate.currentDate().addDays(-30))
        filters.addWidget(self.close_from_input)
        filters.addWidget(QLabel("Hasta:"))
        self.close_to_input = QDateEdit()
        self.close_to_input.setCalendarPopup(True)
        self.close_to_input.setDisplayFormat("yyyy-MM-dd")
        self.close_to_input.setDate(QDate.currentDate())
        filters.addWidget(self.close_to_input)
        filter_btn = QPushButton("Filtrar")
        filter_btn.setProperty("variant", "primary")
        filter_btn.clicked.connect(self.refresh_closings_history)
        filters.addWidget(filter_btn)
        clear_filter_btn = QPushButton("Últimos 30 días")
        clear_filter_btn.clicked.connect(self.clear_closings_filter)
        filters.addWidget(clear_filter_btn)
        filters.addStretch()

        self.closings_table = QTableWidget(0, 10)
        self.closings_table.setHorizontalHeaderLabels([
            "ID", "Apertura", "Cierre", "Inicial", "Ventas", "Ingresos", "Egresos", "Esperado", "Contado", "Diferencia"
        ])
        self.closings_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.closings_table.setEditTriggers(QTableWidget.NoEditTriggers)
        history_layout.addWidget(self.closings_table)

        self.closings_hint = QLabel("Sin filtro: muestra cierres de los últimos 30 días.")
        history_layout.addWidget(self.closings_hint)

    def refresh(self):
        session = services.get_open_session()
        self.movements_table.setRowCount(0)
        if not session:
            self.status_label.setText("Caja: CERRADA (no hay sesión abierta)")
            for k in self.summary_labels:
                self.summary_labels[k].setText("-")
        else:
            self.status_label.setText(f"Caja: ABIERTA (sesión #{session['id']})")
            summary = services.get_cash_summary(session["id"])
            self._set_summary(summary)
            for m in services.list_cash_movements(session["id"]):
                row = self.movements_table.rowCount()
                self.movements_table.insertRow(row)
                type_label = {"sale": "Venta", "income": "Ingreso", "expense": "Egreso"}.get(m["type"], m["type"])
                values = [str(m["id"]), m["created_at"], type_label, fmt_money(m["amount"]), m["description"]]
                for col, val in enumerate(values):
                    item = QTableWidgetItem(val)
                    if col in (0, 3):
                        item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
                    self.movements_table.setItem(row, col, item)
        self.refresh_closings_history()

    def _set_summary(self, summary):
        self.summary_labels["opened_at"].setText(summary.get("opened_at") or "-")
        self.summary_labels["opening_amount"].setText(fmt_money(summary["opening_amount"]))
        self.summary_labels["sales_total"].setText(fmt_money(summary["sales_total"]))
        self.summary_labels["income_total"].setText(fmt_money(summary["income_total"]))
        self.summary_labels["expense_total"].setText(fmt_money(summary["expense_total"]))
        self.summary_labels["expected"].setText(fmt_money(summary["expected"]))
        counted = summary.get("closing_counted")
        if counted is None:
            self.summary_labels["closing_counted"].setText("-")
            self.summary_labels["difference"].setText("-")
        else:
            self.summary_labels["closing_counted"].setText(fmt_money(counted))
            diff = float(counted) - float(summary["expected"])
            self.summary_labels["difference"].setText(fmt_money(diff))
        self.summary_labels["closed_at"].setText(summary.get("closed_at") or "-")

    def clear_closings_filter(self):
        self.close_from_input.setDate(QDate.currentDate().addDays(-30))
        self.close_to_input.setDate(QDate.currentDate())
        self.refresh_closings_history()

    def refresh_closings_history(self, _checked=False):
        date_from = self.close_from_input.date().toString("yyyy-MM-dd")
        date_to = self.close_to_input.date().toString("yyyy-MM-dd")
        try:
            rows = services.list_closed_cash_sessions(date_from=date_from, date_to=date_to)
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
            return

        self.closings_table.setRowCount(0)
        for s in rows:
            row = self.closings_table.rowCount()
            self.closings_table.insertRow(row)
            diff = s["difference"]
            values = [
                str(s["id"]),
                s["opened_at"] or "-",
                s["closed_at"] or "-",
                fmt_money(s["opening_amount"]),
                fmt_money(s["sales_total"]),
                fmt_money(s["income_total"]),
                fmt_money(s["expense_total"]),
                fmt_money(s["expected"]),
                fmt_money(s["closing_counted"]) if s["closing_counted"] is not None else "-",
                fmt_money(diff) if diff is not None else "-",
            ]
            for col, val in enumerate(values):
                item = QTableWidgetItem(val)
                if col in (0, 3, 4, 5, 6, 7, 8, 9):
                    item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
                self.closings_table.setItem(row, col, item)

        default_from = QDate.currentDate().addDays(-30).toString("yyyy-MM-dd")
        default_to = QDate.currentDate().toString("yyyy-MM-dd")
        if date_from == default_from and date_to == default_to:
            self.closings_hint.setText(f"Mostrando cierres de los últimos 30 días ({len(rows)} resultado(s)).")
        else:
            self.closings_hint.setText(f"Filtro aplicado ({date_from} a {date_to}): {len(rows)} resultado(s).")
        self.app.set_status(f"Historial de cierres: {len(rows)} resultado(s).")

    def open_cash(self):
        try:
            amount = float(self.open_amount_input.text().replace(",", "."))
        except Exception:
            QMessageBox.critical(self, "Error", "Monto inicial inválido.")
            return
        try:
            services.open_cash_session(amount)
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
            return
        self.app.refresh_all()
        self.app.set_status("Caja abierta.")

    def add_movement(self):
        session = services.get_open_session()
        if not session:
            QMessageBox.warning(self, "Atención", "No hay caja abierta.")
            return
        try:
            amount = float(self.mov_amount_input.text().replace(",", "."))
        except Exception:
            QMessageBox.critical(self, "Error", "Monto inválido.")
            return
        desc = self.mov_desc_input.text().strip()
        kind = self.mov_type_combo.currentText()
        if kind == "income" and not desc:
            desc = "Ingreso manual"
        if kind == "expense" and not desc:
            desc = "Egreso manual"
        try:
            services.add_cash_movement(session["id"], kind, amount, desc)
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
            return
        self.mov_amount_input.clear()
        self.mov_desc_input.clear()
        self.refresh()
        self.app.set_status("Movimiento registrado.")

    def close_cash(self):
        session = services.get_open_session()
        if not session:
            QMessageBox.warning(self, "Atención", "No hay caja abierta.")
            return
        try:
            counted = float(self.close_amount_input.text().replace(",", "."))
        except Exception:
            QMessageBox.critical(self, "Error", "Monto contado inválido.")
            return
        summary = services.get_cash_summary(session["id"])
        expected = summary["expected"]
        diff = counted - expected
        res = QMessageBox.question(
            self,
            "Confirmar cierre",
            f"Esperado: {fmt_money(expected)}\nContado: {fmt_money(counted)}\nDiferencia: {fmt_money(diff)}\n\n¿Cerrar caja?",
        )
        if res != QMessageBox.Yes:
            return
        try:
            result = services.close_cash_session(session["id"], counted)
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
            return
        self.close_amount_input.clear()
        self._set_summary(result)
        self.status_label.setText(f"Caja: CERRADA (sesión #{session['id']})")
        self.app.sales_tab.refresh()
        self.app.set_status("Caja cerrada.")


class ReportsTab(QWidget):
    def __init__(self, app: App):
        super().__init__()
        self.app = app
        self._build()

    def _build(self):
        layout = QVBoxLayout(self)

        box = QGroupBox("Productos más vendidos")
        box_layout = QVBoxLayout(box)
        layout.addWidget(box)

        controls = QHBoxLayout()
        box_layout.addLayout(controls)

        controls.addWidget(QLabel("Cantidad de productos a mostrar:"))
        self.limit_input = QSpinBox()
        self.limit_input.setMinimum(1)
        self.limit_input.setMaximum(500)
        self.limit_input.setValue(10)
        self.limit_input.setFixedWidth(100)
        controls.addWidget(self.limit_input)

        generate_btn = QPushButton("Generar informe")
        generate_btn.setProperty("variant", "primary")
        generate_btn.clicked.connect(self.generate_report)
        controls.addWidget(generate_btn)
        controls.addStretch()

        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(["#", "Producto", "Unidad", "Cantidad vendida", "Total vendido"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        box_layout.addWidget(self.table)

        self.hint_label = QLabel("Ingresá la cantidad y presioná \"Generar informe\".")
        layout.addWidget(self.hint_label)

    def refresh(self):
        # Keep manual generation; do not auto-run heavy-ish queries on every refresh_all.
        pass

    def generate_report(self):
        limit = int(self.limit_input.value())
        try:
            rows = services.get_top_selling_products(limit=limit)
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
            return

        self.table.setRowCount(0)
        for idx, r in enumerate(rows, start=1):
            row = self.table.rowCount()
            self.table.insertRow(row)
            qty = float(r["total_quantity"])
            unit = r["unit"]
            if unit == "kg":
                qty_display = f"{qty:.3f} kg"
            else:
                qty_display = f"{int(qty)} unidades" if qty.is_integer() else f"{qty:.2f} unidades"
            values = [
                str(idx),
                r["product_name"],
                unit,
                qty_display,
                fmt_money(r["total_amount"]),
            ]
            for col, val in enumerate(values):
                item = QTableWidgetItem(val)
                if col in (0, 3, 4):
                    item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
                if col == 2:
                    item.setTextAlignment(Qt.AlignCenter)
                self.table.setItem(row, col, item)

        if not rows:
            self.hint_label.setText("No hay ventas registradas para mostrar.")
        else:
            self.hint_label.setText(f"Mostrando top {len(rows)} producto(s) más vendido(s).")
        self.app.set_status(f"Informe generado: top {len(rows)} producto(s).")
