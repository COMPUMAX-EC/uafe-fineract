from pathlib import Path

from openpyxl import load_workbook

from uafe.__main__ import main

EJEMPLO = Path(__file__).parent.parent / "ejemplos" / "movimientos-demo.json"


def test_cli_con_el_ejemplo_escribe_el_libro(tmp_path, capsys):
    salida = tmp_path / "alertas.xlsx"
    assert main(["--desde", "2026-11-01", "--hasta", "2026-11-30", "--movimientos", str(EJEMPLO), "--salida", str(salida)]) == 0
    libro = load_workbook(salida)
    assert libro.sheetnames == ["Alertas", "RESU", "Para revisar"]
    reglas = sorted(fila[4] for fila in libro["Alertas"].iter_rows(min_row=2, values_only=True))
    assert reglas == ["fraccionamiento", "resu_acumulado", "resu_individual", "retiro_alto"]
    assert libro["RESU"].max_row == 3  # encabezado + 2 alertas RESU
    assert "4 alertas" in capsys.readouterr().out
