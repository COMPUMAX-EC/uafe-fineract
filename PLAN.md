# Project plan

| | |
|---|---|
| **Target sector** | Banking and fintech (banks, cooperatives, digital payments) |
| **Segment** | A (the plan's only segment) |
| **Allocated effort** | 14% of project time (within the 50% for banking and fintech) |
| **Horizon** | 9 Nov 2026 → 31 Jan 2027 |

## Who it is designed for

Savings cooperatives and *cajas de ahorro* that run (or plan to run) Apache Fineract with Mifos X, and the IT and compliance teams of larger cooperatives that need UAFE alerts on top of their core.

## Goals

Refocused on 2026-11-28 (issue #7): Fineract does the banking, this repo does only the UAFE rules.

**By 31 Dec 2026**
- [x] UAFE rules as pure functions, read from Fineract's REST API, with an Excel workbook for the compliance officer
- [ ] Loan repayments included in the movements, and a daily e-mail with the workbook
- [ ] CI test against a live Fineract from fineract-lab (seeded movements that fire each rule)

**By 31 Jan 2027**
- [ ] 3-page web app (alerts, review, monthly report) next to an untouched Mifos X, decisions stored in a Fineract datatable
- [ ] End-to-end documented use case (cashier in Mifos X → alert → officer decision) with screenshots

## Out of scope

Connecting to real member data, sending reports to the UAFE, or changing Fineract or Mifos X.

---
Reviewed every Sunday: progress on goals and hours spent. Overall sector plan in COMPUMAX-EC/red-contactos-ti (private).
