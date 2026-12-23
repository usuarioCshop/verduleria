# Verdulería El Chiri - MVP

Aplicación de escritorio en Python para la verdulería "El Chiri". MVP enfocado en:

- **Control de caja diaria**: apertura, ventas automáticas, ingresos/egresos manuales, cierre con resumen (esperado vs contado).
- **Ticket de compra visual**: al confirmar una venta se pide el monto con el que paga el cliente, se calcula el vuelto y se muestra el ticket en pantalla (sin impresión por ahora).
- **Productos con precio calculado**: el precio de venta se calcula como `precio de compra + (precio de compra × % de ganancia)`.

## Requisitos

- Python 3.10+ (recomendado)
- Tkinter (incluido con Python en Windows; en Ubuntu puede requerir instalación)

### Ubuntu / Debian

```bash
sudo apt install python3 python3-tk
```

### Windows

Instalar Python desde [python.org](https://www.python.org/downloads/) y asegurarse de marcar la opción de Tcl/Tk.

## Ejecutar

Desde la carpeta del proyecto:

```bash
python main.py
```

En algunos sistemas Linux:

```bash
python3 main.py
```

## Datos

La aplicación crea un archivo local `verduleria.db` (SQLite) en la carpeta del proyecto para guardar productos, ventas y movimientos de caja.

## Notas del MVP

- El ticket es **solo visual** (se muestra en pantalla). La impresión queda para una versión futura.
- No usa dependencias externas (solo librería estándar de Python).
- Funciona en Windows y Ubuntu.
