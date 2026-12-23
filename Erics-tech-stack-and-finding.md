# Eric’s tech stack and finding

Doorlopend beslis- en bewijsrecord voor dit project. Nieuwste bovenaan. Oudere items worden nooit vervangen of verwijderd.

## 2026-12-23 — Leermomenten PB-20 en PB-04

**Context:** vragenronde over de code van PB-04, plus de oefenvraag uit PB-20. Relatie tot eerdere bevindingen: vervolg op "leermomenten PB-02 en PB-03". De laatste kolom zegt wie het antwoord gaf.

| Vraag | Antwoord | Hoe het ging |
|---|---|---|
| Afspraak 10:00–11:00: mag een andere om 11:00? | Nee. Door de buffer is het blok bezet tot 11:15 (`blocked_until`) | Zelf goed beantwoord, met de juiste reden |
| En om 11:15? | Ja, die sluit aan. In `[)` telt het eindpunt niet mee; met `[]` zou de database hem weigeren | Zelf goed beantwoord, met de juiste reden |
| Biedt de site 11:15 dan ook aan? | Nee, de eerste tijd is 11:30: afspraken starten op hele en halve uren (BR4). De database bewaakt wat nooit mag; de Python-code bepaalt wat wordt aangeboden | Uitgelegd |
| Bestaat een nieuwe kolom in `tables.py` meteen in de database? | Nee, pas na een migratie. In de CI faalt `test_migrations_match_the_table_classes` (in Node: `schema.prisma` wijzigen zonder `prisma migrate`) | Uitgelegd, nog niet zelf beantwoord |
| Wat gaat er mis als alleen Python controleert of een slot vrij is? | Twee klanten kunnen allebei "vrij" zien voordat een van beiden opslaat, en dan boeken ze allebei (race condition). De database controleert bij het opslaan zelf en weigert de tweede | Uitgelegd, nog niet zelf beantwoord |
| Waarom de hele Docker-stack in de CI, als alle unittests slagen? | Unittests draaien zonder Docker. Een ontbrekend bestand in de image of een fout in Compose zien ze niet | Uitgelegd, nog niet zelf beantwoord |

**In één zin:** de database is het laatste vangnet, de code bepaalt het aanbod, en een schemawijziging telt pas na een migratie.

**Nog eens herhalen:** gelijktijdig boeken bij PB-07 (IT-03), migraties bij de eerstvolgende schemawijziging, en Docker-lagen (nog open sinds PB-03).

## 2026-12-23 — PB-04 gebouwd: databaseschema met migraties

**Context:** branch `feat/pb-04-database-schema`, vanaf `main`. Relatie tot eerdere bevindingen: werkt spike 01 (exclusion constraint) uit in het echte schema en vult de CI uit PB-20 aan met integratietests.

**Beslisrecord — psycopg als databasedriver, tests in Docker:**

- Gekozen: `psycopg` 3, met alle databasecode in Linux-containers. Alternatieven: `pg8000` (volledig Python, werkt direct op Windows, maar minder gebruikt en met een andere foutafhandeling) of Smart App Control uitzetten (afgewezen: verzwakt de beveiliging van de hele laptop).
- Voordeel: zelfde omgeving als CI en Azure. Nadeel: integratietests vragen een draaiende Docker.
- Licentie: psycopg is LGPL-3.0; SQLAlchemy en Alembic zijn MIT. Alle drie gratis.
- Meting: 61 integratietests in ongeveer 1 seconde, exclusief het starten van de container. Bewijsstatus: VERIFIED (lokaal).

**Bevindingen:**

- Smart App Control blokkeert niet-ondertekende DLL's in Python-pakketten. De melding is `DLL load failed ... An Application Control policy has blocked this file`; het logboek CodeIntegrity noemt het bestand.
- Docker Desktop startte niet door achtergebleven socketbestanden in `%LOCALAPPDATA%\Docker\run`. Kies in dat foutvenster nooit "Reset to factory defaults": dat wist alle containers en databases.
- Alembic vergelijkt geen CHECK- en exclusion constraints. Een test die alleen op die vergelijking vertrouwt, mist dus een vergeten overlapregel. Daarom controleren de tests de namen in PostgreSQL zelf, en ook het gedrag.
- Een test op een geweigerde rij controleert de naam van de constraint. Anders slaagt hij ook als de rij om een heel andere reden wordt geweigerd.

**Open:** integratietests in de CI op GitHub, gelijktijdige verbindingen (PB-07), Azure (fase 5).

Bewijsstatus: VERIFIED (lokaal).

## 2026-12-19 — PB-20 aangetoond op GitHub: rode CI blokkeert samenvoegen

