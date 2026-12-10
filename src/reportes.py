"""Reportes de la tienda: inventario, ventas y mas vendidos."""

import gestor

STOCK_MINIMO = 5  # por debajo de este numero se considera stock bajo


def formatear_dinero(monto):
    """Da formato de dinero a un numero: 12.5 -> "$12.5"."""
    return "$" + str(round(monto, 2))


def productos_stock_bajo():
    """Regresa la lista de productos con stock por debajo del minimo."""
    return [
        producto
        for producto in gestor.INVENTARIO.values()
        if producto["stock"] < STOCK_MINIMO
    ]


def reporte_inventario():
    """Arma el reporte del inventario, lo imprime y lo regresa como texto."""
    s = "===== INVENTARIO =====\n"
    valor_total = 0
    for p in gestor.INVENTARIO.values():
        linea = p["codigo"] + " | " + p["nombre"] + " | "
        linea = linea + formatear_dinero(p["precio"]) + " | stock: " + str(p["stock"])
        if p["stock"] < STOCK_MINIMO:
            linea = linea + "  <-- STOCK BAJO"
        s = s + linea + "\n"
        valor_total = valor_total + p["precio"] * p["stock"]
    s = s + "Valor total del inventario: " + formatear_dinero(valor_total) + "\n"
    print(s)
    return s


def total_vendido():
    """Suma el total (con IVA) de todas las ventas registradas."""
    t = 0
    for v in gestor.VENTAS:
        t = t + v["total"]
    return round(t, 2)


def mas_vendidos(n=3):
    """Regresa los n productos mas vendidos como lista de (codigo, unidades)."""
    unidades_por_codigo = {}
    for v in gestor.VENTAS:
        if v["codigo"] in unidades_por_codigo:
            unidades_por_codigo[v["codigo"]] += v["cantidad"]
        else:
            unidades_por_codigo[v["codigo"]] = v["cantidad"]
    ranking = list(unidades_por_codigo.items())
    # ordenamiento de burbuja (TODO: algun dia usar sorted)
    for i in range(len(ranking)):
        for j in range(0, len(ranking) - i - 1):
            if ranking[j][1] < ranking[j + 1][1]:
                anterior = ranking[j]
                ranking[j] = ranking[j + 1]
                ranking[j + 1] = anterior
    return ranking[0:n]


def resumen_ventas():
    """Arma el resumen de ventas del dia, lo imprime y lo regresa."""
    s = "===== RESUMEN DE VENTAS =====\n"
    t = 0
    for v in gestor.VENTAS:
        s = s + "Folio " + str(v["folio"]) + ": " + v["nombre"]
        s = s + " x" + str(v["cantidad"]) + " = " + formatear_dinero(v["total"]) + "\n"
        t = t + v["total"]
    s = s + "Numero de ventas: " + str(len(gestor.VENTAS)) + "\n"
    s = s + "Total del dia: " + formatear_dinero(t) + "\n"
    print(s)
    return s

