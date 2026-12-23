# Begrippenlijst

Studio Noa (werknaam) — boekings- en verkoopplatform
Gemaakt door: Eric
Versienummer: 1.0
Datum: 18-12-2026

## Inhoudsopgave

1. Inleiding
2. Web en netwerk
3. HTTP-statuscodes in dit project
4. API's en integratie
5. Betalen
6. Database
7. Architectuur en ontwerp
8. Frontend
9. Ontwikkelen en testen
10. Containers, cloud en DevOps
11. Beveiliging
12. Domein: boekingen en statussen
13. Projectmethode en afkortingen
14. Onderhoud van deze lijst
Bronnenlijst

## 1. Inleiding

Dit document verklaart de vaktermen die in de projectdocumenten 00–05 voorkomen. Het is bedoeld voor twee lezers: Eric, om elk begrip in eigen woorden te kunnen uitleggen (leerdoel L6), en reviewers die de documenten lezen zonder elke term te kennen.

Per begrip staan drie dingen: wat het betekent, een vergelijking of voorbeeld waar dat helpt, en waar het in dit project terugkomt. De begrippen zijn per onderwerp gegroepeerd en daarbinnen alfabetisch gesorteerd.

## 2. Web en netwerk

| Begrip | Betekenis | In dit project |
|---|---|---|
| **Browser** | Programma waarmee een gebruiker websites bekijkt (Chrome, Safari, Edge). Voert de frontendcode uit. | De klant en Noa gebruiken alleen een browser; er is geen app. |
| **Client / server** | De client vraagt iets op (meestal de browser), de server antwoordt (de API). | De React-frontend is de client, de FastAPI-API de server. |
| **Cookie** | Klein stukje tekst dat de server in de browser opslaat en dat de browser bij elk volgend verzoek automatisch terugstuurt. | Het sessiecookie houdt Noa ingelogd in het beheer (doc 04 §11). |
| **CORS** (Cross-Origin Resource Sharing) | Browserregel die bepaalt of een website een API op een **ander** domein mag aanroepen. De server geeft aan welke domeinen zijn toegestaan. | Alleen het domein van de frontend mag de API aanroepen (doc 04 §11). |
| **Domein** | De leesbare naam van een website, bijvoorbeeld `voorbeeld.nl`. | Frontend en API krijgen in Azure eigen adressen; dat raakt CORS en cookies (doc 04 §17). |
| **Header** | Extra regel met informatie bij een HTTP-verzoek of -antwoord, zoals `Content-Type: application/json`. | `Idempotency-Key` en `Fake-Signature` zijn headers (doc 04 §8–9). |
| **HTTP** (HyperText Transfer Protocol) | De taal waarin browser en server met elkaar praten: een **verzoek** (request) met een methode en pad, en een **antwoord** (response) met een statuscode en inhoud. Zonder versleuteling. | Alle communicatie tussen frontend, API en betaalprovider is HTTP; lokaal zonder versleuteling. |
| **HTTP-methode** | Het soort verzoek. `GET` = ophalen, `POST` = iets aanmaken of een actie starten, `DELETE` = verwijderen. | Zie de endpointtabel in doc 04 §9. |
| **HTTPS** | HTTP over een versleutelde verbinding (TLS). Niemand onderweg kan meelezen of de inhoud aanpassen. Het slotje in de adresbalk. | Verplicht in Azure; het sessiecookie is `Secure` en gaat alleen over HTTPS. |
| **JSON** (JavaScript Object Notation) | Tekstformaat voor gestructureerde gegevens: `{"naam": "Noa", "prijs_cents": 4500}`. | Alle API-verzoeken en -antwoorden zijn JSON. |
| **localhost / 127.0.0.1** | Het adres van je eigen computer. Wat alleen hierop luistert, is niet bereikbaar vanaf het netwerk. | De lokale database bindt alleen aan `127.0.0.1` (doc 04 §11). |
| **Poort** | Nummer dat aangeeft welk programma op een computer een verbinding ontvangt. PostgreSQL gebruikt standaard 5432. | De spike gebruikte poort 55432 om botsingen te voorkomen. |
| **Request / response** | Verzoek en antwoord in HTTP. Elk verzoek krijgt precies één antwoord. | — |
| **TLS** (Transport Layer Security) | De versleuteling onder HTTPS. Gebruikt certificaten om te bewijzen dat je met de echte server praat. | Azure regelt de certificaten voor Static Web Apps en Container Apps. |
| **URL** | Volledig webadres: protocol, domein, pad en eventueel parameters, bijvoorbeeld `https://…/api/availability?date=2027-01-12`. | De statuspagina-URL bevat het `public_token` (doc 04 §5). |