**Relatie tot eerdere bevinding:** vult de entry "PB-20 gebouwd (eerste deel)" hieronder aan; de open punten "run op GitHub" en "blokkeren van samenvoegen" zijn hiermee afgerond.

**Resultaat:** de CI slaagde op `8e2341e` in ongeveer 30 seconden. In een proef met een verkeerde aanbetaling faalde alleen de unittest en was samenvoegen geblokkeerd.

**Bevindingen:**

- Lint, types en de Docker-stack keurden het verkeerde bedrag goed; alleen de unittest kent de bedrijfsregel. De controles vullen elkaar aan.
- Een workflow alleen blokkeert niets: daarvoor is een regel op `main` nodig die de controles verplicht stelt.
- Vereiste goedkeuringen staan op 0, omdat je op GitHub je eigen pull request niet kunt goedkeuren. In een team hoort dit minstens 1 te zijn.
- De API van GitHub gaf zonder inloggen `unstable` terug terwijl de pull request zelf een blokkade toonde. Controleer een beveiliging daarom ook in de praktijk.

Bewijsstatus: VERIFIED (controles via de API uitgelezen; blokkade door Eric waargenomen).

## 2026-12-19 — PB-20 gebouwd (eerste deel): CI met GitHub Actions

**Context:** branch `feat/pb-20-ci`, vanaf `feat/pb-03-docker-compose`. Details in `docs/06-realisatiedocument.md`.

**Gebouwd:** `.github/workflows/ci.yml` met twee jobs: backendcontroles (lint, opmaak, types, unittests) en een Docker-stack die echt start.

**Beslisrecord — ruff en mypy:**

- Gekozen: ruff voor lint en opmaak, mypy (strikt) voor types. Alternatieven: flake8, isort en black (drie hulpmiddelen voor hetzelfde werk); pyright (ook goed, maar draait op Node).
- Voordeel: twee hulpmiddelen, ingesteld in `pyproject.toml`. Nadeel: strikte types vragen meer schrijfwerk.
- Meting: 5 lintmeldingen en 3 typemeldingen in de bestaande code, alle opgelost; elke controle keurt een bewust aangebrachte fout af. Bewijsstatus: VERIFIED (lokaal in Linux).

**Beslisrecord — openbare repository:**

- Gekozen: public. Alternatief: private.
- Reden: handmatige goedkeuring vóór een deploy (PB-22) is op gratis GitHub alleen beschikbaar voor openbare repositories; standaardrunners zijn daar gratis. Nadeel: alles is leesbaar. Maatregel: historie vooraf gecontroleerd op secrets en persoonsgegevens, en een noreply-adres voor commits.

**Bevindingen:**

- `pytest.raises(Exception)` is te ruim: zo'n test slaagt ook bij een fout in de test zelf. Controleer het type fout én de melding.
- Na het starten van de container antwoordt de API niet meteen; de controle probeert het daarom een paar keer opnieuw. Een health check volgt in PB-19.
- Actions staan vast op een commit, omdat een versienaam verplaatst kan worden.

**Open:** run op GitHub, blokkeren van samenvoegen, integratietests (PB-04), frontend (PB-05), Terraform (PB-21).

Bewijsstatus: BUILT; nog geen run op GitHub.

## 2026-12-19 — PB-03 geaccepteerd; leermomenten PB-02 en PB-03

**Context:** Eric heeft PB-03 geaccepteerd na een vragenronde over de code. Werkafspraak vanaf nu: bij elk backlog-item uitleg van de code, met de Node/TypeScript-tegenhanger erbij (leerdoel L6).

**Leermomenten:**

| Onderwerp | Kern | Hoe het ging |
|---|---|---|
| Bedrijfsregel of omgevingsinstelling | `BookingPolicy` verandert als Noa haar regels aanpast en is overal gelijk; `Settings` verandert per omgeving. Het verschil is de reden van verandering, niet afscherming. Ezelsbruggetje: zou de waarde ook bestaan met een papieren agenda? | Eerst gedacht aan afscherming; na uitleg goed toegepast op een nieuw voorbeeld |
| Opstartvolgorde | Start de API vóór de database, dan mislukken de eerste queries. `depends_on` met `condition: service_healthy` wacht tot PostgreSQL verbindingen accepteert, niet alleen tot de container is gestart | Het gevolg zelf goed benoemd; de regel in Compose is uitgelegd |
| Docker-lagen | Verandert een stap, dan bouwt Docker die stap en alles erna opnieuw. Daarom eerst `requirements.lock`, dan de code (in Node: eerst `package*.json` en `npm ci`) | Nieuw; uitgelegd, nog niet getoetst |
| Een bedrijfsregel wijzigen | Vasthoudtijd van 15 naar 30 minuten: `hold` in `policy.py` (niet `buffer`), de test bewust mee aanpassen, en vooraf een change request omdat BR7 is goedgekeurd | Bestand zelf goed benoemd; test en change request zijn uitgelegd |
| Andere omgeving | Alleen de waarde van `DATABASE_URL` verandert, niet de code; dezelfde image draait lokaal en in Azure | Zelf goed benoemd |

