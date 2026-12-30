# MVP Verdulería

- Objetivo: crear una aplicación de Python con interfaz gráfica para una verdulería, con foco en control de caja diaria y generación de ticket de compra (MVP).
- Branch: N/A (sin repositorio git). Estrategia de entrega: local/single.
- Test runner: `python -m unittest discover -s tests -v` (si hay tests); verificación manual de arranque UI.

## Specs

- S1. "control de caja diaria" (lo más importante): apertura de caja con monto inicial; registrar ventas automáticamente; registrar ingresos/egresos manuales; cierre con resumen (esperado vs contado). Alcance: caja de un día, persistida localmente.
- S2. "la generacion del ticket de compra" / "de momento el ticket debe ser visual solamente, quedara para futuro la impresion del mismo": al confirmar una venta se muestra ticket visual en pantalla con fecha, ítems (producto, cantidad, precio, subtotal) y total. Sin impresión por ahora.
- S3. "una aplicacion de python con interface grafica para una verduleria": app de escritorio en Python para gestionar productos (nombre, precio, unidad kg/unidad), armar ventas y ver caja.
- S4. "pueda correr tanto en windows como en ubuntu, es posible": debe correr en Windows y Ubuntu. Implementación: Python 3 + Tkinter (stdlib) + SQLite (stdlib), sin dependencias externas.

## Tasks

- [x] T1 (S3, S4): Estructura del proyecto + base SQLite + servicios (productos, ventas, caja). Route: inline. Commit: N/A. Evidencia: módulos creados.
- [x] T2 (S3): UI principal Tkinter con pestañas (Ventas, Productos, Caja) y gestión de productos. Route: inline. Commit: N/A.
- [x] T3 (S2, S3): Flujo de venta + ticket visual en pantalla. Route: inline. Commit: N/A.
- [x] T4 (S1): Control de caja diaria (apertura, movimientos, cierre/resumen). Route: inline. Commit: N/A.
- [x] T5 (S1-S4): Verificación de arranque/imports y smoke check. Route: inline. Commit: N/A. Evidencia: `python3 -m py_compile ...` OK; smoke test servicios (producto/venta/caja/cierre) => SMOKE_OK.

## Log

- L1 (2026-12-22): Pedido original del usuario (verbatim): "quiero que creemos una aplicacion de python con interface grafica para una verduleria, lo mas importante es el control de caja diaria y la generacion del ticket de compra, para ello quiero que me propongas los pasos a seguir construyamos un mvp y luego trabajaremos sobre ello"
- L2 (2026-12-22): Aclaración del usuario (verbatim): "de momento el ticket debe ser visual solamente, quedara para futuro la impresion del mismo, tambien me gustaria que pueda correr tanto en windows como en ubuntu, es posible"
- L3 (2026-12-22): Decisión: ticket visual solamente (sin impresión). Stack elegido por compatibilidad cruzada: Python 3 + Tkinter + SQLite (solo stdlib). Sin repo git; commits N/A.

- L4 (2026-12-22): Implementado MVP inline. Archivos: main.py, app/db.py, app/services.py, app/ui.py, README.md. Verificación: py_compile OK; smoke test de servicios (producto, venta, caja abrir/movimiento/cerrar, ticket data) pasó (SMOKE_OK). Mirror Engram: pendiente (proyecto no registrado en engram).