## 3. HTTP-statuscodes in dit project

Een statuscode is het getal in een HTTP-antwoord dat aangeeft hoe het verzoek is afgelopen. 2xx = gelukt, 4xx = fout van de aanvrager, 5xx = fout van de server. Onderstaande tabel bevat alleen de codes die in doc 04 §9 worden gebruikt.

| Code | Naam | Betekenis in dit project |
|---|---|---|
| 200 | OK | Opgevraagde gegevens of uitgevoerde actie. |
| 201 | Created | Reservering of betaling is aangemaakt. |
| 204 | No Content | Gelukt, geen inhoud nodig (bijv. webhook verwerkt, uitgelogd). |
| 400 | Bad Request | Ongeldig verzoek; hier vooral: webhookhandtekening klopt niet. |
| 401 | Unauthorized | Niet ingelogd voor het beheer. |
| 404 | Not Found | Onbekende afspraak of token. |
| 409 | Conflict | Verzoek botst met de huidige toestand: slot is bezet, reservering verlopen, afspraak niet (meer) te annuleren. |
| 422 | Unprocessable Entity | Invoer heeft de verkeerde vorm, bijv. een ongeldige datum (Pydantic-validatie). |
| 500 | Internal Server Error | Er ging iets mis op de server. Bij een webhook betekent dit: "stuur later opnieuw". |
| 503 | Service Unavailable | De server werkt, maar een onderdeel niet (bijv. de database). Gebruikt door `/health/ready`. |

Het onderscheid tussen 4xx en 5xx is belangrijk: bij 4xx moet de aanvrager iets anders doen, bij 5xx kan hetzelfde verzoek later wél slagen.

## 4. API's en integratie

| Begrip | Betekenis | In dit project |
|---|---|---|
| **Adapter** | Stuk code dat een externe dienst vertaalt naar de interface die je eigen code verwacht. Vergelijk een reisstekker. | `FakeProviderAdapter` nu, `StripeAdapter` in fase 6 (doc 04 §3). |
| **API** (Application Programming Interface) | Afgesproken manier waarop programma's met elkaar praten. Bij een web-API: welke URL's er zijn, wat je meestuurt en wat je terugkrijgt. | De FastAPI-backend is de API van het platform; de betaalprovider heeft ook een API. |
| **Contract / interface** | Vastgelegde afspraak over welke functies een onderdeel aanbiedt, zonder te zeggen hoe ze werken. | `PaymentProvider` en `Clock` (doc 04 §3 C4). |
| **DTO** (Data Transfer Object) | Eenvoudig object dat alleen gegevens tussen lagen of systemen vervoert, zonder logica. | `ProviderPayment` en `WebhookNotice` (doc 04 §3). |
| **Endpoint** | Eén specifiek adres plus methode van een API, bijvoorbeeld `POST /api/appointments`. | Volledige lijst in doc 04 §9. |
| **Idempotentie** | Een handeling is idempotent als je haar één of tien keer kunt uitvoeren met **hetzelfde resultaat**. Vergelijk de liftknop: vaker drukken laat de lift niet vaker komen. | Kernprincipe voor webhooks, reserveren, terugbetalen en de onderhoudstaak (doc 04 §8–10). |
| **Idempotentiesleutel** (Idempotency-Key) | Unieke waarde die de aanvrager meestuurt, zodat de ontvanger een herhaald verzoek herkent en hetzelfde antwoord teruggeeft in plaats van het opnieuw uit te voeren. | Per boekingspoging een UUID uit de frontend; ook bij betalingen en terugbetalingen (doc 04 §9). |
| **Inbox-patroon** | Inkomende berichten eerst opslaan en daarna verwerken, met een markering "verwerkt". Zo gaat niets verloren en wordt niets dubbel verwerkt. | Tabel `payment_event` met `processed_at` (doc 04 §8). |
| **Polling / afstemming** | Periodiek zelf de status opvragen in plaats van te wachten op een melding. | De onderhoudstaak vraagt de status op van betalingen die te lang PENDING zijn (doc 04 §10). |
| **REST** | Veelgebruikte stijl voor web-API's: alles is een "resource" met een eigen URL, bewerkt met standaard HTTP-methoden. | `/api/appointments/{token}` is een resource (doc 04 §9). |
| **Webhook** | De omgekeerde richting van een API-aanroep: een externe dienst roept **jouw** server aan zodra er iets gebeurt. Vergelijk een pakketdienst die belt als het pakket er is. | De betaalprovider meldt via een webhook dat een betaling is gewijzigd (doc 04 §8). |