**In één zin:** bedrijfsregels staan in de code en worden getest; omgevingsinstellingen komen van buiten, zodat dezelfde image overal draait.

**Nog eens herhalen:** Docker-lagen, bij de volgende wijziging aan de Dockerfile.

Bewijsstatus: PB-03 VERIFIED (lokaal) en geaccepteerd door Eric.

## 2026-12-18 — PB-03 gebouwd: lokale stack met Docker Compose

**Context:** branch `feat/pb-03-docker-compose` (vanaf `feat/pb-02-backend-skelet`). Details en verificatietabel in `docs/06-realisatiedocument.md` §4–§6.

**Gebouwd:** `docker-compose.yml` met `db` (postgres:16.15), `api` (eigen image) en, met profiel `test`, `db-test` (tmpfs, dus elke start leeg); `backend/Dockerfile` (python:3.14.8-slim, niet als root, 208 MB); `Settings` voor configuratie uit omgevingsvariabelen; `.env.example`; `.gitattributes` (LF).

**Beslisrecord — lock-bestand (afwijking A4 uit PB-02):**

- Gekozen: pip-tools (`piptools compile --generate-hashes`) → `backend/requirements.lock`; de image installeert met `--require-hashes`.
- Alternatieven: uv (sneller, maar een extra los hulpmiddel naast pip); geen lock-bestand (eenvoudiger, maar onderliggende pakketten kunnen ongemerkt veranderen, wat botst met R10 "reproduceerbaar").
- Voordeel: elk runtimepakket ligt vast met een hash; werkt met gewone pip. Nadeel: na elke versiewijziging opnieuw genereren; lokale ontwikkeling installeert nog uit `pyproject.toml`.
- Meting: de image bouwt uit het lock-bestand (15 pakketten) en de API start. Bewijsstatus: VERIFIED (lokaal).

**Bevindingen:**

- `Settings` sluit de database-URL uit van `repr`, omdat die het wachtwoord bevat; een test bewaakt dit en de containerlogs bevatten het wachtwoord niet (0 treffers).
- De app start als factory (`--factory`): configuratie wordt gelezen bij het starten van de server, niet bij het importeren. Daardoor blijven unittests los van omgevingsvariabelen.
- Op deze machine staan gestopte containers van het oude project met dezelfde standaardpoorten (5432/8000); daarom zijn alle poorten instelbaar via `.env`.
- Alle poorten binden aan 127.0.0.1; de API is via het LAN-IP niet bereikbaar (gecontroleerd).
- Nep-provider en onderhoudstaak zitten nog niet in Compose (A5); ze komen in PB-08 en PB-12.

**Lokale `.env`:** aangemaakt met een willekeurig gegenereerd wachtwoord; niet in Git (gecontroleerd met `git check-ignore`).

Bewijsstatus: PB-03 VERIFIED (lokaal: 38 unittests en stackcontroles); niet in CI; niet gecommit.

## 2026-12-18 — besluit: backend blijft Python (geen overstap naar Node)

**Context:** na PB-02 overwoog Eric over te stappen naar Node/TypeScript, omdat hij daar meer ervaring mee heeft.

**Besluit (Eric):** de backend blijft Python. Python 3.14 is geaccepteerd (afwijking A1 in document 06) en PB-02 is geaccepteerd.

- Gekozen: Python, als bewust leerdoel. Alternatief: Node/TypeScript (sneller opleveren, één taal voor frontend en backend, Erics voorkeursstack).
- Reden: de moeilijke onderdelen (constraint, idempotentie, webhooks, Azure, Terraform) hangen niet van de taal af; een tweede backendtaal maakt het profiel breder voor FDE-werk in de stack van de klant. Dat Python veel voorkomt in FDE-rollen is een inschatting, niet getoetst aan vacaturedata.
- Nadeel: meer dingen tegelijk nieuw (Python, Azure, Terraform). Maatregel: bij elk item Python-concepten uitleggen naast hun Node/TypeScript-tegenhanger.
- Moment: na PB-02 was overstappen nog goedkoop. Na PB-04 en PB-07 wordt het duur; dit besluit wordt daarom niet zonder change request heroverwogen.

## 2026-12-18 — fase 4 gestart: PB-02 backend-skelet gebouwd

**Context:** branch `feat/pb-02-backend-skelet` (vanaf `docs/fase-3-technisch-ontwerp`). Code in `backend/`; details in `docs/06-realisatiedocument.md`.

