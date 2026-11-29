from datetime import date, timedelta

from uafe.reglas import Movimiento, revisar

HOY = date(2026, 11, 20)
_id = iter(range(1, 10_000))


def mov(socio, dolares, dias_atras=0, tipo="deposito", efectivo=True):
    return Movimiento(next(_id), socio, socio * 10, HOY - timedelta(days=dias_atras), tipo, int(dolares * 100), efectivo)


def reglas(movimientos, desde=None):
    return [a.regla for a in revisar(movimientos, desde)]


def test_resu_individual():
    assert reglas([mov(1, 10_000, efectivo=False)]) == ["resu_individual"]
    assert reglas([mov(1, 9_999.99, efectivo=False)]) == []


def test_resu_acumulado_una_alerta_por_racha():
    movimientos = [mov(2, 6000, 3, efectivo=False), mov(2, 4500, 2, efectivo=False), mov(2, 100, 1, efectivo=False)]
    assert reglas(movimientos) == ["resu_acumulado"]


def test_resu_acumulado_fuera_de_la_ventana_no_suma():
    assert reglas([mov(3, 6000, 31, efectivo=False), mov(3, 4500, 0, efectivo=False)]) == []


def test_fraccionamiento_en_efectivo():
    movimientos = [mov(4, 3900, 2), mov(4, 3800, 1), mov(4, 3700, 0)]
    assert reglas(movimientos) == ["resu_acumulado", "fraccionamiento"]


def test_fraccionamiento_no_cuenta_operaciones_que_no_son_efectivo():
    movimientos = [mov(5, 3900, 2, efectivo=False), mov(5, 3800, 1), mov(5, 3700, 0)]
    assert "fraccionamiento" not in reglas(movimientos)


def test_retiro_alto():
    assert reglas([mov(6, 2000, tipo="retiro", efectivo=False)]) == ["retiro_alto"]
    assert reglas([mov(6, 1999, tipo="retiro", efectivo=False)]) == []


def test_alertas_por_socio_separadas():
    assert reglas([mov(7, 6000, 1, efectivo=False), mov(8, 6000, 0, efectivo=False)]) == []


def test_historial_previo_suma_pero_no_genera_alertas():
    # El depósito de hace 10 días es historial: no genera su propia alerta, pero cuenta para la suma de 30 días
    historial = mov(9, 10_000, 10, efectivo=False)
    nuevo = mov(9, 500, 0, efectivo=False)
    assert reglas([historial, nuevo], desde=HOY - timedelta(days=5)) == []
    # Sin una alerta RESU previa en la ventana, la suma sí alerta
    assert reglas([mov(10, 9_600, 10, efectivo=False), mov(10, 500, 0, efectivo=False)], desde=HOY - timedelta(days=5)) == ["resu_acumulado"]
