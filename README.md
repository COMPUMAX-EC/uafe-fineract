# UAFE alerts for Apache Fineract

🇬🇧 **English** · 🇪🇨 [Español](README.es.md)

> **1-minute case study**

**Business problem.** Ecuadorian savings cooperatives and *cajas de ahorro* must report to the **UAFE** (Ecuador's anti-money-laundering unit): every transaction of USD 10,000 or more, smaller ones by the same member that add up to it within 30 days (the RESU report), and unusual patterns such as cash split into pieces. [Apache Fineract](https://fineract.apache.org/) with the **Mifos X** interface runs the banking side well (members, savings, loans, accounting), but it doesn't know these Ecuadorian rules. Without them, someone has to read every movement by hand.

**Solution.** A small **add-on** that sits next to an untouched Fineract. Every night it reads the savings movements through Fineract's REST API with a **read-only** user, applies the UAFE rules and writes an **Excel workbook** of alerts for the cooperative's compliance officer (*oficial de cumplimiento*) to review.

```mermaid
flowchart LR
  C[Cashier] --> M[Mifos X] --> F[(Apache Fineract)]
  F -->|REST API, read-only| A[UAFE add-on<br/>python -m uafe]
  A --> X[Excel: Alertas · RESU · Para revisar]
  X --> O[Compliance officer reviews and decides]
  O --> U[UAFE]
```

**The machine finds, the person decides.** The add-on never writes to Fineract, never blocks a transaction and never sends anything to the UAFE. Filing stays with the cooperative.

## Rules

| Rule | Fires when | Goes to |
|---|---|---|
| `resu_individual` | A single deposit or withdrawal of USD 10,000 or more | RESU |
| `resu_acumulado` | One member's movements add up to USD 10,000 or more within 30 days, cash or not (one alert per streak) | RESU |
| `fraccionamiento` | 3 or more cash movements, each under the threshold, that together cross it within 7 days | Review (possible unusual-transaction report) |
| `retiro_alto` | A withdrawal above the cooperative's own limit (`UMBRAL_RETIRO_ALTO_CENTS`, default USD 2,000) | Review |

Amounts are handled in integer cents. Movements from the 30 days before the period are read too, because they count for the window sums. The thresholds follow the UAFE rules as published, so check the current resolutions on [uafe.gob.ec](https://www.uafe.gob.ec) before relying on them. The workbook is a **working list**, not the UAFE's official upload format.

## Try it without Fineract

```bash
python -m venv .venv && .venv/Scripts/activate   # on Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt pytest
pytest -q
python -m uafe --desde 2026-11-01 --hasta 2026-11-30 --movimientos ejemplos/movimientos-demo.json --salida alertas.xlsx
```

`ejemplos/movimientos-demo.json` holds fictitious movements that fire each rule once.

## Run it against Fineract

Create a Fineract user with read-only permissions, then:

```bash
export FINERACT_URL=https://your-fineract/fineract-provider/api/v1
export FINERACT_TENANT=default
export FINERACT_USUARIO=uafe-reader
export FINERACT_CLAVE=...            # from your secret store, never in the repo
python -m uafe --desde 2026-11-01 --hasta 2026-11-30 --salida alertas.xlsx
```

It reads `/paymenttypes` (the `isCashPayment` flag decides what counts as cash), `/savingsaccounts` and each account's transactions. Reversed transactions and interest postings are skipped. `FINERACT_VERIFICAR_SSL=0` is only for the [fineract-lab](https://github.com/COMPUMAX-EC/fineract-lab) self-signed certificate.

## What it shows

| Skill | Where |
|---|---|
| Ecuadorian AML domain (UAFE RESU, structuring) | `uafe/reglas.py` |
| Integration with an open-source core banking system | `uafe/fineract.py` (Fineract REST API, paging, payment types) |
| Testable design | Rules as pure functions; 12 tests with fictitious data |
| Security | Read-only user, credentials from the environment, TLS verified by default, URL scheme check, bandit and pip-audit in CI |
| CI | GitHub Actions: ruff, pytest, bandit, pip-audit and an end-to-end run on the example |

## Roadmap

1. **Now:** Excel workbook from Fineract (this repo).
2. A daily e-mail with the workbook, and loan repayments added to the movements.
3. A small 3-page web app (alerts, review one alert, monthly report) served next to an untouched Mifos X, with the officer's decisions stored in a Fineract *datatable*.
4. A CI test against a live Fineract from [fineract-lab](https://github.com/COMPUMAX-EC/fineract-lab).

## History

Until v0.1 this repo was a complete savings-fund API (members, savings, French/German loans, arrears). Fineract does all of that more completely, so v0.2 keeps only the part Fineract lacks: the UAFE rules. The earlier code is still in the git history.

## License

MIT. Fictitious data only: never put real member data in this repo.