**Gebouwd:** de lagen `api`, `application`, `domain` en `infrastructure`; `BookingPolicy` (alle regelgetallen uit technisch ontwerp §6 met verwijzing naar de BR's); de `Clock`-interface met `SystemClock` en `FixedClock`; een lege FastAPI-applicatie; architectuurtest UT-16.

**Stack (exact gepind in `backend/pyproject.toml`):** Python 3.14.8, `fastapi==0.168.3`, `tzdata==2026.6`, `pytest==9.2.0`.

**Beslisrecord — Python 3.14 in plaats van 3.12:**

- Gekozen: 3.14.8, de enige geïnstalleerde en een actuele, stabiele versie. Alternatief: 3.12 naast 3.14 installeren, conform het ontwerp.
- Voordeel: geen tweede Python-installatie; actuele versie. Nadeel: wijkt af van het goedgekeurde ontwerp en testplan.
- Meting: installatie uit `pyproject.toml` in een lege omgeving en 29 tests geslaagd. Bewijsstatus: VERIFIED (lokaal). Docker (PB-03) en CI (PB-20) gebruiken dezelfde versie.

**Bevindingen:**

- Windows heeft geen ingebouwde tijdzonedatabase; zonder het pakket `tzdata` werkt `ZoneInfo("Europe/Amsterdam")` niet. Een test controleert zomer- en wintertijd (23-03-2027 → 09:00 UTC; 30-03-2027 → 08:00 UTC).
- De importdetector van UT-16 miste eerst `from .. import api`; gevonden door de detector zelf te testen met voorbeelden. De negatieve controle (tijdelijk `import fastapi` in het domein) liet de test terecht falen.
- Alleen directe afhankelijkheden zijn gepind; het besluit over een lock-bestand volgt bij PB-03/PB-20.

**Afwijkingen:** A1–A4 in document 06 §5. Geen requirement of bedrijfsregel geraakt.

Bewijsstatus: PB-02 VERIFIED (lokaal, 29 geslaagd); niet in CI; niet gecommit.

## 2026-12-18 — testplan v1.0 goedgekeurd; ontwerp en backlog v1.1 goedgekeurd

Eric heeft het testplan (v1.0), technisch ontwerp v1.1 en product backlog v1.1 goedgekeurd, inclusief de extra ontwerpwijziging "de betalingsstatus volgt alleen de provider" (doc 04 §10). Daarmee zijn alle documenten vóór de realisatie compleet.

Volgende: fase 4 (lokale MVP), in de volgorde van backlog v1.1: PB-02, PB-03, PB-20, daarna PB-04. Document 06 (realisatie) wordt vanaf PB-02 bijgehouden.

Bewijsstatus: documenten goedgekeurd; geen code; niet gecommit.

## 2026-12-18 — review testplan verwerkt: testplan v0.2, ontwerp v1.1, backlog v1.1

**Context:** eigen review van testplan v0.1 leverde 13 punten op; Eric gaf akkoord om alles te verwerken, inclusief twee besluiten.

**Besluiten (akkoord Eric):**

- PB-20 (CI) wordt direct na PB-03 gebouwd in plaats van als laatste van fase 4. Reden: het criterium "slaagt lokaal en in CI" was anders voor PB-02 t/m PB-19 niet haalbaar. Backlog v1.1.
- Een blokkade werkt als een sluitingstijd: de afspraak mag de blokkade niet overlappen, de buffer wel. Verduidelijkt BR13 zonder de regel te wijzigen. Ontwerp v1.1 §7.

**Extra gevonden tijdens het verwerken (ter review door Eric):** ontwerp v1.0 §10 liet de onderhoudstaak openstaande betalingen op EXPIRED zetten. Dat botste met U6 (alleen vooruit) en V1 (late betaling moet nog PAID kunnen worden). Opgelost volgens OD4: de betalingsstatus komt alleen van de provider. Ontwerp v1.1 §10; getest in IT-31.

**Testplan v0.2:** 68 testgevallen (22 UT, 28 IT, 6 AT, 2 RT, 8 NF, 2 RV). Nieuw: servercontrole bij reserveren (IT-13), sessie verloopt (IT-14), `hold_expired` (IT-32), onbekende betaling na herstart van de provider (IT-33), eigen tests van de nep-provider (UT-17). UT-04/UT-05 kregen een eigen referentiemoment, omdat ze met dinsdag 09:00 altijd slaagden (tijden buiten werktijd).

**Les:** een vast referentiemoment in tests kan een regel verbergen. Kies per tijdregel een moment waarop alleen díe regel het verschil maakt.

Bewijsstatus: documenten bijgewerkt; geen code; niet gecommit.

## 2026-12-18 — testplan (07) opgesteld (concept)

**Context:** `docs/07-testplan.md` v0.1, op branch `docs/fase-3-technisch-ontwerp`.

**Inhoud:** 63 testgevallen: 21 unit (16 domein, 5 frontend), 24 integratie (12 database en API, 12 betaalscenario's), 6 acceptatie, 2 regressie, 8 niet-functioneel, 2 review. Elke MUST-requirement en elk scenario S1–S17 is gedekt.

**Keuzes:**

- Testniveau **IT** toegevoegd aan de standaardindeling van de documentatiemethode, omdat de kernregel (geen dubbele boekingen) alleen met een echte database aan te tonen is.
- Echte PostgreSQL-testdatabase in plaats van een nagebootste database (breuk met het referentieprototype).
- Gelijktijdigheidstest IT-03: 10 parallelle verzoeken met elk een eigen verbinding, 20 herhalingen; één mislukte herhaling telt als fout.
- Vaste `Clock` met referentiemoment dinsdag 12-01-2027 09:00; zomertijdtest met 23-03-2027 en 30-03-2027.
- Mobiel en toetsenbord handmatig met schermafbeeldingen in plaats van Playwright (OD6); heroverwegen als de flow vaak verandert.
- Betaalscenario's providerneutraal opgezet, zodat dezelfde set in fase 6 tegen de Stripe-sandbox draait (RT-02).

**Open:** het hulpmiddel voor het scannen op secrets (NF-01) wordt in fase 4 gekozen. De geplande testcommando's worden in het realisatiedocument bevestigd.

Bewijsstatus: PLANNED (er is nog geen testcode); niet gecommit.

## 2026-12-18 — fase 3 afgerond: technisch ontwerp en product backlog goedgekeurd

Eric heeft fase 3 goedgekeurd. `docs/04-technisch-ontwerp.md` en `docs/05-product-backlog.md` staan nu op v1.0. De ontwerpkeuzes uit het concept-item hieronder zijn daarmee besloten, inclusief de bijgestelde stand over `btree_gist` (niet nodig voor één artiest; spike 01).

Open punten voor latere fasen: de cookie-instellingen tussen Static Web Apps en Container Apps (fase 5) en de raadpleegdata in de bronnenlijst van document 04.

Volgende: testplan (07), daarna fase 4 met PB-02 (backend-skelet) als eerste item.

Bewijsstatus: documenten goedgekeurd; geen applicatiecode; nog niet gecommit.

## 2026-12-18 — spike 01 uitgevoerd: exclusion constraint bevestigd

**Context:** vervolg op het item hieronder (spike 01 was toen alleen een POGING). Docker Desktop draaide nu; uitgevoerd in een wegwerpcontainer `postgres:16` (PostgreSQL 16.15), alleen gebonden aan `127.0.0.1`, daarna gestopt en verwijderd. Alles in één transactie met `ROLLBACK`.

**Resultaat:** PASS T1–T7, `KLAAR`, exit 0.

| Hypothese | Uitkomst |
|---|---|
| H1 — één agenda heeft geen `btree_gist` nodig | Bevestigd (T7: extensie niet aanwezig, constraint werkt) |
| H2 — alleen HELD/CONFIRMED tellen mee | Bevestigd (T2 geweigerd; T4 EXPIRED-overlap toegestaan) |
| H3 — aansluitende blokken toegestaan | Bevestigd (T3) |
| H4 — EXPIRED → CONFIRMED geweigerd op bezet slot | Bevestigd (T5); toegestaan op vrij slot (T6) |

**Extra controle:** `EXCLUDE USING gist (artist_id WITH =, r WITH &&)` faalt zonder `btree_gist` (`data type integer has no default operator class for access method "gist"`) en werkt met de extensie.

**Relatie met eerdere bevindingen:** werkt het item van fase 2 bij, dat stelde dat `btree_gist` in `azure.extensions` moest worden toegestaan. Voor release 1 (één artiest) is dat niet nodig; pas bij meerdere artiesten wel. Document 03 blijft ongewijzigd als historisch advies; document 04 §5 legt de nieuwe stand vast.

**Niet aangetoond:** gedrag onder echte parallelle verbindingen (PB-07) en op Azure Flexible Server (fase 5).

Bewijsstatus: VERIFIED (lokaal, uitvoer van het commando).

## 2026-12-18 — fase 3: technisch ontwerp, product backlog en spike 01 (concept)

**Context:** `docs/04-technisch-ontwerp.md`, `docs/05-product-backlog.md` (Engelstalig, volgens Erics documentatiemethode voor backlog-items), `spikes/01-exclusion-constraint.sql`. Het technisch ontwerp volgt het raamwerk van Erics methode: C4-model, lagen, datamodel, `Ontwerpkeuze:`-secties, traceability matrix.

**Belangrijkste ontwerpkeuzes (concept):**

- Gelaagd: `api` → `application` → `domain` (frameworkvrij) ← `infrastructure`. Tijd via een `Clock`-interface (OD3), zodat tijdgebonden regels testbaar zijn.
- Exclusion constraint `appointment_no_overlap` op `tstzrange(starts_at, blocked_until, '[)')`, alleen voor HELD en CONFIRMED.
- Webhook-inbox (`payment_event`, uniek `(provider, event_id)`, `processed_at`); status altijd ophalen bij de provider; HMAC-handtekening met tijdstempel (5 min).
- Te late betaling op bezet slot: automatische terugbetaling met idempotentiesleutel (V1).
- `Idempotency-Key` bij reserveren; onraadbaar `public_token` voor de statuspagina in plaats van klantaccounts.
- Eén onderhoudsjob elke minuut (opruimen + afstemming met provider); migraties als aparte job vóór de nieuwe API-revisie.
- Beheer: één account, Argon2-hash, ondertekend sessiecookie.
- Afwijking van het referentieprototype: React Router voor de meerstaps-boekingsflow.

**Nieuwe bevinding (hypothese H1):** voor één agenda is `btree_gist` waarschijnlijk niet nodig, omdat GiST range-overlap zelf ondersteunt. Als spike 01 dit bevestigt, hoeft de extensie niet in Azure te worden toegestaan. Dat vereenvoudigt document 03 §4.1. Bewijsstatus: PLANNED, niet uitgevoerd.

**Spike 01 — POGING:** Docker Desktop draaide niet in de terminal van de agent (`dockerDesktopLinuxEngine` niet gevonden). Geen omweg gebruikt. Script en uitvoerinstructies staan in `spikes/README.md`; H1–H4 blijven ONGEVERIFIEERD tot Eric het script draait.

**Backlog:** 30 items (24 Must, 3 Should, 3 Could); fase 4 = 19 items (lokale MVP inclusief CI); elke requirement R1–R12 gedekt.

**Open risico:** sessiecookie tussen Static Web Apps en Container Apps (verschillende hosts); te onderzoeken in fase 5. Bronvermeldingen van externe documentatie in document 04 hebben nog een placeholder voor de raadpleegdatum.

Bewijsstatus: documenten BUILT (concept); geen applicatiecode; geen commit.

## 2026-12-17 — fase 2 afgerond: adviezen A1–A8 besloten

Eric heeft alle adviezen uit `docs/03-ontwerponderzoek-advies.md` overgenomen (v1.0):

| # | Besluit |
|---|---|
| A1 | Nep-betaalprovider als aparte container: ondertekend dun event, status ophalen, scenariomodus |
| A2 | Stripe als eerste echte adapter (fase 6); Mollie optioneel als tweede |
| A3 | Static Web Apps (frontend); Container Apps (API, nep-provider, opruimjob); PostgreSQL Flexible Server B1MS |
| A4 | GitHub Container Registry als gratis blijkt, anders ACR Basic; definitief in fase 5 |
| A5 | Key Vault met managed identity; Log Analytics + Application Insights |
| A6 | **Terraform** met remote state in Azure Storage (Bicep afgewezen: Azure-only; trade-off: extra complexiteit van state) |
| A7 | GitHub Actions met OIDC; geen Azure-geheimen in GitHub |
| A8 | Budgetalarm EUR 5; PostgreSQL-opslag vast op 32 GB; `minReplicas = 0`; afbreken bij lang niet-gebruik |

Meetmethode per besluit volgt in technisch ontwerp en testplan (fase 3). Bewijsstatus: besloten op basis van documentatie (PLANNED); niets gebouwd, geen account of resource, geen kosten. Open tot fase 5/6: prijzen in de calculator, GHCR-limieten, startmoment 12 maanden, Stripe-sandbox zonder bedrijfsverificatie.

## 2026-12-17 — fase 2: ontwerponderzoek & advies (concept)

**Context:** `docs/03-ontwerponderzoek-advies.md`. Deskresearch in officiële documentatie op 17 december 2026; geen account, resource of testbetaling. Bewijsstatus: documentatie, geen praktijkbewijs.

**Bevindingen:**

- Webhookmodellen: Stripe stuurt volledige, ondertekende events (controle op ruwe body; volgorde niet gegarandeerd); Mollie klassiek stuurt alleen een ID en de ontvanger haalt de status op. Eén patroon dekt beide: melding → actuele status ophalen → alleen-vooruit verwerken.
- Testen zonder bedrijfsverificatie: bij Stripe (sandboxes) en Mollie (testmodus) waarschijnlijk mogelijk, maar niet expliciet bevestigd voor een Nederlands account zonder KvK. Te bevestigen in fase 6.
- Azure: PostgreSQL Flexible B1MS 12 maanden gratis (750 uur, 32 GB); `btree_gist` ondersteund maar moet in `azure.extensions` worden toegestaan. Container Apps: maandelijks gratis tegoed (180.000 vCPU-s, 360.000 GiB-s, 2 mln requests). Static Web Apps Free: 100 GB bandbreedte. Log Analytics: eerste 5 GB/maand gratis. ACR Basic ≈ USD 0,167/dag. USD 200 tegoed geldig 30 dagen.
- Kostenvallen: PostgreSQL-opslag groeit automatisch en telt ingericht volume; gestopte server start na 7 dagen vanzelf; na 12 maanden betaald tarief (bedrag niet bevestigd).
- IaC: Bicep zonder state, alleen Azure; Terraform met state, multi-cloud.
- CI/CD: GitHub Actions met OIDC; geen Azure-geheimen in GitHub; nieuw subject-claimformaat voor repositories na 15 juli 2026.

**Adviezen (nog geen besluit):** A1 nep-provider als aparte container met ondertekend dun event en scenariomodus; A2 Stripe als eerste echte adapter, Mollie optioneel; A3 Static Web Apps + Container Apps + PostgreSQL B1MS; A4 GHCR of ACR; A5 Key Vault + Log Analytics/Application Insights; A6 Terraform met remote state (alternatief Bicep); A7 GitHub Actions met OIDC; A8 budgetalarm EUR 5, opslag vast op 32 GB, `minReplicas = 0`.

**Verwachte kosten:** EUR 0–5 per maand in het eerste jaar binnen de limieten; niet bevestigd in de prijscalculator. Te controleren vóór fase 5: werkelijke prijzen (PostgreSQL na 12 maanden, Container Apps Job), GHCR-limieten, startmoment van de 12 maanden.

## 2026-12-17 — fase 1 afgerond: technische analyse goedgekeurd; CR1

Eric heeft de technische analyse goedgekeurd (v1.0) en de voorstellen V1–V5 overgenomen:

- **V1** Te late betaling: slot vrij → EXPIRED → CONFIRMED; slot bezet → automatische volledige terugbetaling. Gevolg: EXPIRED is geen harde eindstatus meer; dit is de enige toegestane terugwaartse overgang en die gaat via de databaseconstraint. Nieuwe testscenario's S15a/S15b.
- **V2** Meerdere diensten per afspraak; duur opgeteld; één aanbetaling van EUR 25. Scenario S17.
- **V3** Tijd blokkeren: **change request CR1** → persona v1.1, regel BR13; Closure-entiteit. Scenario S16.
- **V4** NO_SHOW/COMPLETED alleen handmatig door de artiest (R7).
- **V5** Bevestiging via bevestigingspagina met referentienummer; e-mail in fase 6.

Gevolg voor het projectplan (v1.1): R2 dekt nu ook BR13; R7 omvat blokkeren en het afsluiten van afspraken. Geen nieuwe requirements, geen scopegroei buiten R7.

Ongewijzigd: de oplossing tegen dubbele boekingen (exclusion constraint) blijft een voorstel tot de spike in fase 3. Bewijsstatus: documenten BUILT en goedgekeurd; geen code, geen commit.

## 2026-12-17 — fase 1: technische analyse (concept)

**Context:** eerste deliverable van fase 1, `docs/02-technische-analyse.md`.

**Bevindingen:**

- Booking Core Model: Service, Customer, Appointment (+ AppointmentItem met prijs/duur-snapshot), Payment, PaymentEvent (webhook-inbox), Refund, AvailabilityRule, Closure. Productverkoop hergebruikt Payment/PaymentEvent/Refund, als validatie van de betaalabstractie.
- Afspraakstatussen: HELD, CONFIRMED, EXPIRED, drie annuleringsvarianten, NO_SHOW, COMPLETED; statussen gaan alleen vooruit.
- Beschikbaarheid: kandidaat vrij als `[start, start + duur + 15 min)` geen actief blok overlapt en `start + duur ≤ 18:00`; 24-uursgrens per exact starttijdstip.
- Gelijktijdigheid: check-then-insert is een race condition. Vergeleken: exclusion constraint (A), rij-lock per dag (B), serializable (C), unieke starttijd (D, werkt niet bij verschillende duur).

**Voorstel (nog geen besluit):** A, PostgreSQL exclusion constraint met `btree_gist`, plus het opruimen van verlopen HELD-afspraken in dezelfde transactie en via een periodieke taak. Voordeel: de database dwingt BR12 af, ook bij codefouten. Nadeel: onbekend terrein voor Eric; constraint kan geen `now()` gebruiken. Meetmethode: gelijktijdigheidstest met parallelle reserveringen moet precies één succes opleveren. Bewijsstatus: PLANNED; eerst een spike in fase 3.

**Webhooks:** inbox met unieke `(provider, event_id)`, alleen vooruit-overgangen, periodieke statusopvraag bij gemiste events, handtekeningcontrole ook bij de nep-provider.

**Referentieprototype:** overnemen als patroon (centen, Pydantic + 503, React laad/leeg/fout/retry, expliciete seed); vervangen (gemockte DB-tests → echte PostgreSQL, geen migraties → migraties, lege-schema-truc → testdatabase); niet overnemen (verouderde pins, `postgres/postgres`, open poort 5432). Geen code gekopieerd.

**Open:** V1 te late betaling, V2 meerdere diensten per afspraak, V3 blokkeren van tijd (vereist change request CR1 op de persona), V4 wie NO_SHOW/COMPLETED zet, V5 bevestiging zonder e-mail. Bewijsstatus document: BUILT (concept); geen code, geen commit.

## 2026-12-17 — projectplan goedgekeurd; fase 0 (Define) afgerond

Eric heeft het projectplan zonder wijzigingen goedgekeurd; versie 1.0. Daarmee liggen vast: leerdoelen L1–L6, requirements R1–R12 met acceptatiecriteria, fasering 0–7, validatiestrategie en risicoanalyse. Release 1 = boeken met aanbetaling (nep-betaalprovider); productverkoop, echte provider in testmodus en verplaatsen volgen in fase 6. Fase 0 is afgerond met twee goedgekeurde deliverables (persona v1.0, projectplan v1.0).

Volgende fase: 1 — Technische analyse (Booking Core Model, beschikbaarheidsalgoritme, gelijktijdigheid, analyse van het referentieprototype). Nog open uit eerdere items: werknaam definitief, IaC-tool en Azure-diensten (fase 2). Bewijsstatus: documenten BUILT en goedgekeurd; geen code, geen commit, geen cloud.

## 2026-12-15 — persona-briefing goedgekeurd

Eric heeft de persona-briefing (Noa / Studio Noa, bedrijfsregels BR1–BR12 en PR1–PR4) zonder wijzigingen goedgekeurd; versie 1.0. Hiermee liggen de eisen vast waartegen requirements R1–R12 worden getoetst. Wijzigingen vanaf nu alleen via change request met datum en reden. Het projectplan blijft concept v0.1; de werknaam "Studio Noa" blijft voorlopig en moet vóór publicatie gecontroleerd worden. Bewijsstatus: documenten BUILT; geen code, geen commit.

## 2026-12-15 — projectstart: Define-fase

**Context:** nieuw leerproject, los van een eerder gestopt klanttraject (privéarchief, alleen referentie). Doel: groei richting Forward Deployed Engineer met een werkende, testbare boekings- en verkoopwebsite op Azure. Aanpak en documentenset volgen Erics afstudeerproject.

**Besluiten van Eric (2026-12-15):**

1. **Opnieuw beginnen in een nieuwe map en repository**; het oude prototype dient alleen als referentie. Alternatief: kopie van de oude repo. Afgewezen omdat die geschiedenis en documenten naar de oorspronkelijke klant herleidbaar zijn. Nadeel: werkende code opnieuw schrijven; voordeel: schoon ontwerp vanaf het domeinmodel en geen herleidbare gegevens.
2. **Tech stack: Python (FastAPI), React/TypeScript, PostgreSQL, Docker; cloud: Azure.** Hiermee is de eerdere open vraag Python versus TypeScript/Node.js voor de backend beslist ten gunste van Python. Nadeel: wijkt af van Erics algemene voorkeursstack (Node.js); voordeel: aansluiting op bestaande kennis uit het prototype, zodat de leertijd naar cloud gaat.
3. **Boeken: eigen systeem; betalen: eerst lokale nep-provider, later een echte provider in testmodus; geen extern boekingsplatform** (besloten in het eerdere traject, hier overgenomen).

**Voorstellen in deze fase (nog niet goedgekeurd):** persona "Noa / Studio Noa" met bedrijfsregels BR1–BR12 en PR1–PR4; requirements R1–R12; fasering 0–7; release 1 = boeken, productverkoop in fase 6.

**Open:**

- Werknaam bevestigen. "Studio Noa" is een werknaam; vóór publicatie controleren of die naam niet bij een bestaand bedrijf hoort.
- IaC-tool (Bicep of Terraform) en Azure-diensten: besluit in fase 2.
- Azure-gratis tegoed en tiers: niet gecontroleerd; eerst uitzoeken in fase 2, vóór een account of resource wordt aangemaakt.

**Bewijsstatus:** documenten BUILT (concept). Geen code, geen cloudaccount, geen kosten. Git-repository geïnitialiseerd op `main`, nog zonder commit.
