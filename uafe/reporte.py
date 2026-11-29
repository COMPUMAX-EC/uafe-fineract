"""Libro de Excel con las alertas, para que el oficial de cumplimiento las revise.

No es el formato oficial de carga de la UAFE: es la lista de trabajo previa a ese reporte.
"""

from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font

from uafe.reglas import Alerta

COLUMNAS = ["Fecha", "Socio (clientId)", "Movimiento", "Monto USD", "Regla", "Detalle", "Revisión", "Nota"]
REGLAS_RESU = {"resu_individual", "resu_acumulado"}


def _hoja(libro: Workbook, titulo: str, alertas: list[Alerta], primera: bool = False) -> None:
    hoja = libro.active if primera else libro.create_sheet()
    hoja.title = titulo
    hoja.append(COLUMNAS)
    for celda in hoja[1]:
        celda.font = Font(bold=True)
    for a in alertas:
        hoja.append([a.fecha, a.socio_id, a.movimiento_id, a.monto_cents / 100, a.regla, a.detalle, "Pendiente", ""])
    for fila in hoja.iter_rows(min_row=2, min_col=4, max_col=4):
        fila[0].number_format = "#,##0.00"
    hoja.freeze_panes = "A2"
    for letra, ancho in zip("ABCDEFGH", (12, 16, 12, 12, 18, 60, 12, 30), strict=True):
        hoja.column_dimensions[letra].width = ancho


def escribir(alertas: list[Alerta], ruta: Path) -> Path:
    libro = Workbook()
    _hoja(libro, "Alertas", alertas, primera=True)
    _hoja(libro, "RESU", [a for a in alertas if a.regla in REGLAS_RESU])
    _hoja(libro, "Para revisar", [a for a in alertas if a.regla not in REGLAS_RESU])
    libro.save(ruta)
    return ruta
