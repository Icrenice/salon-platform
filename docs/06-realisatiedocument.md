# Realisatiedocument

Studio Noa (werknaam) — boekings- en verkoopplatform
Gemaakt door: Eric
Versienummer: 0.1
Datum: 18-12-2026
Status: in opbouw; wordt per afgerond backlog-item aangevuld

## Inhoudsopgave

1. Inleiding
2. Realisatiecontext
3. Gerealiseerde structuur
4. Gerealiseerde lagen
5. Afwijkingen tussen ontwerp en realisatie
6. Testen en validatie
7. Voortgang per backlog-item
Bronnenlijst

## 1. Inleiding

De [technische analyse](02-technische-analyse.md) stelde het probleem en de requirements vast. Het [ontwerponderzoek](03-ontwerponderzoek-advies.md) koos de oplossingsrichting, en het [technisch ontwerp](04-technisch-ontwerp.md) beschreef hoe de oplossing is opgebouwd. Dit document beschrijft hoe dat ontwerp in code is vertaald: wat er gebouwd is, waar het staat en waar het van het ontwerp afwijkt.

Het document groeit mee met de [product backlog](05-product-backlog.md). Na elk afgerond item worden de structuur, de lagen, de afwijkingen en de testresultaten bijgewerkt. De volledige testuitkomsten staan straks in het testrapport (08); hier staat een samenvatting.

De backend staat in `backend/`. Het startpunt van de API is `backend/app/main.py`; het Python-pakket heet `app`.

## 2. Realisatiecontext

### Ontwikkelomgeving

| Onderdeel | Gebruikt |
|---|---|
| Besturingssysteem | Windows 11, Git Bash en PowerShell |
| Python | 3.14.8 (zie afwijking A1) |
| Virtuele omgeving | `backend/.venv`, aangemaakt met `python -m venv`; staat niet in Git |
| Versiebeheer | Git; per backlog-item een eigen branch (`feat/pb-nn-…`) |

### Gebruikte stack (tot en met PB-02)

De tabel toont alleen wat nu daadwerkelijk is geïnstalleerd en gebruikt. Onderdelen uit het ontwerp die nog niet zijn gebouwd (database, frontend, Docker) komen erbij zodra hun backlog-item klaar is.

| Onderdeel | Pakket en versie | Doel |
|---|---|---|
| Webframework | `fastapi==0.168.3` (met Starlette 1.10.0 en Pydantic 2.14.4 als afhankelijkheden) | API; nu alleen het lege applicatieobject |
| Tijdzonedatabase | `tzdata==2026.6` | Europe/Amsterdam inclusief zomertijd (U4); Windows heeft geen ingebouwde tijdzonedatabase |
| Testen | `pytest==9.2.0` | Unittests |

Alle directe afhankelijkheden staan met een exacte versie in één bestand: [backend/pyproject.toml](../backend/pyproject.toml). De versies zijn de actuele versies op 18-12-2026, vastgesteld door ze in een lege omgeving te installeren.

### Installeren en testen

Vanuit `backend/`:

```powershell
python -m venv .venv
```

```powershell
.venv\Scripts\python -m pip install -e ".[dev]"
```

```powershell
.venv\Scripts\python -m pytest
```

Vanuit de projectroot werkt ook het commando uit het testplan:

```powershell
backend\.venv\Scripts\python -m pytest backend/tests/unit
```

## 3. Gerealiseerde structuur

```
backend/
├── pyproject.toml              # afhankelijkheden (exact gepind) en pytest-instellingen
├── app/
│   ├── main.py                 # create_app(): FastAPI-applicatie
│   ├── api/                    # HTTP-laag (nog leeg)
│   ├── application/
│   │   └── ports.py            # Clock-interface
│   ├── domain/
│   │   └── policy.py           # BookingPolicy: getallen uit de bedrijfsregels
│   └── infrastructure/
│       └── clock.py            # SystemClock en FixedClock
└── tests/
    └── unit/
        ├── test_architecture.py  # UT-16: lagen hangen alleen naar binnen af
        ├── test_policy.py
        ├── test_clock.py
        └── test_app.py
```

Elke laag uit het technisch ontwerp (§4) is een eigen map met een docstring die de verantwoordelijkheid van de laag noemt. Zo is de laagindeling ook zichtbaar voor wie alleen de code leest.

## 4. Gerealiseerde lagen

### Domein: `BookingPolicy`

`app/domain/policy.py` bevat één onveranderlijk object (`frozen` dataclass) met alle getallen uit technisch ontwerp §6. Elk veld noemt in een commentaar de bedrijfsregel waar het vandaan komt:

```python
buffer: timedelta = timedelta(minutes=15)  # BR2: buffer after every appointment
deposit_cents: int = 2500                  # BR5: EUR 25 deposit, deducted from the total
```

