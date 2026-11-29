"""Lectura de movimientos de ahorro desde la API REST de Apache Fineract (solo GET: el complemento nunca escribe)."""

import base64
import json
import ssl
import urllib.request
from datetime import date
from decimal import Decimal

from uafe import config
from uafe.reglas import Movimiento

PAGINA = 200


class ClienteFineract:
    def __init__(self, url: str, tenant: str, usuario: str, clave: str, verificar_ssl: bool = True):
        if not usuario or not clave:
            raise ValueError("Defina FINERACT_USUARIO y FINERACT_CLAVE (un usuario de solo lectura)")
        self.url = url.rstrip("/")
        self.cabeceras = {
            "Authorization": "Basic " + base64.b64encode(f"{usuario}:{clave}".encode()).decode(),
            "Fineract-Platform-TenantId": tenant,
            "Accept": "application/json",
        }
        # Sin verificación solo en el laboratorio, que usa un certificado autofirmado
        self.ssl = ssl.create_default_context() if verificar_ssl else ssl._create_unverified_context()  # noqa: S323  # nosec B323

    @classmethod
    def desde_entorno(cls) -> "ClienteFineract":
        return cls(config.FINERACT_URL, config.FINERACT_TENANT, config.FINERACT_USUARIO, config.FINERACT_CLAVE, config.FINERACT_VERIFICAR_SSL)

    def get(self, ruta: str):
        if not self.url.startswith(("https://", "http://")):
            raise ValueError("FINERACT_URL debe empezar con https://")
        # Esquema validado arriba: solo http(s), nunca file://
        req = urllib.request.Request(self.url + ruta, headers=self.cabeceras, method="GET")  # noqa: S310
        with urllib.request.urlopen(req, context=self.ssl, timeout=60) as r:  # noqa: S310  # nosec B310
            return json.loads(r.read())

    def cuentas_de_ahorro(self) -> list[dict]:
        cuentas, offset = [], 0
        while True:
            pagina = self.get(f"/savingsaccounts?offset={offset}&limit={PAGINA}")
            items = pagina.get("pageItems", [])
            cuentas.extend(items)
            offset += len(items)
            if not items or offset >= pagina.get("totalFilteredRecords", 0):
                return cuentas

    def movimientos(self, desde: date, hasta: date) -> list[Movimiento]:
        """Depósitos y retiros de ahorro entre `desde` y `hasta`, inclusive, sin los reversados."""
        tipos_efectivo = tipos_de_pago_en_efectivo(self.get("/paymenttypes"))
        resultado = []
        for cuenta in self.cuentas_de_ahorro():
            detalle = self.get(f"/savingsaccounts/{cuenta['id']}?associations=transactions")
            resultado.extend(convertir_cuenta(detalle, tipos_efectivo, desde, hasta))
        return resultado


def tipos_de_pago_en_efectivo(tipos: list[dict]) -> set[int]:
    return {t["id"] for t in tipos if t.get("isCashPayment")}


def _fecha(valor) -> date:
    # Fineract devuelve las fechas como [año, mes, día]
    return date(*valor[:3]) if isinstance(valor, list) else date.fromisoformat(valor)


def _cents(monto) -> int:
    return int((Decimal(str(monto)) * 100).quantize(Decimal(1)))


def convertir_cuenta(cuenta: dict, tipos_efectivo: set[int], desde: date, hasta: date) -> list[Movimiento]:
    movimientos = []
    for t in cuenta.get("transactions", []):
        tipo = t.get("transactionType", {})
        if t.get("reversed") or not (tipo.get("deposit") or tipo.get("withdrawal")):
            continue
        fecha = _fecha(t["date"])
        if not desde <= fecha <= hasta:
            continue
        pago = (t.get("paymentDetailData") or {}).get("paymentType") or {}
        movimientos.append(
            Movimiento(
                id=t["id"],
                socio_id=cuenta["clientId"],
                cuenta_id=cuenta["id"],
                fecha=fecha,
                tipo="deposito" if tipo.get("deposit") else "retiro",
                monto_cents=_cents(t["amount"]),
                efectivo=pago.get("id") in tipos_efectivo,
            )
        )
    return movimientos
