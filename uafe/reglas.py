"""Reglas de alertas UAFE como funciones puras: reciben movimientos y devuelven alertas, sin base de datos.

Las alertas son para que el oficial de cumplimiento las revise. El complemento no envía nada a la UAFE ni bloquea
ninguna operación.
"""

from collections import defaultdict
from dataclasses import dataclass
from datetime import date, timedelta

from uafe import config


@dataclass(frozen=True)
class Movimiento:
    id: int
    socio_id: int
    cuenta_id: int
    fecha: date
    tipo: str  # "deposito" o "retiro"
    monto_cents: int
    efectivo: bool


@dataclass(frozen=True)
class Alerta:
    regla: str  # resu_individual, resu_acumulado, fraccionamiento o retiro_alto
    socio_id: int
    fecha: date
    movimiento_id: int
    monto_cents: int
    detalle: str


def _en_ventana(fecha: date, hasta: date, dias: int) -> bool:
    # Ventana de `dias` días que termina en `hasta`, inclusive
    return hasta - timedelta(days=dias - 1) <= fecha <= hasta


def revisar(movimientos: list[Movimiento], desde: date | None = None) -> list[Alerta]:
    """Revisa los movimientos en orden de fecha y devuelve las alertas de los que ocurrieron desde `desde`.

    Pase también los movimientos de los 30 días anteriores a `desde`: cuentan para las sumas de las ventanas, pero no
    generan alertas propias.
    """
    umbral = config.UMBRAL_UAFE_CENTS
    historial: dict[int, list[Movimiento]] = defaultdict(list)
    ultima_resu: dict[int, date] = {}
    alertas: list[Alerta] = []

    for m in sorted(movimientos, key=lambda x: (x.fecha, x.id)):
        previos = historial[m.socio_id]
        previos.append(m)
        reglas: list[tuple[str, str]] = []

        if m.monto_cents >= umbral:
            reglas.append(("resu_individual", f"{m.tipo} desde USD 10.000: va al RESU de la UAFE"))
        else:
            total = sum(x.monto_cents for x in previos if _en_ventana(x.fecha, m.fecha, config.VENTANA_RESU_DIAS))
            # Una alerta por racha: si ya hubo una alerta RESU en la ventana, el movimiento nuevo solo se suma al reporte
            reciente = m.socio_id in ultima_resu and _en_ventana(ultima_resu[m.socio_id], m.fecha, config.VENTANA_RESU_DIAS)
            if total >= umbral and not reciente:
                reglas.append(("resu_acumulado", f"Operaciones de {config.VENTANA_RESU_DIAS} días suman USD 10.000 o más: van al RESU"))
            if m.efectivo:
                # Fraccionamiento: varias operaciones en efectivo bajo el umbral que juntas lo superan en pocos días.
                # Es una señal para revisar (posible reporte de operación sospechosa), no un reporte automático
                efectivo = [x for x in previos if x.efectivo and x.monto_cents < umbral and _en_ventana(x.fecha, m.fecha, config.FRACC_VENTANA_DIAS)]
                suma = sum(x.monto_cents for x in efectivo)
                if len(efectivo) >= config.FRACC_MIN_OPERACIONES and suma >= umbral > suma - m.monto_cents:
                    reglas.append(
                        ("fraccionamiento", f"{len(efectivo)} operaciones en efectivo bajo el umbral en {config.FRACC_VENTANA_DIAS} días superan USD 10.000")
                    )
        if m.tipo == "retiro" and m.monto_cents >= config.UMBRAL_RETIRO_ALTO_CENTS:
            reglas.append(("retiro_alto", "Retiro mayor al umbral de la cooperativa"))

        if any(r in ("resu_individual", "resu_acumulado") for r, _ in reglas):
            ultima_resu[m.socio_id] = m.fecha
        if desde is None or m.fecha >= desde:
            alertas.extend(Alerta(r, m.socio_id, m.fecha, m.id, m.monto_cents, d) for r, d in reglas)
    return alertas