Bij het aanmaken wordt het object gecontroleerd: geen negatieve duur, een positieve stapgrootte, een maximale horizon die langer is dan de minimale aanlooptijd, een positieve aanbetaling en een bestaande tijdzone. Een verkeerde instelling faalt dus direct bij het opstarten en niet pas bij een boeking.

Werktijden (BR1) staan bewust niet in dit object. Volgens het ontwerp zijn dat gegevens in de tabel `availability_rule` (PB-04).

### Application: `Clock`

`app/application/ports.py` definieert de `Clock`-interface (OD3) als een `Protocol` met één methode, `now()`, die een tijdzonebewuste UTC-tijd teruggeeft. Use cases kennen alleen deze interface.

### Infrastructure: `SystemClock` en `FixedClock`

`app/infrastructure/clock.py` bevat twee implementaties:

- `SystemClock` geeft de echte huidige tijd in UTC;
- `FixedClock` staat stil tot hij wordt verzet met `set()` of `advance()`. Hiermee kunnen tests elk moment naspelen, bijvoorbeeld "8 uur en 1 minuut later" voor het verlopen van een sessie (IT-14).

Beide weigeren een tijd zonder tijdzone, zodat een tijdzonefout direct zichtbaar wordt (U4).

### API: `create_app`

`app/main.py` maakt een lege FastAPI-applicatie. Routes worden per backlog-item toegevoegd; de health checks volgen in PB-19.

## 5. Afwijkingen tussen ontwerp en realisatie

De kern van het ontwerp is behouden: vier lagen met afhankelijkheden die alleen naar binnen lopen, een `Clock`-interface en alle regelgetallen op één plek. De afwijkingen hieronder zijn klein, maar worden vastgelegd zodat het ontwerp en de code navolgbaar blijven.

### A1 — Python 3.14 in plaats van 3.12

**Ontworpen:** Python 3.12 (technisch ontwerp §3 C2; testplan §3).
**Gerealiseerd:** Python 3.14.8, de enige versie op de ontwikkelmachine.
**Waarom:** 3.14 is een actuele, stabiele versie; alle gebruikte pakketten installeren en werken ermee (bewezen door de testrun). Een oudere versie naast de huidige installeren voegt beheer toe zonder voordeel. De Docker-image in PB-03 en de CI in PB-20 gebruiken dezelfde versie, zodat lokaal, CI en Azure gelijk blijven. `requires-python = ">=3.14"` in `pyproject.toml` legt dit vast.

### A2 — Regelgetallen in het domein, niet in de infrastructuur

**Ontworpen:** de projectstructuur (technisch ontwerp §15) noemt `settings` onder `infrastructure/`.
**Gerealiseerd:** de getallen uit de bedrijfsregels staan in `domain/policy.py`.
**Waarom:** het zijn bedrijfsregels, en het domein mag niet van de infrastructuur afhangen (OD2). Omgevingsconfiguratie, zoals `DATABASE_URL` en secrets, komt wél in `infrastructure/` (vanaf PB-03 en PB-04). Technisch ontwerp §6 spreekt al van "één instellingenobject"; dat is hiermee gerealiseerd.

### A3 — Strengere architectuurcontrole

**Ontworpen:** het domein importeert geen FastAPI, SQLAlchemy of provideradapters (UT-16).
**Gerealiseerd:** het domein importeert daarnaast ook geen Pydantic, Starlette, Alembic of httpx, en geen enkele andere laag van de app. Voor de applicatielaag wordt gecontroleerd dat die geen webframework, database of infrastructuur importeert.
**Waarom:** zo blijft het domein puur Python, wat het ontwerpdoel OD2 letterlijker waarmaakt. De controle op de applicatielaag volgt uit de laagtabel in technisch ontwerp §4.

### A4 — Alleen directe afhankelijkheden gepind

**Ontworpen:** "dependencies are pinned to current versions and listed in one file" (PB-02).
**Gerealiseerd:** de directe afhankelijkheden zijn exact gepind. Onderliggende pakketten (zoals Starlette en Pydantic) liggen niet vast in een lock-bestand.
**Waarom:** een lock-bestand vraagt een extra hulpmiddel (bijvoorbeeld pip-tools of uv). Dat besluit hoort bij de reproduceerbare builds van PB-03 en PB-20 en wordt daar genomen.

### Samenvattende vergelijking

| Onderdeel uit ontwerp | Realisatie in code | Beoordeling |
|---|---|---|
| Lagen `api`, `application`, `domain`, `infrastructure` | Mappen onder `backend/app/` | Kern behouden |
| `Clock`-interface (OD3) | `application/ports.py`, implementaties in `infrastructure/clock.py` | Kern behouden |
| Instellingenobject met regelgetallen (§6) | `domain/policy.py` | Organisatorische wijziging (A2) |
| Python 3.12 | Python 3.14.8 | Organisatorische wijziging (A1) |
| UT-16 architectuurcontrole | Strenger dan ontworpen | Kern behouden (A3) |
| Exact gepinde afhankelijkheden | Alleen directe afhankelijkheden | Vereenvoudigd (A4) |

