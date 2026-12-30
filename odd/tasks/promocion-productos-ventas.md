# Promoción en productos y ventas

- Objetivo: agregar soporte de promociones en productos y al cargar ventas (Verdulería El Chiri).
- Branch: promocion (desde main). Estrategia de entrega: single/local.
- Test runner: `python3 -m unittest discover -s tests -v`

## Specs

- S1. Producto puede configurarse como promoción: check "en promoción" y definir cantidad + precio promocional (ej. 2 kg por $5000). Si está marcado como promo, ese precio promocional queda configurado en el producto. (Confirmado por usuario: "cantidad + precio promocional (ej. 2 kg por $5000)").
- S2. En la venta, si el producto tiene promo configurada, al seleccionarlo se pre-carga la promo (cantidad y precio). El vendedor puede marcar/desmarcar "promo" al agregar ítem.
- S3. Si se marca "promo" en la venta, se puede cargar/editar peso (cantidad) y el precio a considerar para ese ítem. Si no se marca promo, se usa el precio normal de venta.
- S4. Migración DB segura para productos existentes (columnas promo con defaults).

## Tasks

- [x] T1 (S1,S4): DB + services para campos promo en producto (promo_enabled, promo_quantity, promo_price) + migración. Route: inline. Evidencia: tests promo OK.
- [x] T2 (S1,S2,S3): UI Productos (check/config promo) y UI Ventas (check promo, precio/peso editables). Route: inline. Evidencia: smoke UI offscreen OK.
- [x] T3 (S1-S4): Tests y verificación. Route: inline. Evidencia: 8/8 tests OK.

## Log

- L1 (2026-12-30): Pedido original del usuario (verbatim): "me gustaria que agregaras un check en el producto para marcarlo si esta en promocion asi tomaria el precio que se carga como promocion por ejemplo si el tomate vale 3500 el kg, y lo marco como promocion podria ser 2kg por 5000, o cuando se lo agrega en la venta permitir marcarlo en promocion y ahi agregar el precio, para hacer esto crea una rama a partir de la cual estamos trabajando llamada promocion"
- L2 (2026-12-30): Usuario pidió ambas opciones. Aclaración confirmada: promo del producto se define como cantidad + precio promocional (ej. 2 kg por $5000); en venta, si se marca promo se precarga eso pero se puede editar peso y precio. (Usuario: "si me parece correcto provemos")
- L3 (2026-12-30): Implementado en rama `promocion`. DB: columnas promo_enabled/promo_quantity/promo_price + migración segura. Services: add/update_product aceptan promo_*; validación de promo habilitada. UI Productos: check + cantidad promo + precio promo. UI Ventas: checkbox "Usar promoción", precio editable (total promo o unitario normal), precarga promo configurada del producto. Verificación: RED 2 tests promo -> GREEN 8/8 OK (`python3 -m unittest discover -s tests -v`); py_compile OK; smoke UI offscreen OK (promo precargada, subtotal correcto 2kg=$5000). DB real migrada (columnas promo presentes).
