# Alertas UAFE para Apache Fineract

🇬🇧 [English](README.md) · 🇪🇨 **Español**

> **Caso de estudio en 1 minuto**

**Problema.** Las cooperativas de ahorro y crédito y las cajas de ahorro de Ecuador deben reportar a la **UAFE**: cada operación desde USD 10.000, las de un mismo socio que juntas llegan a ese valor en 30 días (el RESU), y patrones inusuales como el efectivo fraccionado. [Apache Fineract](https://fineract.apache.org/) con la interfaz **Mifos X** resuelve bien la parte bancaria (socios, ahorro, crédito, contabilidad), pero no conoce estas reglas ecuatorianas. Sin ellas, alguien tiene que revisar cada movimiento a mano.

**Solución.** Un **complemento** pequeño que funciona junto a un Fineract sin modificar. Cada noche lee los movimientos de ahorro por la API REST de Fineract con un usuario de **solo lectura**, aplica las reglas UAFE y genera un **libro de Excel** con las alertas para que el oficial de cumplimiento las revise.

```mermaid
flowchart LR
  C[Cajero] --> M[Mifos X] --> F[(Apache Fineract)]
  F -->|API REST, solo lectura| A[Complemento UAFE<br/>python -m uafe]
  A --> X[Excel: Alertas · RESU · Para revisar]
  X --> O[El oficial de cumplimiento revisa y decide]
  O --> U[UAFE]
```

**La máquina encuentra, la persona decide.** El complemento nunca escribe en Fineract, nunca bloquea una operación y nunca envía nada a la UAFE. El reporte sigue siendo responsabilidad de la cooperativa.

## Reglas

| Regla | Se activa cuando | Va a |
|---|---|---|
| `resu_individual` | Un depósito o retiro desde USD 10.000 | RESU |
| `resu_acumulado` | Los movimientos de un socio suman USD 10.000 o más en 30 días, en efectivo o no (una alerta por racha) | RESU |
| `fraccionamiento` | 3 o más movimientos en efectivo, cada uno bajo el umbral, que juntos lo superan en 7 días | Revisión (posible reporte de operación inusual) |
| `retiro_alto` | Un retiro mayor al límite propio de la cooperativa (`UMBRAL_RETIRO_ALTO_CENTS`, por defecto USD 2.000) | Revisión |

Los montos se manejan en centavos enteros. También se leen los movimientos de los 30 días anteriores al período, porque cuentan para las sumas. Los umbrales siguen las reglas publicadas por la UAFE: verifique las resoluciones vigentes en [uafe.gob.ec](https://www.uafe.gob.ec) antes de confiar en ellos. El libro es una **lista de trabajo**, no el formato oficial de carga de la UAFE.

## Pruébelo sin Fineract

```bash
python -m venv .venv && .venv/Scripts/activate   # en Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt pytest
pytest -q
python -m uafe --desde 2026-11-01 --hasta 2026-11-30 --movimientos ejemplos/movimientos-demo.json --salida alertas.xlsx
```

`ejemplos/movimientos-demo.json` tiene movimientos ficticios que activan cada regla una vez.

## Úselo con Fineract

Cree en Fineract un usuario con permisos de solo lectura y luego:

```bash
export FINERACT_URL=https://su-fineract/fineract-provider/api/v1
export FINERACT_TENANT=default
export FINERACT_USUARIO=lector-uafe
export FINERACT_CLAVE=...            # desde su gestor de secretos, nunca en el repositorio
python -m uafe --desde 2026-11-01 --hasta 2026-11-30 --salida alertas.xlsx
```

Lee `/paymenttypes` (la marca `isCashPayment` decide qué cuenta como efectivo), `/savingsaccounts` y las transacciones de cada cuenta. Omite las transacciones reversadas y los abonos de interés. `FINERACT_VERIFICAR_SSL=0` es solo para el certificado autofirmado de [fineract-lab](https://github.com/COMPUMAX-EC/fineract-lab).

## Hoja de ruta

1. **Ahora:** libro de Excel desde Fineract (este repositorio).
2. Envío diario del libro por correo, y pagos de crédito incluidos en los movimientos.
3. Una aplicación web de 3 páginas (alertas, revisión de una alerta, reporte mensual) junto a un Mifos X sin modificar, con las decisiones del oficial guardadas en una *datatable* de Fineract.
4. Una prueba en CI contra un Fineract real de [fineract-lab](https://github.com/COMPUMAX-EC/fineract-lab).

## Historia

Hasta la v0.1 este repositorio era una API completa de caja de ahorro (socios, ahorro, crédito francés y alemán, mora). Fineract hace todo eso de forma más completa, así que la v0.2 conserva solo lo que a Fineract le falta: las reglas UAFE. El código anterior sigue en el historial de git.

## Licencia

MIT. Solo datos ficticios: nunca ponga datos reales de socios en este repositorio.
