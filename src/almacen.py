"""Persistencia del gestor: carga y guardado de datos en JSON."""

import json
import os

import gestor


def guardar_datos(ruta):
    """Guarda el inventario, las ventas y el folio actual en un JSON."""
    datos = {}
    datos["inventario"] = gestor.INVENTARIO
    datos["ventas"] = gestor.VENTAS
    datos["contador"] = gestor.contador_ventas
    f = open(ruta, "w", encoding="utf-8")
    json.dump(datos, f, indent=2, ensure_ascii=False)
    f.close()
    return True


def cargar_datos(ruta):
    """Lee el archivo JSON y deja los datos en el estado global.

    Regresa False si el archivo no existe o esta corrupto.
    """
    if not os.path.exists(ruta):
        gestor.ultimo_error = "el archivo no existe"
        return False
    f = open(ruta, "r", encoding="utf-8")
    try:
        datos = json.load(f)
    except Exception:
        f.close()
        gestor.ultimo_error = "archivo corrupto"
        return False
    f.close()
    gestor.INVENTARIO.clear()
    for codigo, producto in datos["inventario"].items():
        gestor.INVENTARIO[codigo] = producto
    gestor.VENTAS.clear()
    for venta in datos["ventas"]:
        gestor.VENTAS.append(venta)
    gestor.contador_ventas = datos.get("contador", 0)
    return True


def existe_archivo(ruta):
    """Indica si ya existe el archivo de datos."""
    if os.path.exists(ruta):
        return True
    else:
        return False
