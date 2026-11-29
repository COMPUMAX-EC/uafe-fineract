"""Uso: python -m uafe --desde 2026-11-01 --hasta 2026-11-30 --salida alertas.xlsx

Lee de Fineract los movimientos de ahorro del período (y los 30 días anteriores, que cuentan para las sumas), aplica las
reglas UAFE y guarda las alertas en un libro de Excel. Con --movimientos lee un archivo JSON de ejemplo en lugar de
Fineract.
"""

import argparse
import json
from datetime import date, timedelta
from pathlib import Path

from uafe import config, reporte
from uafe.fineract import ClienteFineract
from uafe.reglas import Movimiento, revisar


def _leer_json(ruta: Path) -> list[Movimiento]:
    datos = json.loads(ruta.read_text(encoding="utf-8"))
    return [Movimiento(**{**m, "fecha": date.fromisoformat(m["fecha"])}) for m in datos]


def main(argv: list[str] | None = None) -> int:
    hoy = date.today()
    p = argparse.ArgumentParser(prog="python -m uafe", description="Alertas UAFE a partir de los movimientos de Fineract")
    p.add_argument("--desde", type=date.fromisoformat, default=hoy.replace(day=1))
    p.add_argument("--hasta", type=date.fromisoformat, default=hoy)
    p.add_argument("--salida", type=Path, default=Path("alertas-uafe.xlsx"))
    p.add_argument("--movimientos", type=Path, help="archivo JSON con movimientos de ejemplo (en lugar de Fineract)")
    args = p.parse_args(argv)

    inicio = args.desde - timedelta(days=config.VENTANA_RESU_DIAS)
    if args.movimientos:
        movimientos = [m for m in _leer_json(args.movimientos) if inicio <= m.fecha <= args.hasta]
    else:
        movimientos = ClienteFineract.desde_entorno().movimientos(inicio, args.hasta)
    alertas = revisar(movimientos, desde=args.desde)
    reporte.escribir(alertas, args.salida)
    print(f"{len(movimientos)} movimientos revisados, {len(alertas)} alertas en {args.salida}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