## 5. Betalen

| Begrip | Betekenis | In dit project |
|---|---|---|
| **Betaalpagina / checkout** | Pagina van de betaalprovider waar de klant betaalt. Het platform ziet nooit kaart- of bankgegevens. | `checkout_url` uit `create_payment` (doc 04 §8). |
| **Betaalprovider / PSP** | Bedrijf dat betalingen afhandelt, zoals Stripe of Mollie. | Nu de eigen nep-provider (A1), later Stripe in testmodus (A2). |
| **Nep-provider / fake** | Eigen nagebootste betaalprovider die zich gedraagt als de echte, inclusief foutscenario's. | Aparte container met scenariomodus (doc 04 §8, PB-08). |
| **Refund** | Terugbetaling van (een deel van) een betaling. | Annulering > 48 uur, annulering door Noa, late betaling op bezet slot. |
| **Sandbox / testmodus** | Omgeving van een echte provider waarin niets echt wordt betaald. | Stripe-sandbox in fase 6 (PB-25). |
| **Restant** | Het deel van het totaalbedrag dat na de aanbetaling nog open staat. | Wordt in de salon betaald; de statuspagina toont het (PB-13). |

## 6. Database

| Begrip | Betekenis | In dit project |
|---|---|---|
| **Alembic** | Python-hulpmiddel voor databasemigraties bij SQLAlchemy. | Alle schemawijzigingen (doc 04 §5, PB-04). |
| **btree_gist** | PostgreSQL-extensie die gewone waarden (zoals getallen) bruikbaar maakt in een GiST-index. | Niet nodig voor één agenda; wel bij meerdere medewerkers (spike 01). |
| **Constraint** | Regel die de database zelf bewaakt; een wijziging die de regel breekt, wordt geweigerd. Voorbeelden: uniek, niet leeg, `prijs >= 0`. | Elke tabel in doc 04 §5 heeft constraints. |
| **Exclusion constraint** | Constraint die weigert dat twee rijen "botsen" volgens een operator, hier: tijdsbereiken die overlappen (`&&`). | `appointment_no_overlap` voorkomt dubbele boekingen (BR12). |
| **Extensie** | Aanvulling op PostgreSQL die extra functies toevoegt. In Azure moet je extensies eerst toestaan. | `btree_gist` (zie boven). |
| **GiST** | Indextype in PostgreSQL dat geschikt is voor bereiken en ruimtelijke data, en nodig is voor exclusion constraints. | Gebruikt door `appointment_no_overlap`. |
| **Halfopen interval `[)`** | Bereik waarvan het begin erbij hoort en het einde niet. 10:00–11:00 en 11:00–12:00 overlappen dan niet. | Aansluitende afspraken zijn toegestaan (H3). |
| **Index** | Hulpstructuur waarmee de database snel rijen vindt, vergelijkbaar met het register achterin een boek. | De exclusion constraint gebruikt een GiST-index. |
| **jsonb** | PostgreSQL-kolomtype dat JSON opslaat in een doorzoekbare vorm. | `payment_event.payload` (doc 04 §5). |
| **Migratie** | Klein, genummerd script dat het databaseschema één stap verandert. Zo is het schema overal gelijk en reproduceerbaar. | Alembic-migraties; in Azure als aparte job (doc 04 §14). |
| **ORM** (Object-Relational Mapper) | Bibliotheek die tabellen en rijen vertaalt naar objecten in code. | SQLAlchemy. |
| **PostgreSQL** | Open-source relationele database. | Hoofddatabase, lokaal en in Azure. |
| **Primaire sleutel / unieke sleutel** | Primaire sleutel: identificeert één rij. Unieke sleutel: een combinatie van kolommen die maar één keer mag voorkomen. | Uniek `(provider, event_id)` herkent dubbele webhooks. |
| **Race condition** | Fout die alleen optreedt als twee handelingen precies tegelijk gebeuren, bijvoorbeeld twee klanten die hetzelfde slot reserveren. | Hoofdrisico R4; opgelost met de exclusion constraint. |
| **Rollback** | Een transactie terugdraaien alsof ze nooit is gebeurd. | De spike eindigt met `ROLLBACK`, zodat niets achterblijft. |
| **Schema** | De opbouw van de database: tabellen, kolommen en constraints. | Doc 04 §5. |
| **Seed data** | Startgegevens die je bewust in een lege database zet. | Diensten en werktijden uit de persona, alleen via een expliciet commando (PB-04). |
| **Serializable** | Strengste isolatieniveau van transacties: de database doet alsof alle transacties na elkaar liepen. Veilig maar foutgevoelig bij drukte. | Overwogen en afgewezen ten gunste van de exclusion constraint (doc 02 §6). |
| **SQL** | De taal om een relationele database te bevragen en te wijzigen. | Via SQLAlchemy, altijd met parameters (doc 04 §11). |
| **SQLAlchemy** | Python-bibliotheek voor databasetoegang (ORM). | Repositories in de infrastructuurlaag. |
| **timestamptz** | PostgreSQL-type voor een tijdstip mét tijdzone; opgeslagen in UTC. | Alle tijden in het datamodel (U4). |
| **Transactie** | Groep databasewijzigingen die als één geheel slaagt of mislukt. | Reserveren, webhookverwerking en annuleren gebeuren elk in één transactie. |
| **tstzrange** | PostgreSQL-type voor een tijdsbereik met tijdzone, zoals `[10:00, 11:15)`. | Basis van de exclusion constraint. |
| **UTC / Europe/Amsterdam** | UTC is de wereldstandaardtijd zonder zomertijd; Europe/Amsterdam is de lokale tijdzone inclusief zomertijd. | Opslaan in UTC, tonen en rekenen in Amsterdamse tijd (U4). |

