# Studio Noa (werknaam) — boekings- en verkoopplatform

Leerproject van Eric richting Forward Deployed Engineer: een eigen boekingssysteem met aanbetaling en productverkoop voor een **fictieve** haar- en make-upartiest, gebouwd met Python (FastAPI), React/TypeScript en PostgreSQL, en uitgerold op Azure met infrastructure as code en CI/CD.

Alle bedrijfsgegevens zijn verzonnen. Er worden geen echte betalingen verwerkt.

## Status

Fase 0 — Define en fase 1 — Technische analyse afgerond (17 december 2026). Volgende: fase 2, ontwerponderzoek & advies. Er is nog geen code. Zie het [projectplan](docs/01-projectplan-roadmap.md) voor de fasering.

## Documentenset

Zelfde opbouw als Erics afstudeerproject, aangevuld met cloud.

| # | Document | Fase | Status |
|---|---|---|---|
| 00 | [Persona-briefing](docs/00-persona-briefing.md) | 0 Define | Goedgekeurd v1.1 |
| 01 | [Projectplan & Roadmap](docs/01-projectplan-roadmap.md) | 0 Define | Goedgekeurd v1.1 |
| 02 | [Technische analyse (incl. Booking Core Model)](docs/02-technische-analyse.md) | 1 | Goedgekeurd v1.0 |
| 03 | Ontwerponderzoek & advies (betaalprovider, Azure, IaC) | 2 | Nog niet gestart |
| 04 | Technisch ontwerp | 3 | Nog niet gestart |
| 05 | Product backlog | 3 | Nog niet gestart |
| 06 | Realisatiedocument | 4–6 | Nog niet gestart |
| 07 | Testplan | 3–4 | Nog niet gestart |
| 08 | Testrapport | 4–7 | Nog niet gestart |
| 09 | Handover | 7 | Nog niet gestart |
| 10 | Casus / eindverslag | 7 | Nog niet gestart |
| — | [Eric's tech stack and finding](Erics-tech-stack-and-finding.md) | doorlopend | Actief |
| — | [AGENTS.md](AGENTS.md) | doorlopend | Werkafspraken voor AI-assistentie |

## Werkafspraken

- Eén hoofdtaak tegelijk; elke fase eindigt met een deliverable.
- Bewijsstatussen: PLANNED / BUILT / VERIFIED / DELIVERED.
- Geen secrets in Git; geen cloudkosten zonder budgetalarm en voorafgaand besluit.
