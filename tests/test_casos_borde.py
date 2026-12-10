"""Pruebas adicionales de casos borde (agregadas durante el reto).

Se escribieron ANTES de refactorizar el calculo de precios, contra el codigo
original, para fijar su comportamiento en los limites de las reglas de
negocio. Los archivos de prueba originales no se modificaron.
"""

import almacen
import gestor


def _alta(precio, stock=100):
    assert gestor.agregarProducto("A1", "Producto", precio, stock)


def test_descuento_empieza_justo_en_500():
    # 499 -> sin descuento; 500 -> 5 %
    _alta(499.0)
    assert gestor.cotizar("A1", 1) == 578.84
    gestor.reiniciar_sistema()
    _alta(100.0)
    assert gestor.cotizar("A1", 5) == 551.0


def test_descuento_alto_empieza_justo_en_1000():
    # 10 x $100 = $1000 -> 10 % -> $900 + IVA = $1044
    _alta(100.0)
    assert gestor.registrar_venta("A1", 10)["total"] == 1044.0


def test_vip_no_aplica_si_la_base_es_exactamente_200():
    # 2 x $100 = $200, sin descuento por volumen; 200 no es > 200
    _alta(100.0)
    venta = gestor.registrar_venta("A1", 2, "VIP001")
    assert venta["descuento"] == 0
    assert venta["total"] == 232.0


def test_vip_aplica_apenas_arriba_de_200_y_distingue_mayusculas():
    _alta(201.0)
    assert gestor.registrar_venta("A1", 1, "VIP")["descuento"] == 4.02
    # el prefijo es sensible a mayusculas: "vip" no es cliente VIP
    assert gestor.registrar_venta("A1", 1, "vip007")["descuento"] == 0


def test_ticket_muestra_descuento_solo_cuando_existe():
    _alta(100.0)
    con_descuento = gestor.registrar_venta("A1", 6)["ticket"]
    sin_descuento = gestor.registrar_venta("A1", 1)["ticket"]
    assert "Descuento: -$30.0" in con_descuento
    assert con_descuento.startswith("TIENDA LA ESQUINA\n")
    assert "Descuento" not in sin_descuento


def test_cargar_json_corrupto_regresa_false(tmp_path):
    ruta = tmp_path / "corrupto.json"
    ruta.write_text("{esto no es json", encoding="utf-8")
    assert almacen.cargar_datos(str(ruta)) is False
    assert gestor.ultimo_error == "archivo corrupto"
