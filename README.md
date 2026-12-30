# Verdulería El Chiri - MVP

Aplicación de escritorio en Python para la verdulería "El Chiri". MVP enfocado en:

- **Control de caja diaria**: apertura, ventas automáticas, ingresos/egresos manuales, cierre con resumen (esperado vs contado).
- **Ticket de compra visual**: al confirmar una venta se pide el monto con el que paga el cliente, se calcula el vuelto y se muestra el ticket en pantalla (sin impresión por ahora).
- **Productos con precio calculado**: el precio de venta se calcula como `precio de compra + (precio de compra × % de ganancia)`.

## Requisitos

- Python 3.10+ (recomendado)
- PySide6 (Qt for Python)

### Ubuntu / Debian

```bash
sudo apt install python3 python3-pyside6.qtwidgets python3-pyside6.qtcore python3-pyside6.qtgui
```

También podés instalarlo con pip (si tenés pip disponible):

```bash
pip install PySide6
```

## Ejecutar

Desde la carpeta del proyecto:

```bash
python3 main.py
```

En Windows (con Python instalado):

```bash
python main.py
```

## Datos

La aplicación crea un archivo local `verduleria.db` (SQLite) en la carpeta del proyecto para guardar productos, ventas y movimientos de caja.

## Notas del MVP

- El ticket es **solo visual** (se muestra en pantalla). La impresión queda para una versión futura.
- La interfaz usa **PySide6 (Qt)**.
- Funciona en Windows y Ubuntu.

## Generar instalador en Windows

En una PC con Windows (Python 3.10+ instalado):

1. Clonar/copiar el proyecto.
2. Ejecutar `build_windows.bat` (instala dependencias y genera el ejecutable con PyInstaller).
3. El ejecutable queda en `dist\VerduleriaElChiri\VerduleriaElChiri.exe`.

Para crear un instalador (Setup .exe) con Inno Setup:

1. Instalar [Inno Setup](https://jrsoftware.org/isinfo.php).
2. Abrir `installer_windows.iss` y compilar.
3. El instalador queda en `dist\installer\VerduleriaElChiri-Setup.exe`.

Nota: la base de datos `verduleria.db` se crea junto al ejecutable al iniciar la app.
