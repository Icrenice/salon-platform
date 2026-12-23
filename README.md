# Studio Noa (werknaam) — boekings- en verkoopplatform

Leerproject van Eric richting Forward Deployed Engineer: een eigen boekingssysteem met aanbetaling en productverkoop voor een **fictieve** haar- en make-upartiest, gebouwd met Python (FastAPI), React/TypeScript en PostgreSQL, en uitgerold op Azure met infrastructure as code en CI/CD.

Alle bedrijfsgegevens zijn verzonnen. Er worden geen echte betalingen verwerkt.

## Status

Fase 0 (Define), fase 1 (technische analyse) en fase 2 (ontwerponderzoek & advies) afgerond op 17 december 2026; fase 3 (technisch ontwerp en product backlog) afgerond op 18 december 2026. Testplan (07) goedgekeurd op 18 december 2026. Fase 4 (lokale MVP) gestart: PB-02 (backend-skelet) en PB-03 (lokale stack met Docker Compose) gebouwd en lokaal getest. PB-20 (CI) werkt voor de backend en de Docker-stack; een falende controle blokkeert het samenvoegen. PB-04 (databaseschema met migraties) is gebouwd en lokaal getest. Daarna: PB-05 (diensten tonen). Zie het [projectplan](docs/01-projectplan-roadmap.md) voor de fasering.

## Documentenset

Zelfde opbouw als Erics afstudeerproject, aangevuld met cloud.

| # | Document | Fase | Status |
|---|---|---|---|
| 00 | [Persona-briefing](docs/00-persona-briefing.md) | 0 Define | Goedgekeurd v1.1 |
| 01 | [Projectplan & Roadmap](docs/01-projectplan-roadmap.md) | 0 Define | Goedgekeurd v1.1 |
| 02 | [Technische analyse (incl. Booking Core Model)](docs/02-technische-analyse.md) | 1 | Goedgekeurd v1.0 |
| 03 | [Ontwerponderzoek & advies (betaalprovider, Azure, IaC)](docs/03-ontwerponderzoek-advies.md) | 2 | Goedgekeurd v1.0 |
| 04 | [Technisch ontwerp](docs/04-technisch-ontwerp.md) | 3 | Goedgekeurd v1.1 |
| 05 | [Product backlog](docs/05-product-backlog.md) (Engelstalig) | 3 | Goedgekeurd v1.1 |
| 06 | [Realisatiedocument](docs/06-realisatiedocument.md) | 4–6 | In opbouw v0.5 (t/m PB-04) |
| 07 | [Testplan](docs/07-testplan.md) | 3–4 | Goedgekeurd v1.0 |
| 08 | Testrapport | 4–7 | Nog niet gestart |
| 09 | Handover | 7 | Nog niet gestart |
| 10 | Casus / eindverslag | 7 | Nog niet gestart |
| — | [Begrippenlijst](docs/begrippenlijst.md) | doorlopend | v1.0, bijgewerkt per document |
| — | [Eric's tech stack and finding](Erics-tech-stack-and-finding.md) | doorlopend | Actief |
| — | [Spikes](spikes/README.md) | doorlopend | Spike 01 geslaagd (18-12-2026) |
| — | [AGENTS.md](AGENTS.md) | doorlopend | Werkafspraken voor AI-assistentie |

## Lokaal starten

Voorwaarden: Docker Desktop en Python 3.14. Vanuit de projectroot, eenmalig: kopieer `.env.example` naar `.env` en kies een eigen lokaal wachtwoord.

```powershell
Copy-Item .env.example .env
```

```powershell
docker compose up -d --build
```

De databasemigraties draaien automatisch vóór de API. Voorbeeldgegevens laden:

```powershell
docker compose run --rm api python -m app.infrastructure.seed
```

De API draait dan op http://127.0.0.1:8000/docs. Stoppen met `docker compose down`. Tests en verdere uitleg: [realisatiedocument §2](docs/06-realisatiedocument.md).

## Werkafspraken

- Eén hoofdtaak tegelijk; elke fase eindigt met een deliverable.
- Bewijsstatussen: PLANNED / BUILT / VERIFIED / DELIVERED.
- Geen secrets in Git; geen cloudkosten zonder budgetalarm en voorafgaand besluit.