## 7. Architectuur en ontwerp

| Begrip | Betekenis | In dit project |
|---|---|---|
| **Backend / frontend** | Backend: het deel op de server (logica, database). Frontend: het deel in de browser (wat de gebruiker ziet). | FastAPI-backend, React-frontend. |
| **Booking Core Model** | Het eigen, providerneutrale datamodel voor boekingen in dit project. | Doc 02 §3. |
| **C4-model** | Manier om software te tekenen op vier zoomniveaus: Context, Containers, Componenten, Code. Let op: een "container" in C4 is een los draaiend onderdeel, niet per se een Docker-container. | Doc 04 §3. |
| **Clock** | Interface die de huidige tijd levert, zodat tests elk tijdstip kunnen naspelen. | OD3 (doc 04 §2). |
| **Component** | Onderdeel binnen een container met één duidelijke taak, bijvoorbeeld `BookingService`. | Doc 04 §3 C3. |
| **Dependency injection** | Een onderdeel krijgt wat het nodig heeft (database, klok, provider) van buiten aangereikt, in plaats van het zelf aan te maken. Maakt vervangen en testen eenvoudig. | `Clock` en `PaymentProvider` worden geïnjecteerd. |
| **Domeinlaag** | De laag met de bedrijfsregels, zonder frameworks of database. | `domain/` (doc 04 §4). |
| **FastAPI** | Python-framework om web-API's te bouwen. | API en nep-provider. |
| **Gelaagde architectuur** | Code opgedeeld in lagen met elk een eigen verantwoordelijkheid; afhankelijkheden lopen één kant op. | `api` → `application` → `domain` ← `infrastructure`. |
| **Pydantic** | Python-bibliotheek die invoer en uitvoer controleert tegen een beschreven vorm. | Validatie op elke route (422 bij fouten). |
| **Repository** | Onderdeel dat het ophalen en opslaan van één soort gegevens verbergt achter eenvoudige functies. | Infrastructuurlaag (doc 04 §3). |
| **Snapshot** | Kopie van gegevens op een bepaald moment, die niet meeverandert. | `appointment_item` bewaart prijs en duur van het boekmoment. |
| **Statusmodel / state machine** | Vaste lijst van toestanden en toegestane overgangen daartussen. Niet-genoemde overgangen worden geweigerd. | Afspraak- en betaalstatussen (doc 04 §6). |
| **Use case / service** | Eén handeling van een gebruiker, uitgewerkt als stappen: bijv. "reserveer een slot". | `application/` (doc 04 §4). |

