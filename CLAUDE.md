# CLAUDE.md — Gestor de inventario "La Esquina"

## Qué es este proyecto

Aplicación de consola en Python (3.10+) para una tienda pequeña: alta de
productos, ventas con descuentos e IVA, cotizaciones, alertas de stock bajo,
reporte de más vendidos y persistencia en JSON.

El objetivo de este repositorio es un **reto de refactorización**: mejorar la
calidad del código **sin cambiar su comportamiento observable**.

## Mapa de módulos (`src/`)

| Archivo | Responsabilidad |
|---------|-----------------|
| `gestor.py` | Lógica de negocio: productos, ventas, cotizaciones. Contiene el estado global (`INVENTARIO`, `VENTAS`, contador de folios, `ultimo_error`). |
| `almacen.py` | Guardar y cargar el estado en un archivo JSON. |
| `reportes.py` | Reportes de inventario, ventas, más vendidos y stock bajo. |
| `main.py` | Menú interactivo (entrada/salida por consola). |

Los módulos se importan entre sí sin paquete (`import gestor`); los tests
agregan `src/` al `sys.path` desde `tests/conftest.py`.

## Comandos

```bash
pytest              # suite completa (debe pasar SIEMPRE)
ruff check src      # linter; la meta final es 0 errores
cd src && python main.py   # app interactiva (opcional)
```

En Windows el entorno virtual está en `.venv\Scripts\`. Si `pytest` o `ruff`
no aparecen en el PATH, usar `.venv/Scripts/python -m pytest` y
`.venv/Scripts/ruff check src`. Nunca dar un cambio por bueno sin correr ambos.

## Reglas obligatorias

1. **No modificar** nada existente en `tests/` ni `pyproject.toml`. Si un test
   falla, el error está en el código de `src/`, no en el test.
2. Una refactorización a la vez. Después de cada una: `pytest` y
   `ruff check src`. No avanzar con tests en rojo.
3. El comportamiento observable no cambia: mismos valores de retorno, mismos
   textos impresos, mismo formato del ticket y del JSON.
4. No agregar dependencias nuevas.
5. **No silenciar el linter** con `# noqa` ni cambiando `pyproject.toml`:
   cada aviso de ruff se corrige en el código.
6. Cambios pequeños y revisables: si una petición abarca varias
   refactorizaciones, proponer el orden y hacerlas una por una.

## API pública que los tests usan (no renombrar ni cambiar firma)

- `gestor.agregarProducto`, `gestor.buscarProducto` (se quedan en camelCase,
  ya están exentas en `pyproject.toml`).
- `gestor.reiniciar_sistema`, `eliminar_producto`, `actualizar_stock`,
  `registrar_venta`, `cotizar`.
- `gestor.INVENTARIO` (dict) y `gestor.VENTAS` (list): los tests los leen
  directamente, así que deben seguir siendo variables de módulo.
- `gestor.ultimo_error` y sus mensajes de texto.
- `almacen.guardar_datos`, `almacen.cargar_datos` y la clave `"contador"`
  del JSON (compatibilidad con `datos_ejemplo.json`).
- `reportes.productos_stock_bajo`, `reporte_inventario`, `total_vendido`,
  `mas_vendidos`.

## Cuidado con los decimales

Un test compara `cotizar(...)` con el total de `registrar_venta(...)` con `==`.
No reordenar las operaciones de dinero ni mover los `round()`: mismo orden,
mismo resultado.

## Convenciones de código

- PEP 8, líneas de máximo 88 caracteres (configurado en `pyproject.toml`).
- `snake_case` para funciones y variables, `MAYUSCULAS` para constantes.
- Nombres de dominio en español y descriptivos (`subtotal`, `producto`),
  nunca `temp2`, `aux`, `x`.
- Archivos siempre con `with open(...)`.
- Funciones cortas, con una sola responsabilidad y complejidad ≤ 10.
- Preferir cláusulas de guarda (`return` temprano) sobre `if` anidados.

### Ejemplo de estilo esperado

Antes:

```python
def f(x):
    if x is not None:
        if x > 0:
            return x * 0.16
    return 0
```

Después:

```python
TASA_IVA = 0.16

def calcular_iva(monto: float | None) -> float:
    if monto is None or monto <= 0:
        return 0
    return monto * TASA_IVA
```