- L5 (2026-12-23): Pedido del usuario (verbatim): "ok va bien, hagamos algunas mejoras como por ejemplo el precio de venta debe conformarse por el precio de compra + un porcentaje ingresado de ganancia, Ademas considera que es para \"Verduleria el Chiri\", al confirmar la venta debe pedir con cuanto se paga para que calcule el vuelto y lo muestre en el ticket, hagamos eso y despues seguimos"
- L6 (2026-12-23): Implementado inline. Cambios: (1) productos ahora guardan `purchase_price` + `profit_percent` y calculan `price` (venta) = compra + (compra * %). UI de productos actualizada (campos compra/ganancia/venta calculada). (2) Branding "Verdulería El Chiri" (título ventana, UI, ticket). (3) Al confirmar venta se pide "¿Con cuánto paga el cliente?", se calcula vuelto con `calculate_change` y se muestra "Paga con" y "Vuelto" en ticket. Migración DB: se agregan columnas `purchase_price`/`profit_percent` en DBs viejas; productos existentes conservan su precio como compra con ganancia 0%. Verificación: RED 4 tests (nueva interfaz) -> GREEN 4/4 OK (`python3 -m unittest discover -s tests -v`); `py_compile` OK; smoke fresh+sale+change OK; smoke migración DB vieja OK; migración aplicada a `verduleria.db` real (5 productos preservados).
- L7 (2026-12-23): Pedido usuario (verbatim): "todo ok pero me gustaria que a medida que se valla cargando los productos se muestre el total debajo de los items" Cambio: total de la venta movido directamente debajo de la lista de ítems en la pestaña Ventas (se actualiza al agregar/quitar/vaciar). Verificación: py_compile OK; tests 4/4 OK.
- L8 (2026-12-23): Pedido usuario (verbatim): "muy bien en los movimiento me gustaria que figuren como Gasto o Ingreso, y si puedes mejora un poco la interface mediante colores y tipografias" Cambios: movimientos muestran "Ingreso"/"Gasto" (combo y tabla; ventas siguen como "Venta"); etiquetas de resumen actualizadas ("Gastos"); colores por tipo en tabla (venta verde, ingreso azul, gasto rojo); mejora visual general (header verde "Verdulería El Chiri", tipografías, estilos ttk, total destacado). Verificación: py_compile OK; tests 4/4 OK.
- L9 (2026-12-23): Pedido usuario (verbatim): "el boton de confirmar debe estar en la misma linea que el de quitar y vaciar pero con el triple de separacion entre botones" Cambio: botón "Confirmar venta" movido a la misma fila que "Quitar ítem" y "Vaciar", con separación triple (padx 15). Verificación: py_compile OK.
- L10 (2026-12-23): Pedido usuario (verbatim): "bueno ahora debes considerar que pueden llevar distinto pesaje de papas por ejemplo 800gramos con lo cual la aplicacion deberi poder cualcular cual es el importe en base al precio por kilo, el peso deberia poder cargarse al momento de agregar el producto" Cambio: en Ventas, para productos por kg se puede cargar peso en g o kg (selector); si se ingresa en gramos se convierte a kg para calcular subtotal (ej. 800g * $1500/kg = $1200). Ticket/carrito muestran cantidad amigable (g si < 1kg). Verificación: py_compile OK; tests 4/4 OK; cálculo manual 800g=>0.8kg=>$1200 OK.

- L7 (2026-12-26): Pedido del usuario (verbatim): "crees que podrias actualizar la interface a la libreria qt de python" / "si continua y si requieres instalar algo realizalo" / "listo ya lo instale"
- L8 (2026-12-26): Migrada la interfaz de Tkinter a PySide6 (Qt). Se reescribió `app/ui.py` (QMainWindow + QTabWidget + QTableWidget) y `main.py` (QApplication). Lógica/datos intactos (`app/services.py`, `app/db.py`). README actualizado con dependencia PySide6. Verificación: py_compile OK; `python3 -m unittest discover -s tests -v` 4/4 OK; smoke UI offscreen (QT_QPA_PLATFORM=offscreen) construyó ventana, 3 pestañas y refresh_all OK. PySide6 6.10.2 instalado en sistema (paquetes apt python3-pyside6.*).

- L9 (2026-12-26): Pedido del usuario (verbatim): "perfecto ahora quiero que agregues una pestaña de informes, donde tengo un input para ingresar la cantidad de productos, para que me devuelva una tabla de los productos mas vendidos en kilos o unidades" (aclaró: top N por cantidad vendida, sumando kg o unidades según corresponda; columnas producto/unidad/cantidad total/total $).
- L10 (2026-12-26): Agregada pestaña "Informes" (Qt) con input N (spin) y tabla de top productos más vendidos. Servicio `get_top_selling_products(limit)` en `app/services.py` (agrupa por producto/unidad, ordena por cantidad vendida). Verificación: RED test `test_top_selling_products` -> GREEN 5/5 OK; py_compile OK; smoke UI offscreen (4 pestañas, informe generado con datos reales) OK.

- L11 (2026-12-26): Pedido del usuario (verbatim): "bien ahora me gustaria que pueda filtar los resultados del cierre de caja diario eligiendo fecha desde hasta, y si no hay filtro que muestre los del ultimo mes" (aclaró: en pestaña Caja, filtro Desde/Hasta por fecha de cierre; sin filtro = últimos 30 días).
- L12 (2026-12-26): Agregado historial de cierres diarios en pestaña Caja con filtro Desde/Hasta (YYYY-MM-DD) y botón "Últimos 30 días". Sin filtro muestra últimos 30 días por defecto. Servicio `list_closed_cash_sessions(date_from,date_to,today=None)` en `app/services.py`. Verificación: RED test `test_list_closed_sessions_filters_and_default_last_30_days` -> GREEN 6/6 OK; py_compile OK; smoke UI offscreen OK (carga historial por defecto y filtra por rango).