## 8. Frontend

| Begrip | Betekenis | In dit project |
|---|---|---|
| **AbortController** | Browserfunctie om een lopend verzoek af te breken, bijv. als de gebruiker wegnavigeert. | Patroon overgenomen uit het referentieprototype. |
| **React** | JavaScript-bibliotheek om gebruikersinterfaces te bouwen uit componenten. | Frontend. |
| **React Router** | Bibliotheek voor meerdere pagina's (routes) binnen een React-app. | Boekingsflow, statuspagina, beheer (doc 04 §13). |
| **SPA** (Single Page Application) | Website die één keer laadt en daarna in de browser van scherm wisselt zonder hele pagina's opnieuw op te halen. | De frontend. |
| **Toegankelijkheid** | Bruikbaar voor iedereen, ook met alleen een toetsenbord of een schermlezer. | R12, PB-18. |
| **TypeScript** | JavaScript met types, zodat fouten eerder worden gevonden. | Frontendcode. |
| **Vite** | Snelle ontwikkelserver en bouwtool voor frontendprojecten. | Lokale frontend met proxy naar de API. |

## 9. Ontwikkelen en testen

| Begrip | Betekenis | In dit project |
|---|---|---|
| **Acceptatiecriterium** | Waarneembare voorwaarde waaraan een backlog-item moet voldoen om af te zijn. | Elk PB-item (doc 05). |
| **Branch / commit / merge** | Git-begrippen. Commit: vastgelegde wijziging. Branch: aparte werklijn. Merge: een branch samenvoegen met een andere. | Per fase een branch; nooit automatisch naar `main`. |
| **Definition of done** | Algemene voorwaarden die voor elk item gelden voordat het "af" is. | Doc 05 §2, AGENTS.md §9. |
| **Fixture** | Vaste testgegevens of een vaste testopstelling die elke test opnieuw gebruikt. | Testdatabase en vaste `Clock` in tests. |
| **Gelijktijdigheidstest** | Test die meerdere verzoeken tegelijk afvuurt om race conditions te vinden. | S4, PB-07. |
| **Integratietest** | Test die meerdere onderdelen samen test, bijvoorbeeld code plus echte database. | Tegen een echte PostgreSQL-testdatabase. |
| **Lint / typecontrole** | Automatische controle van code op stijl- en typefouten zonder de code uit te voeren. | Eerste stap in de pipeline (PB-20). |
| **MoSCoW** | Prioriteren in Must, Should, Could en Won't have. | Backlogprioriteiten (doc 05). |
| **MVP** (Minimum Viable Product) | Kleinste versie die al echte waarde levert en te testen is. | Fase 4: lokale MVP. |
| **Pull request** | Verzoek om een branch samen te voegen, met review en automatische controles. | Trigger voor de CI-pipeline. |
| **Spike** | Kort, wegwerpbaar experiment dat één onzekerheid wegneemt voordat je gaat bouwen. | Spike 01: exclusion constraint. |
| **Unittest** | Test van één klein onderdeel los van database en netwerk. | Domeinregels zoals beschikbaarheid en annuleren. |
| **User story** | Wens geformuleerd als "Als [rol] wil ik [gedrag] zodat [waarde]". | Elk PB-item. |

