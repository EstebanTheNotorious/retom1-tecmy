"""Modulo principal del gestor de inventario y ventas de "La Esquina".

Aqui vive casi toda la logica del negocio. Historicamente este archivo
lo fueron parchando varias personas, asi que hay de todo un poco.
"""

from datetime import datetime
from typing import Any

# Un producto o una venta se guardan como diccionarios (asi se guardan en JSON)
Producto = dict[str, Any]
Venta = dict[str, Any]

# ---------------------------------------------------------------
# Reglas de negocio (precios, descuentos e impuestos)
# ---------------------------------------------------------------
TASA_IVA = 0.16
UMBRAL_DESCUENTO_ALTO = 1000
TASA_DESCUENTO_ALTO = 0.10
UMBRAL_DESCUENTO_MEDIO = 500
TASA_DESCUENTO_MEDIO = 0.05
PREFIJO_VIP = "VIP"
MONTO_MINIMO_VIP = 200
TASA_DESCUENTO_VIP = 0.02

# ---------------------------------------------------------------
# Estado global de la aplicacion (inventario, ventas y contadores)
# ---------------------------------------------------------------
INVENTARIO: dict[str, Producto] = {}
VENTAS: list[Venta] = []
contador_ventas: int = 0
ultimo_error: str = ""


def reiniciar_sistema() -> None:
    """Borra todo el estado del sistema (inventario, ventas y folios)."""
    global contador_ventas, ultimo_error
    INVENTARIO.clear()
    VENTAS.clear()
    contador_ventas = 0
    ultimo_error = ""


def agregarProducto(codigo: str, nombre: str, precio: float, stock: int) -> bool:
    """Valida los datos y da de alta un producto en el inventario."""
    global ultimo_error
    if codigo is None or codigo == "":
        ultimo_error = "codigo vacio"
        return False
    if codigo in INVENTARIO:
        ultimo_error = "el producto ya existe"
        return False
    if precio <= 0:
        ultimo_error = "precio invalido"
        return False
    if stock < 0:
        ultimo_error = "stock invalido"
        return False
    INVENTARIO[codigo] = {
        "codigo": codigo,
        "nombre": nombre,
        "precio": precio,
        "stock": stock,
    }
    return True


def eliminar_producto(codigo: str) -> bool:
    """Quita un producto del inventario. Regresa False si no existe."""
    global ultimo_error
    if codigo in INVENTARIO:
        del INVENTARIO[codigo]
        return True
    ultimo_error = "producto no existe"
    return False


def actualizar_stock(codigo: str, cantidad: int) -> bool:
    """Suma unidades al stock (o resta si la cantidad es negativa)."""
    global ultimo_error
    if codigo not in INVENTARIO:
        ultimo_error = "producto no existe"
        return False
    nuevo_stock = INVENTARIO[codigo]["stock"] + cantidad
    if nuevo_stock < 0:
        ultimo_error = "el stock no puede quedar negativo"
        return False
    INVENTARIO[codigo]["stock"] = nuevo_stock
    return True


def buscarProducto(texto: str) -> list[Producto]:
    """Busca productos cuyo nombre contenga el texto (sin importar mayusculas)."""
    texto = texto.lower()
    return [p for p in INVENTARIO.values() if texto in p["nombre"].lower()]


def descuento_por_volumen(subtotal: float) -> float:
    """Descuento segun el monto de la compra (10 %, 5 % o nada)."""
    if subtotal >= UMBRAL_DESCUENTO_ALTO:
        return subtotal * TASA_DESCUENTO_ALTO
    if subtotal >= UMBRAL_DESCUENTO_MEDIO:
        return subtotal * TASA_DESCUENTO_MEDIO
    return 0


def es_cliente_vip(cliente: str | None) -> bool:
    """Los clientes cuyo codigo empieza con VIP tienen descuento extra."""
    return bool(cliente) and cliente.startswith(PREFIJO_VIP)


def calcular_importes(
    precio: float, cantidad: int, cliente: str | None = ""
) -> dict[str, float]:
    """Calcula subtotal, descuento, IVA y total de una compra.

    El extra VIP solo aplica si la compra, ya con el descuento por
    volumen, pasa de MONTO_MINIMO_VIP. El orden de las operaciones se
    conserva igual que antes para no alterar los redondeos.
    """
    subtotal = precio * cantidad
    descuento = descuento_por_volumen(subtotal)
    if es_cliente_vip(cliente) and subtotal - descuento > MONTO_MINIMO_VIP:
        descuento = descuento + subtotal * TASA_DESCUENTO_VIP
    base = subtotal - descuento
    impuesto = base * TASA_IVA
    return {
        "subtotal": subtotal,
        "descuento": descuento,
        "impuesto": impuesto,
        "total": round(base + impuesto, 2),
    }


def validar_venta(codigo: str | None, cantidad: int | None) -> str:
    """Regresa el motivo por el que la venta no procede, o "" si es valida."""
    if codigo is None or codigo == "":
        return "codigo vacio"
    if codigo not in INVENTARIO:
        return "producto no existe"
    if cantidad is None or cantidad <= 0:
        return "cantidad invalida"
    if INVENTARIO[codigo]["stock"] < cantidad:
        return "stock insuficiente"
    return ""


def armar_ticket(venta: Venta) -> str:
    """Arma el ticket en texto plano que se le entrega al cliente."""
    ticket = "TIENDA LA ESQUINA\n"
    ticket += "----------------------------\n"
    ticket += "Folio: " + str(venta["folio"]) + "\n"
    ticket += venta["nombre"] + " x" + str(venta["cantidad"]) + "\n"
    ticket += "Subtotal: $" + str(venta["subtotal"]) + "\n"
    if venta["descuento"] > 0:
        ticket += "Descuento: -$" + str(venta["descuento"]) + "\n"
    ticket += "IVA: $" + str(venta["impuesto"]) + "\n"
    ticket += "TOTAL: $" + str(venta["total"]) + "\n"
    return ticket


def registrar_venta(
    codigo: str, cantidad: int, cliente: str = ""
) -> Venta | None:
    """Registra una venta: valida, cobra, descuenta stock y genera el ticket.

    Regresa el registro de la venta, o None si no procede (el motivo
    queda en ultimo_error).
    """
    global contador_ventas, ultimo_error
    error = validar_venta(codigo, cantidad)
    if error:
        ultimo_error = error
        return None
    producto = INVENTARIO[codigo]
    importes = calcular_importes(producto["precio"], cantidad, cliente)
    producto["stock"] -= cantidad
    contador_ventas += 1
    venta = {
        "folio": contador_ventas,
        "codigo": codigo,
        "nombre": producto["nombre"],
        "cantidad": cantidad,
        "subtotal": round(importes["subtotal"], 2),
        "descuento": round(importes["descuento"], 2),
        "impuesto": round(importes["impuesto"], 2),
        "total": importes["total"],
        "cliente": cliente,
        "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }
    venta["ticket"] = armar_ticket(venta)
    VENTAS.append(venta)
    return venta


def cotizar(codigo: str, cantidad: int | None) -> float | None:
    """Calcula cuanto costaria una compra sin registrar la venta."""
    global ultimo_error
    if codigo not in INVENTARIO:
        ultimo_error = "producto no existe"
        return None
    if cantidad is None or cantidad <= 0:
        ultimo_error = "cantidad invalida"
        return None
    return calcular_importes(INVENTARIO[codigo]["precio"], cantidad)["total"]
