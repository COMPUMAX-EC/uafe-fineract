from datetime import date

import pytest

from uafe.fineract import ClienteFineract, convertir_cuenta, tipos_de_pago_en_efectivo

# Respuestas con la forma de la API de Fineract y datos ficticios
TIPOS_DE_PAGO = [{"id": 1, "name": "Efectivo", "isCashPayment": True}, {"id": 2, "name": "Transferencia", "isCashPayment": False}]
CUENTA = {
    "id": 31,
    "clientId": 7,
    "transactions": [
        {"id": 1, "transactionType": {"deposit": True}, "date": [2026, 11, 3], "amount": 3900.5, "paymentDetailData": {"paymentType": {"id": 1}}},
        {"id": 2, "transactionType": {"withdrawal": True}, "date": [2026, 11, 4], "amount": 120, "paymentDetailData": {"paymentType": {"id": 2}}},
        {"id": 3, "transactionType": {"deposit": True}, "date": [2026, 11, 5], "amount": 50, "reversed": True},
        {"id": 4, "transactionType": {"interestPosting": True}, "date": [2026, 11, 30], "amount": 1.25},
        {"id": 5, "transactionType": {"deposit": True}, "date": [2026, 10, 1], "amount": 10},
    ],
}


def test_convierte_depositos_y_retiros_del_periodo():
    efectivo = tipos_de_pago_en_efectivo(TIPOS_DE_PAGO)
    movimientos = convertir_cuenta(CUENTA, efectivo, date(2026, 11, 1), date(2026, 11, 30))
    assert [(m.id, m.tipo, m.monto_cents, m.efectivo) for m in movimientos] == [(1, "deposito", 390050, True), (2, "retiro", 12000, False)]
    assert {m.socio_id for m in movimientos} == {7}


def test_cliente_exige_credenciales_y_https():
    with pytest.raises(ValueError):
        ClienteFineract("https://fineract.example/api/v1", "default", "", "")
    with pytest.raises(ValueError):
        ClienteFineract("file:///etc/passwd", "default", "lector", "clave").get("/paymenttypes")


def test_pagina_las_cuentas(monkeypatch):
    cliente = ClienteFineract("https://fineract.example/api/v1", "default", "lector", "clave")
    paginas = {0: {"totalFilteredRecords": 3, "pageItems": [{"id": 1}, {"id": 2}]}, 2: {"totalFilteredRecords": 3, "pageItems": [{"id": 3}]}}
    monkeypatch.setattr(cliente, "get", lambda ruta: paginas[int(ruta.split("offset=")[1].split("&")[0])])
    assert [c["id"] for c in cliente.cuentas_de_ahorro()] == [1, 2, 3]