## 10. Containers, cloud en DevOps

| Begrip | Betekenis | In dit project |
|---|---|---|
| **Application Insights** | Azure-dienst voor traces, fouten en prestaties van een applicatie. | Observability (A5, doc 04 §12). |
| **Azure** | Cloudplatform van Microsoft. | Doelplatform (A3). |
| **B1MS** | Kleinste "burstable" serverformaat van Azure PostgreSQL Flexible Server; valt 12 maanden in het gratis aanbod. | Database in Azure (A3). |
| **Budgetalarm** | Melding wanneer de kosten een grens passeren. | EUR 5 (A8). |
| **CI/CD** | Continuous Integration: bij elke wijziging automatisch bouwen en testen. Continuous Delivery/Deployment: automatisch uitrollen. | GitHub Actions (doc 04 §14). |
| **Container** | Afgesloten pakket met een programma en alles wat het nodig heeft, dat overal hetzelfde draait. | API, nep-provider, onderhoudstaak, database. |
| **Container Apps** | Azure-dienst die containers draait zonder dat je servers beheert. | API en nep-provider. |
| **Container Apps Job** | Container die op een schema of eenmalig draait en daarna stopt. | Onderhoudstaak en migratiejob. |
| **Container registry** | Opslagplaats voor container-images. GHCR is die van GitHub, ACR die van Azure. | Keuze in fase 5 (A4). |
| **Cron** | Notatie voor terugkerende tijdstippen, bijv. `* * * * *` = elke minuut. | Schema van de onderhoudstaak. |
| **Docker** | Hulpmiddel om containers te bouwen en te draaien. | Lokale ontwikkeling en de spike. |
| **Docker Compose** | Bestand en commando om meerdere containers samen te starten. | Lokale volledige stack (PB-03). |
| **GitHub Actions** | Ingebouwde CI/CD van GitHub. | Pipeline (A7, PB-20, PB-22). |
| **Health check** | Endpoint waarmee een platform controleert of een applicatie gezond is. `live`: proces draait; `ready`: kan verkeer aan (database bereikbaar). | `/health/live`, `/health/ready`. |
| **IaC** (Infrastructure as Code) | Infrastructuur beschrijven in code-bestanden in plaats van met de hand in een portal klikken. Herhaalbaar en reviewbaar. | Terraform (A6, R10). |
| **Image** | Het bouwplan of sjabloon waaruit een container wordt gestart. | Eén image voor API en onderhoudstaak. |
| **Key Vault** | Azure-kluis voor secrets. | Alle secrets in Azure (A5). |
| **Log Analytics** | Azure-dienst die logs centraal verzamelt en doorzoekbaar maakt. | Observability (A5). |
| **Managed identity** | Identiteit die Azure automatisch aan een dienst geeft, zodat die zonder wachtwoord bij andere Azure-diensten kan. | Container Apps lezen Key Vault (doc 04 §11). |
| **Observability** | Mate waarin je van buitenaf kunt zien wat een systeem doet, via logs, metrics en traces. | R11, doc 04 §12. |
| **OIDC** (OpenID Connect) | Standaard waarmee GitHub Actions per run een kortlevend bewijs krijgt dat Azure vertrouwt, zodat er geen vast wachtwoord in GitHub staat. | Pipeline-authenticatie (A7). |
| **OpenTelemetry** | Open standaard voor het verzamelen van traces, metrics en logs. | Koppeling naar Application Insights. |
| **Pipeline** | Vaste reeks geautomatiseerde stappen: bouwen, testen, uitrollen. | Doc 04 §14. |
| **Remote state** | Terraform houdt bij wat er al gebouwd is in een state-bestand; remote state bewaart dat centraal in plaats van op je laptop. | Azure Storage (A6). |
| **Replica / min. 0 replicas** | Een replica is een draaiende kopie van een container. Met minimaal 0 stopt de dienst helemaal als er geen verkeer is, en kost dan bijna niets. | API in Azure (A8). |
| **Resourcegroep** | Map in Azure waarin bij elkaar horende resources staan. | Eén resourcegroep per omgeving. |
| **Revisie** | Versie van een Container App; bij een nieuwe uitrol ontstaat een nieuwe revisie. | Migratiejob draait vóór de nieuwe revisie. |
| **Static Web Apps** | Azure-dienst voor het hosten van frontends. | Frontend (A3). |
| **Terraform** | IaC-hulpmiddel dat infrastructuur bij verschillende clouds beschrijft en aanmaakt. `plan` toont wat verandert, `apply` voert het uit. | Gekozen boven Bicep (A6). |