Geen van de afwijkingen raakt een requirement of bedrijfsregel.

## 6. Testen en validatie

De unittests draaien met pytest tegen de code van PB-02. Uitvoer van de run op 18-12-2026, vanuit `backend/` in een omgeving die vers is opgebouwd uit `pyproject.toml`:

```
platform win32 -- Python 3.14.8, pytest-9.2.0, pluggy-1.7.0
collected 29 items
tests\unit\test_app.py .                                                 [  3%]
tests\unit\test_architecture.py .............                            [ 48%]
tests\unit\test_clock.py ......                                          [ 68%]
tests\unit\test_policy.py .........                                      [100%]
============================= 29 passed in 1.08s ==============================
```

Hetzelfde commando vanuit de projectroot (`pytest backend/tests/unit`) gaf eveneens 29 geslaagde tests.

| Test | Wat het aantoont | Koppeling |
|---|---|---|
| `test_architecture.py` | Domein en applicatielaag bevatten geen verboden imports; de detector herkent zelf verboden en toegestane imports, ook relatieve | UT-16, OD2 |
| `test_policy.py` | Alle waarden komen overeen met BR2–BR10 en U4; het object is onveranderlijk; ongeldige instellingen worden geweigerd; de tijdzone kent de Nederlandse zomertijd | Technisch ontwerp §6, U3, U4 |
| `test_clock.py` | `FixedClock` kan overal worden gebruikt waar een `Clock` wordt verwacht; geeft UTC; staat stil tot hij wordt verzet; weigert tijden zonder tijdzone | OD3 |
| `test_app.py` | De FastAPI-applicatie kan worden aangemaakt | Skelet PB-02 |

**Controle van de architectuurtest zelf.** Om aan te tonen dat UT-16 niet alleen slaagt omdat hij niets vindt, is tijdelijk een bestand met `import fastapi` in `app/domain/` gezet. De test faalde daarop met `assert {'app.domain....: {'fastapi'}} == {}`. Na het verwijderen van het bestand slaagden alle 29 tests weer.

**Bevinding tijdens het bouwen.** De eerste versie van de importdetector zag `from .. import api` aan voor een import van `app` en miste daardoor de verboden laag `app.api`. Dit is gevonden voordat de tests draaiden, door de detector te testen met een lijst van verboden en toegestane voorbeelden. De detector legt nu ook elke geïmporteerde naam vast.

**Nog niet aangetoond:** geautomatiseerd draaien in CI (PB-20) en gedrag in een container (PB-03).

## 7. Voortgang per backlog-item

| Item | Status | Branch | Bewijs |
|---|---|---|---|
| PB-01 Spike exclusion constraint | VERIFIED | `docs/fase-3-technisch-ontwerp` | [spikes/README.md](../spikes/README.md) |
| PB-02 Backend-skelet met lagen | VERIFIED (lokaal) | `feat/pb-02-backend-skelet` | 29 tests geslaagd; zie §6 |

**Acceptatiecriteria PB-02:**

- het domein importeert niets van FastAPI of SQLAlchemy, gecontroleerd door een test: voldaan (UT-16, inclusief de negatieve controle);
- de instellingen uit technisch ontwerp §6 staan op één plek, elk met de bijbehorende bedrijfsregel: voldaan (`BookingPolicy`);
- een vaste `Clock` kan in tests worden geïnjecteerd: voldaan (`FixedClock`);
- de afhankelijkheden zijn vastgezet op actuele versies, in één bestand: voldaan voor de directe afhankelijkheden (zie A4).

## Bronnenlijst

### Interne bronnen

Eric. (2026). *Technisch ontwerp v1.1*. Projectdocumentatie salon-platform.
Gebruikt als basis voor de lagen, de `Clock`-interface en het instellingenobject.

Eric. (2026). *Product backlog v1.1* en *Testplan v1.0*. Projectdocumentatie salon-platform.
Gebruikt voor de acceptatiecriteria van PB-02 en testgeval UT-16.

### Externe bronnen

Python Software Foundation. (z.d.). *zoneinfo — IANA time zone support*. https://docs.python.org/3/library/zoneinfo.html [GERAADPLEEGD-DATUM AANVULLEN]
Gebruikt om te onderbouwen dat Windows het pakket `tzdata` nodig heeft voor tijdzones.

FastAPI. (z.d.). *FastAPI documentation*. https://fastapi.tiangolo.com [GERAADPLEEGD-DATUM AANVULLEN]
Gebruikt voor het aanmaken van de applicatie in `main.py`.

pytest. (z.d.). *pytest documentation*. https://docs.pytest.org [GERAADPLEEGD-DATUM AANVULLEN]
Gebruikt voor de testconfiguratie in `pyproject.toml` (`testpaths`, `pythonpath`).