## 11. Beveiliging

| Begrip | Betekenis | In dit project |
|---|---|---|
| **Argon2** | Moderne, bewust langzame hashfunctie voor wachtwoorden. | Beheerwachtwoord (doc 04 §11). |
| **Authenticatie** | Vaststellen wie iemand is (inloggen). | Beheer-inlog. |
| **`.env`** | Lokaal bestand met configuratie en secrets; staat niet in Git. `.env.example` toont de vorm zonder echte waarden. | Lokale configuratie (PB-03). |
| **Hash** | Eenrichtingsberekening: van wachtwoord naar een vaste code, maar niet terug. | Wachtwoord wordt nooit leesbaar opgeslagen. |
| **HMAC** | Handtekening met een gedeeld geheim: bewijst dat een bericht van de juiste afzender komt en onderweg niet is veranderd. | Webhookhandtekening van de nep-provider (doc 04 §8). |
| **HttpOnly / Secure / SameSite** | Cookie-instellingen. HttpOnly: JavaScript kan het cookie niet lezen. Secure: alleen via HTTPS. SameSite=Strict: niet meegestuurd vanaf andere websites. | Sessiecookie beheer. |
| **Onraadbaar token** | Lange willekeurige waarde die als sleutel werkt; raden is praktisch onmogelijk. | `public_token` voor de statuspagina (128 bits). |
| **Replay-aanval** | Een onderschept, geldig bericht later opnieuw versturen. | Tegengegaan met een tijdstempel in de handtekening (max. 5 minuten). |
| **Secret** | Geheime waarde zoals een wachtwoord, sleutel of verbindingsreeks. | Nooit in Git; in Azure in Key Vault. |
| **Sessie** | Periode waarin een ingelogde gebruiker herkend wordt zonder opnieuw in te loggen. | 8 uur voor het beheer. |

## 12. Domein: boekingen en statussen

| Begrip | Betekenis | In dit project |
|---|---|---|
| **Aanbetaling** | EUR 25 vooraf, verrekend met het totaalbedrag. | BR5. |
| **Blokkade (Closure)** | Periode waarin Noa niet boekbaar is, bijv. vakantie. | BR13, PB-17. |
| **Buffer** | 15 minuten na elke afspraak waarin niets anders gepland wordt. | BR2. |
| **Display-code** | Korte leesbare code zoals `SN-7K3Q9`, voor contact; geeft geen toegang. | Doc 04 §5. |
| **HELD** | Slot is 15 minuten vastgehouden in afwachting van betaling. | BR7. |
| **CONFIRMED** | Aanbetaling ontvangen; afspraak staat vast. | BR8. |
| **EXPIRED** | Vasthoudtijd verlopen zonder betaling. | BR7, V1. |
| **CANCELLED_REFUNDED / _FORFEITED / _BY_ARTIST** | Geannuleerd met terugbetaling (> 48 uur), zonder terugbetaling (≤ 48 uur), of door Noa (altijd terugbetaling). | BR9, BR11. |
| **NO_SHOW / COMPLETED** | Klant kwam niet / afspraak heeft plaatsgevonden. Alleen na de starttijd door Noa te zetten. | V4. |
| **PENDING / PAID / FAILED / EXPIRED / REFUNDED** | Statussen van een betaling. PAID wordt nooit meer FAILED. | Doc 04 §6. |
| **Slot** | Mogelijke starttijd voor een afspraak (op :00 en :30). | BR4. |
| **Vasthoudtijd (hold)** | De 15 minuten dat een slot gereserveerd blijft tijdens het betalen. | BR7. |
| **Werktijden** | Dinsdag–zaterdag 10:00–18:00. | BR1. |

## 13. Projectmethode en afkortingen

| Afkorting / begrip | Betekenis |
|---|---|
| **A1–A8** | Besluiten uit het ontwerponderzoek (doc 03). |
| **BR1–BR13** | Bedrijfsregels voor afspraken (doc 00). |
| **Bewijsstatus** | PLANNED (voorgesteld), BUILT (gebouwd), VERIFIED (getest met bewijs), DELIVERED (opgeleverd). |
| **ERD** | Entity Relationship Diagram: tekening van tabellen en hun relaties. |
| **FDE** | Forward Deployed Engineer: engineer die bij klanten software bouwt, koppelt en in productie brengt. Het loopbaandoel achter dit project. |
| **H1–H4** | Hypothesen van spike 01 (doc 04 §5). |
| **L1–L6** | Leerdoelen (doc 01). |
| **OD1–OD6** | Ontwerpdoelen (doc 04 §2). |
| **PB-01–PB-30** | Backlog-items (doc 05). |
| **Persona** | Verzonnen maar realistische klant (Noa / Studio Noa) waarvoor het systeem wordt gebouwd. |
| **PR1–PR4** | Productregels voor de webwinkel (doc 00). |
| **R1–R12** | Requirements (doc 01). |
| **S1–S17** | Testscenario's (doc 02). |
| **Traceability matrix** | Tabel die laat zien hoe een probleem leidt tot een requirement, een ontwerpprincipe en een ontwerpkeuze. |
| **U1–U6** | Uitgangspunten uit de technische analyse (doc 02). |
| **V1–V5** | Besluiten uit de technische analyse (doc 02). |

## 14. Onderhoud van deze lijst

Nieuwe begrippen worden toegevoegd zodra ze in een projectdocument voorkomen, in de passende categorie en alfabetisch. Elke aanpassing verhoogt het versienummer. Zo blijft de lijst bruikbaar als naslag bij het eindverslag en de presentatie.

## Bronnenlijst

### Interne bronnen

Eric. (2026). *Projectdocumenten 00–05* (persona-briefing t/m product backlog). Projectdocumentatie salon-platform.
Gebruikt om vast te stellen welke begrippen in het project voorkomen en hoe ze daar worden gebruikt.

### Externe bronnen

De definities zijn algemene vakkennis en in eigen woorden geschreven. Voor de details van specifieke technologieën wordt verwezen naar de bronnenlijsten van [document 03](03-ontwerponderzoek-advies.md) en [document 04](04-technisch-ontwerp.md).
