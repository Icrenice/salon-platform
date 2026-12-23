# Technisch ontwerp

Studio Noa (werknaam) — boekings- en verkoopplatform
Gemaakt door: Eric
Versienummer: 1.1
Datum: 18-12-2026
Status: v1.0 en v1.1 goedgekeurd door Eric op 18-12-2026; v1.1 verwerkt de review van het testplan: blokkade en buffer verduidelijkt (§7), betalingsstatus volgt alleen de provider (§10)

## Inhoudsopgave

1. Inleiding
2. Ontwerpdoelen en uitgangspunten
3. C4-model
4. Globale architectuur
5. Datamodel
6. Statusmodel en bedrijfslogica
7. Beschikbaarheidsontwerp
8. Betaalintegratielaag
9. API-ontwerp
10. Achtergrondtaken
11. Beveiliging
12. Foutafhandeling, logging en observability
13. Frontendontwerp
14. Deployment-architectuur en CI/CD
15. Projectstructuur
16. Traceability matrix
17. Risico's van het ontwerp
18. Conclusie technisch ontwerp
Bronnenlijst

## 1. Inleiding

De [technische analyse](02-technische-analyse.md) heeft het Booking Core Model, de statussen en de grootste risico's vastgesteld: dubbele boekingen door gelijktijdige aanvragen en onbetrouwbare betaalmeldingen. Het [ontwerponderzoek & advies](03-ontwerponderzoek-advies.md) heeft daarna de oplossingsrichting gekozen: een eigen boekingssysteem met een nep-betaalprovider, gehost op Azure, uitgerold met Terraform en GitHub Actions (besluiten A1–A8).

Dit document beschrijft **hoe** de oplossing is opgebouwd: welke onderdelen er zijn, welke verantwoordelijkheid elk onderdeel heeft, hoe de data is gestructureerd en hoe de onderdelen samenwerken. Dit document beschrijft niet de concrete code; dat gebeurt in het realisatiedocument (fase 4–6). Hoe de werking wordt aangetoond, staat in het testplan.

Lezers zijn Eric als engineer en reviewers die het ontwerp willen controleren tegen de requirements.

## 2. Ontwerpdoelen en uitgangspunten

De ontwerpdoelen volgen uit de requirements (R1–R12) en de uitgangspunten U1–U6 uit de technische analyse.

### OD1 — De database bewaakt de kernregel

Dubbele boekingen (BR12) worden geweigerd door een databaseconstraint, niet alleen door applicatiecode. Hierdoor blijft de regel gelden bij codefouten, gelijktijdige verzoeken en meerdere API-instanties in Azure.

### OD2 — Het domein is onafhankelijk van frameworks en providers

Statusregels, beschikbaarheid en tariefregels staan in een domeinlaag zonder FastAPI, SQLAlchemy of providerspecifieke code. Hierdoor zijn deze regels met snelle unittests te controleren en is de betaalprovider uitwisselbaar (L2).

### OD3 — Tijd is een afhankelijkheid

Veel regels zijn tijdgebonden (24 uur vooraf, 15 minuten vasthouden, 48 uur annuleren). De huidige tijd wordt daarom via een `Clock` aangeboden in plaats van rechtstreeks opgevraagd. Tests kunnen zo elk tijdstip naspelen.

### OD4 — Betaalmeldingen zijn een signaal, geen waarheid

Een webhook zegt alleen dát er iets veranderd is. De actuele status wordt altijd bij de provider opgevraagd en alleen-vooruit verwerkt. Dit dekt dubbele, vervalste en ongeordende meldingen in één patroon (ontwerponderzoek §3.2).

### OD5 — Lokaal en in Azure dezelfde containers

De API, de nep-provider en de onderhoudstaak draaien lokaal in Docker Compose en in Azure in Container Apps, met hetzelfde image. Verschillen zitten alleen in configuratie.

### OD6 — Eenvoud boven volledigheid

Er komt geen extra component zonder requirement. Voorbeelden: geen message queue, geen cache, geen klantaccounts, geen aparte identityprovider.

## 3. C4-model

Het C4-model beschrijft het systeem op vier zoomniveaus: context, containers, componenten en code.

### C1 — Systeemcontext

```mermaid
flowchart LR
    klant([Klant]) -->|bekijkt diensten, boekt, betaalt| sys[Studio Noa platform]
    noa([Noa - artiest]) -->|beheert afspraken en blokkades| sys
    sys -->|maakt betaling aan, vraagt status op, terugbetaling| pay[Betaalprovider<br/>nep-provider; later Stripe]
    pay -->|webhook: betaling gewijzigd| sys
    sys -->|logs en metrics| mon[Azure Monitor]
```

Figuur 1: C1 systeemcontext.

Het platform heeft twee soorten gebruikers en één externe dienst die geld verwerkt. De klant betaalt niet bij het platform zelf maar op de betaalpagina van de provider. Het platform verwerkt dus nooit kaart- of bankgegevens.

### C2 — Containers

```mermaid
flowchart TB
    subgraph browser[Browser]
      spa[Frontend SPA<br/>React + TypeScript]
    end
    subgraph azure[Azure / lokaal Docker Compose]
      api[API<br/>Python, FastAPI]
      job[Onderhoudstaak<br/>zelfde image, cron elke minuut]
      fake[Nep-betaalprovider<br/>Python, FastAPI]
      db[(PostgreSQL 16)]
      kv[Key Vault<br/>alleen Azure]
      logs[Log Analytics +<br/>Application Insights]
    end
    spa -->|HTTPS JSON /api| api
    api -->|SQL| db
    job -->|SQL| db
    api -->|create / get / refund| fake
    job -->|get status| fake
    fake -->|ondertekende webhook| api
    api -.->|secrets via managed identity| kv
    api -.->|OpenTelemetry| logs
    job -.-> logs
```

Figuur 2: C2 containers.

| Container | Technologie | Verantwoordelijkheid | Hosting Azure (A3) |
|---|---|---|---|
| Frontend SPA | React, TypeScript, Vite, React Router | Diensten tonen, boekingsflow, statuspagina, beheerschermen | Static Web Apps Free |
| API | Python 3.12, FastAPI, SQLAlchemy 2, Alembic | Alle bedrijfslogica, REST-API, webhookontvangst | Container Apps (min. 0 replicas) |
| Onderhoudstaak | Zelfde image als API, ander startcommando | Verlopen reserveringen opruimen; openstaande betalingen controleren | Container Apps Job, cron |
| Nep-betaalprovider | Python, FastAPI | Gedraagt zich als externe betaaldienst, inclusief foutscenario's | Container Apps |
| PostgreSQL | PostgreSQL 16 | Opslag, exclusion constraint | Flexible Server B1MS, 32 GB |
| Key Vault | Azure Key Vault | Secrets | Key Vault |
| Observability | Log Analytics, Application Insights | Logs, traces, alerts | Azure Monitor |

De tabel laat zien dat elke container één duidelijke verantwoordelijkheid heeft. De onderhoudstaak gebruikt bewust hetzelfde image als de API, zodat de domeinregels maar op één plek staan.

### C3 — Componenten van de API

```mermaid
flowchart TB
    subgraph api_layer[api - FastAPI]
      r_pub[public router]
      r_adm[admin router]
      r_wh[webhook router]
      r_hl[health router]
    end
    subgraph app_layer[application - use cases]
      s_av[AvailabilityService]
      s_bk[BookingService]
      s_pay[PaymentService]
      s_adm[AdminService]
      s_mnt[MaintenanceService]
    end
    subgraph dom[domain - geen frameworks]
      rules[BookingRules<br/>BR1-BR13]
      sm[Statusovergangen]
      money[Money / tarieven]
    end
    subgraph infra[infrastructure]
      repo[Repositories<br/>SQLAlchemy]
      port[[PaymentProvider<br/>interface]]
      fakead[FakeProviderAdapter]
      stripead[StripeAdapter - fase 6]
      clock[Clock]
    end
    r_pub --> s_av & s_bk
    r_adm --> s_adm
    r_wh --> s_pay
    s_av & s_bk & s_pay & s_adm & s_mnt --> rules & sm
    s_bk & s_pay & s_adm & s_mnt --> repo
    s_bk & s_pay & s_mnt --> port
    port --> fakead
    port -.-> stripead
    s_av & s_bk & s_mnt --> clock
```

Figuur 3: C3 componenten van de API.

### C4 — Kerncontracten

Op codeniveau worden alleen de contracten vastgelegd die de lagen scheiden. De volledige code volgt in het realisatiedocument.

```python
class Clock(Protocol):
    def now(self) -> datetime: ...          # altijd timezone-aware (UTC)

class PaymentProvider(Protocol):
    name: str
    def create_payment(self, amount_cents: int, reference: str,
                       idempotency_key: str, return_url: str) -> ProviderPayment: ...
    def get_payment(self, external_id: str) -> ProviderPayment: ...
    def refund(self, external_id: str, amount_cents: int,
               idempotency_key: str) -> ProviderRefund: ...
    def parse_webhook(self, headers: Mapping[str, str], raw_body: bytes) -> WebhookNotice: ...
        # controleert handtekening; geeft alleen event_id, type en external_payment_id terug

class ProviderPayment:   # DTO, providerneutraal
    external_id: str; status: Literal["PENDING", "PAID", "FAILED", "EXPIRED"]
    amount_cents: int; checkout_url: str | None
```

`ProviderPayment` en `WebhookNotice` zijn de DTO's tussen provider en domein. Een adapter vertaalt de providerspecifieke statussen (bijvoorbeeld die van Stripe) naar deze vier waarden.

## 4. Globale architectuur

De API volgt een gelaagde opbouw. Afhankelijkheden lopen alleen naar binnen: `api` → `application` → `domain`; `infrastructure` implementeert interfaces die `application` nodig heeft.

| Laag | Verantwoordelijkheid | Mag afhangen van | Mag niet |
|---|---|---|---|
| `api` | HTTP: routes, validatie van invoer (Pydantic-schema's), statuscodes, authenticatie | `application` | Bedrijfsregels bevatten |
| `application` | Use cases: transacties, volgorde van stappen, aanroepen van domein, repositories en provider | `domain`, interfaces | Weten welke provider of database er is |
| `domain` | Bedrijfsregels BR1–BR13, statusovergangen, bedragen | niets | FastAPI, SQLAlchemy, HTTP |
| `infrastructure` | Database, provideradapters, klok, configuratie | `domain` | Bedrijfsregels bevatten |

**Ontwerpconclusie.** Door deze scheiding zijn de risicovolle regels (beschikbaarheid, statusovergangen, annuleringsregels) als pure functies te testen, zonder database of netwerk. De database en de provider worden in integratietests apart getest.

## 5. Datamodel

### Van entiteiten naar tabellen

Het Booking Core Model uit de technische analyse (§3) wordt als volgt naar tabellen vertaald.

```mermaid
erDiagram
    customer ||--o{ appointment : boekt
    appointment ||--|{ appointment_item : bevat
    service ||--o{ appointment_item : "snapshot van"
    appointment ||--o{ payment : "betaald via"
    payment ||--o{ refund : "terugbetaald via"
    payment ||--o{ payment_event : "gemeld door"
```

Figuur 4: tabellen en relaties. `availability_rule` en `closure` staan los: ze beschrijven de ene agenda (U1).

| Tabel | Belangrijkste kolommen | Constraints | Verantwoordelijkheid |
|---|---|---|---|
| `service` | `id`, `name`, `description`, `duration_minutes`, `price_cents`, `is_active` | `duration_minutes > 0`, `price_cents >= 0` | Aanbod (R1) |
| `customer` | `id`, `name`, `email`, `phone`, `created_at` | `email` niet leeg | Contactgegevens per boeking (persona §7) |
| `appointment` | `id`, `public_token`, `display_code`, `customer_id`, `status`, `starts_at`, `ends_at`, `blocked_until`, `held_until`, `total_price_cents`, `deposit_cents`, `reschedule_count`, `note`, `idempotency_key` | Exclusion constraint (zie onder); `ends_at > starts_at`; `blocked_until >= ends_at`; `public_token` en `display_code` uniek; `idempotency_key` uniek | Het tijdslot en de status (R2–R6) |
| `appointment_item` | `appointment_id`, `service_id`, `name_snapshot`, `duration_minutes`, `price_cents`, `position` | — | Diensten met prijs/duur van het boekmoment (§3.3 analyse) |
| `payment` | `id`, `appointment_id`, `provider`, `external_id`, `amount_cents`, `status`, `idempotency_key`, `checkout_url` | Uniek `(provider, external_id)`; uniek `idempotency_key` | Eén betaalpoging (R3, R5) |
| `payment_event` | `id`, `provider`, `event_id`, `type`, `external_payment_id`, `payload` (jsonb), `received_at`, `processed_at` | Uniek `(provider, event_id)` | Webhook-inbox (R5) |
| `refund` | `id`, `payment_id`, `amount_cents`, `status`, `reason`, `external_id`, `idempotency_key` | Uniek `idempotency_key`; `amount_cents > 0` | Terugbetaling (R6) |
| `availability_rule` | `weekday` (PK), `opens_at`, `closes_at` | `closes_at > opens_at` | Werktijden (BR1) |
| `closure` | `id`, `starts_at`, `ends_at`, `reason` | `ends_at > starts_at` | Blokkades (BR13) |

De tabel laat zien dat elke bedrijfsregel die over opslag gaat, een eigen constraint heeft. Hierdoor bewaakt de database ook de regels die niet tijdgebonden zijn.

Alle tijden zijn `timestamptz` (U4); alle bedragen `integer` in centen (U3). Tabellen hebben `created_at` en `updated_at`. Wijzigingen in het schema verlopen uitsluitend via Alembic-migraties.

### Ontwerpkeuze: de database weigert overlappende afspraken

```sql
CONSTRAINT appointment_no_overlap
  EXCLUDE USING gist (tstzrange(starts_at, blocked_until, '[)') WITH &&)
  WHERE (status IN ('HELD', 'CONFIRMED'))
```

`blocked_until` is het einde van de afspraak plus 15 minuten buffer (BR2). Het halfopen interval `[)` maakt aansluitende afspraken mogelijk. Alleen HELD en CONFIRMED tellen mee; een verlopen of geannuleerde afspraak geeft het slot direct vrij.

Dit is gekozen boven een vergrendeling per dag of serializable isolatie (analyse §6.2), omdat de regel dan ook bij codefouten en bij meerdere API-instanties geldt.

Hypothesen die met [spike 01](../spikes/01-exclusion-constraint.sql) zijn getoetst op 18-12-2026 (PostgreSQL 16.15 in een wegwerpcontainer):

| ID | Hypothese | Uitkomst |
|---|---|---|
| H1 | Voor één agenda is de extensie `btree_gist` niet nodig; GiST ondersteunt range-overlap zelf | Bevestigd (T7) |
| H2 | Alleen HELD en CONFIRMED tellen mee | Bevestigd (T2, T4) |
| H3 | Aansluitende blokken zijn toegestaan | Bevestigd (T3) |
| H4 | EXPIRED → CONFIRMED (besluit V1) wordt geweigerd als het slot bezet is | Bevestigd (T5); op een vrij slot toegestaan (T6) |

Alle vier hypothesen zijn bevestigd. Omdat H1 klopt, hoeft `btree_gist` niet in Azure te worden toegestaan. Dat vereenvoudigt de infrastructuur ten opzichte van het ontwerponderzoek (§4.1). Een aanvullende controle laat zien dat een tweede medewerker (`artist_id WITH =`) wél `btree_gist` vraagt: zonder de extensie weigert PostgreSQL de constraint (`data type integer has no default operator class for access method "gist"`), met de extensie werkt hij.

Wat de spike niet aantoont: gedrag onder echte parallelle verbindingen (integratietest in PB-07) en op Azure PostgreSQL Flexible Server (fase 5).

### Ontwerpkeuze: verlopen reserveringen worden actief opgeruimd

Een constraint kan geen huidige tijd gebruiken. Daarom verandert een HELD-afspraak pas van status als code dat doet. Dit gebeurt op twee plekken:

1. in `BookingService.reserve`, in dezelfde transactie, vóór het opslaan van de nieuwe reservering: alle HELD met `held_until < now` worden EXPIRED;
2. in de onderhoudstaak, elke minuut (§10).

Hierdoor is een slot nooit langer bezet dan de vasthoudtijd plus maximaal één minuut, en is de beschikbaarheidsweergave actueel zonder nieuwe boekingen.

### Ontwerpkeuze: een onraadbare link in plaats van een klantaccount

Een klant heeft geen account (buiten scope). Toegang tot een eigen afspraak verloopt via `public_token`: een willekeurige, onraadbare waarde (128 bits) in de URL van de statuspagina. Voor weergave en telefonisch contact is er daarnaast een korte `display_code` (bijvoorbeeld `SN-7K3Q9`), die geen toegang geeft.

## 6. Statusmodel en bedrijfslogica

De statusovergangen uit de technische analyse (§4) worden in de domeinlaag vastgelegd als een overgangstabel. Elke overgang die niet in de tabel staat, wordt geweigerd.

| Van | Naar | Trigger | Voorwaarde | Regel |
|---|---|---|---|---|
| — | HELD | Klant reserveert | Slot vrij, binnen venster en werktijden, geen blokkade | BR1–BR4, BR13 |
| HELD | CONFIRMED | Betaling PAID | — | BR8 |
| HELD | EXPIRED | Onderhoud of nieuwe reservering | `held_until < now` | BR7 |
| EXPIRED | CONFIRMED | Betaling PAID na verlopen | Slot nog vrij (constraint beslist) | V1 |
| CONFIRMED | CANCELLED_REFUNDED | Klant annuleert | `starts_at - now > 48 uur` | BR9 |
| CONFIRMED | CANCELLED_FORFEITED | Klant annuleert | `starts_at - now ≤ 48 uur` | BR9 |
| CONFIRMED | CANCELLED_BY_ARTIST | Noa annuleert | — | BR11 |
| CONFIRMED | NO_SHOW | Noa markeert | `starts_at < now` | V4 |
| CONFIRMED | COMPLETED | Noa markeert | `starts_at < now` | V4 |

Voor betalingen geldt: PENDING → PAID / FAILED / EXPIRED, en PAID → REFUNDED. Deze statussen komen altijd van de provider (§10). Een PAID-betaling verandert nooit meer naar FAILED (U6).

### Ontwerpkeuze: een late betaling op een bezet slot wordt automatisch terugbetaald

Als de overgang EXPIRED → CONFIRMED op de constraint stuit (V1, slot bezet), blijft de afspraak EXPIRED en maakt `PaymentService` direct een `refund` aan met idempotentiesleutel `late-<payment_id>`. De statuspagina toont dat de betaling is terugbetaald. Hierdoor ontvangt het platform nooit geld voor een afspraak die niet doorgaat.

### Configuratie van regels

De getallen uit de persona staan centraal in één instellingenobject, met verwijzing naar de bedrijfsregel. Zo staat geen "magisch getal" verspreid door de code.

| Instelling | Waarde | Regel |
|---|---|---|
| `BUFFER_MINUTES` | 15 | BR2 |
| `MIN_LEAD_TIME` | 24 uur | BR3 |
| `MAX_HORIZON` | 8 weken | BR3 |
| `SLOT_STEP_MINUTES` | 30 | BR4 |
| `DEPOSIT_CENTS` | 2500 | BR5 |
| `HOLD_MINUTES` | 15 | BR7 |
| `FREE_CANCEL_BEFORE` | 48 uur | BR9, BR10 |
| `TIMEZONE` | Europe/Amsterdam | U4 |

## 7. Beschikbaarheidsontwerp

`AvailabilityService.slots(date, service_ids)` voert het algoritme uit de technische analyse (§5.1) uit. Het ontwerp splitst dit in een pure domeinfunctie en een dunne service:

1. de service laadt werktijden, blokkades en actieve afspraken van die dag (één query per tabel);
2. de domeinfunctie `compute_slots(day, duration, rules, closures, busy_blocks, now)` berekent de vrije starttijden, zonder database;
3. de service geeft de starttijden terug als lokale tijden met tijdzone.

### Ontwerpkeuze: een blokkade werkt als een sluitingstijd

De technische analyse zegt dat een starttijd "niet binnen een Closure" mag vallen, maar niet hoe de buffer zich tot een blokkade verhoudt. Er is gekozen voor dezelfde regel als bij de sluitingstijd (BR4, "exclusief buffer"): de afspraak zelf, `[start, start + duur)`, mag geen blokkade overlappen; de buffer van 15 minuten mag wel in een blokkade vallen. Voorbeeld: bij een blokkade vanaf 12:00 is een dienst van 60 minuten om 11:00 nog boekbaar, om 11:30 niet.

Deze keuze is consistent en eenvoudig uit te leggen: zowel 18:00 als het begin van een blokkade betekent "Noa is vanaf dan niet meer beschikbaar". Ze is vastgelegd naar aanleiding van de review van het testplan (UT-06) en verduidelijkt BR13 zonder de regel te wijzigen.

Bij het reserveren worden dezelfde regels **opnieuw** gecontroleerd op de server. De frontend-weergave is een hulpmiddel; de constraint en de servercontrole zijn de waarheid. Een klant die een verouderd slot kiest, krijgt HTTP 409 `slot_unavailable` en een nieuwe lijst.

## 8. Betaalintegratielaag

### Doel

De betaallaag moet de nep-provider nu en Stripe later (A2) achter dezelfde interface ondersteunen, zonder wijzigingen in `application` of `domain`.

### Verwerking van een betaling

```mermaid
sequenceDiagram
    participant K as Klant (browser)
    participant A as API
    participant P as Betaalprovider
    participant D as PostgreSQL
    K->>A: POST /api/appointments (Idempotency-Key)
    A->>D: verlopen HELD opruimen + INSERT appointment (HELD)
    A->>P: create_payment(2500, reference, idempotency_key)
    P-->>A: external_id, checkout_url
    A->>D: INSERT payment (PENDING)
    A-->>K: 201 + checkout_url
    K->>P: betaalt op betaalpagina
    P->>A: POST /api/webhooks/payments/fake (ondertekend, dun event)
    A->>A: handtekening + tijdstempel controleren
    A->>D: INSERT payment_event ON CONFLICT DO NOTHING
    A->>P: get_payment(external_id)
    P-->>A: status PAID
    A->>D: transactie: payment PAID, appointment CONFIRMED, processed_at
    A-->>P: 204
    K->>A: GET /api/appointments/{token}
    A-->>K: status CONFIRMED
```

Figuur 5: volgorde bij een geslaagde betaling.

### Ontwerpkeuze: inbox eerst, verwerking daarna

Elke webhook wordt eerst opgeslagen in `payment_event`. De verwerking zet `processed_at`. Daardoor geldt:

- **dubbel event:** de unieke sleutel `(provider, event_id)` herkent het. Is het eerder al verwerkt (`processed_at` gevuld), dan volgt direct 204;
- **verwerking mislukt halverwege:** `processed_at` blijft leeg en de API antwoordt 500. De provider stuurt opnieuw en de verwerking wordt dan herhaald;
- **ongeordende events:** de status komt van `get_payment`, niet uit het event. Een oud event levert dus de actuele status op;
- **vervalst event:** de handtekening klopt niet en de API antwoordt 400. Zelfs een geldig ondertekend maar verzonnen event verandert niets, omdat de status bij de provider wordt opgevraagd.

### Handtekening

De nep-provider ondertekent met HMAC-SHA256 over `tijdstempel + "." + ruwe body`, met een gedeeld geheim, in de header `Fake-Signature: t=<unix>,v1=<hex>`. Een event ouder dan 5 minuten wordt geweigerd (bescherming tegen het opnieuw afspelen van een event). Dit schema volgt bewust hetzelfde principe als Stripe, zodat de Stripe-adapter in fase 6 hetzelfde patroon gebruikt. De exacte Stripe-header wordt dan uit de officiële documentatie overgenomen.

### Nep-betaalprovider

| Endpoint | Gedrag |
|---|---|
| `POST /v1/payments` | Maakt PENDING aan; idempotent op `Idempotency-Key` |
| `GET /v1/payments/{id}` | Actuele status |
| `GET /pay/{id}` | Betaalpagina met knoppen *Betalen*, *Mislukt*, *Annuleren* |
| `POST /v1/payments/{id}/refunds` | Terugbetaling; idempotent |
| `POST /v1/scenarios` | Testhulp: per betaling instellen of webhooks dubbel, vertraagd, in verkeerde volgorde of niet verstuurd worden |

De nep-provider bewaart zijn eigen staat in het geheugen. Na een herstart is die weg; dat is acceptabel omdat er geen echt geld is. De API moet daar wel tegen kunnen: een onbekende betaling bij `get_payment` levert een gelogde fout op en geen statuswijziging.

## 9. API-ontwerp

Alle endpoints vallen onder `/api` en wisselen JSON uit. Fouten hebben één vorm: `{"error": "<code>", "message": "<tekst voor mensen>"}`.

| Methode en pad | Doel | Belangrijkste antwoorden | Req. |
|---|---|---|---|
| `GET /api/services` | Actieve diensten | 200 | R1 |
| `GET /api/availability?date=&service_ids=` | Vrije starttijden | 200; 422 ongeldige datum of dienst | R2 |
| `POST /api/appointments` | Reserveren + betaling starten; header `Idempotency-Key` | 201 met `checkout_url`; 409 `slot_unavailable`; 422 | R3, R4 |
| `GET /api/appointments/{token}` | Statuspagina | 200; 404 | R3, V5 |
| `POST /api/appointments/{token}/payments` | Nieuwe betaalpoging binnen de vasthoudtijd | 201; 409 `hold_expired` | R3 |
| `POST /api/appointments/{token}/cancel` | Annuleren door klant | 200 met uitkomst (terugbetaald of vervallen); 409 `not_cancellable` | R6 |
| `POST /api/webhooks/payments/{provider}` | Webhook-ontvangst | 204; 400 ongeldige handtekening; 500 verwerking mislukt | R5 |
| `POST /api/admin/session` | Inloggen beheer | 204 + cookie; 401 | R7 |
| `DELETE /api/admin/session` | Uitloggen | 204 | R7 |
| `GET /api/admin/appointments?from=&to=&status=` | Overzicht | 200; 401 | R7 |
| `POST /api/admin/appointments/{id}/cancel` | Annuleren door Noa | 200; 409 | R7, BR11 |
| `POST /api/admin/appointments/{id}/no-show` en `/complete` | Afsluiten | 200; 409 | R7, V4 |
| `GET`, `POST /api/admin/closures`; `DELETE /api/admin/closures/{id}` | Blokkades beheren | 200/201/204 | R7, BR13 |
| `GET /health/live` | Proces leeft | 200 | R11 |
| `GET /health/ready` | Proces én database bereikbaar | 200; 503 | R11 |

### Ontwerpkeuze: idempotente reservering

Een klant die dubbel klikt of een trage verbinding heeft, mag geen twee reserveringen krijgen. De frontend genereert per boekingspoging één `Idempotency-Key` (UUID). De API bewaart die bij de afspraak; een tweede verzoek met dezelfde sleutel geeft hetzelfde antwoord terug in plaats van een nieuwe reservering.

## 10. Achtergrondtaken

Eén onderhoudstaak draait elke minuut (Container Apps Job; lokaal een aparte Compose-service met een lus) en voert twee taken uit.

| Taak | Werking | Waarom |
|---|---|---|
| Verlopen reserveringen | HELD met `held_until < now` → EXPIRED. De bijbehorende betaling blijft ongewijzigd | Slots komen vrij zonder nieuwe boeking (BR7) |
| Afstemming met provider | Voor betalingen die langer dan 2 minuten PENDING zijn: `get_payment` en dezelfde verwerking als bij een webhook | Herstel bij gemiste webhooks (analyse §7.2) |

### Ontwerpkeuze: de betalingsstatus volgt alleen de provider

In v1.0 zette de onderhoudstaak ook openstaande betalingen op EXPIRED. Dat botst met twee eerdere besluiten: een status gaat alleen vooruit (U6), en een late betaling moet nog verwerkt kunnen worden (V1, S15a/b). Een lokaal verlopen betaling zou dan nooit meer PAID kunnen worden. Daarom verandert alleen de provider de betalingsstatus (OD4): het platform neemt PAID, FAILED en EXPIRED over uit `get_payment` en zet een betaling nooit zelf op EXPIRED. De afspraak verloopt wel lokaal; wat er bij een late betaling gebeurt, regelt §6.

Beide taken zijn idempotent en mogen dus overlappen of opnieuw draaien. Voor beide taken samen is één job gekozen, zodat er maar één schema en één kostenpost is. Bij groei kunnen ze worden gesplitst.

## 11. Beveiliging

| Onderwerp | Ontwerp |
|---|---|
| Secrets | `DATABASE_URL`, `WEBHOOK_SECRET`, `ADMIN_PASSWORD_HASH` en `SESSION_SECRET` staan lokaal in `.env` (niet in Git) en in Azure in Key Vault. Container Apps lezen ze via een managed identity (A5) |
| Beheer-inlog | Eén beheeraccount (U1). Het wachtwoord wordt als Argon2-hash opgeslagen. Na inloggen volgt een ondertekend sessiecookie (`HttpOnly`, `Secure`, `SameSite=Strict`), 8 uur geldig. Geen accounttabel en geen externe identityprovider (OD6) |
| Klanttoegang | Alleen via het onraadbare `public_token` (§5) |
| Webhooks | HMAC-handtekening met tijdstempel (§8); de ruwe body wordt gecontroleerd vóór het parsen |
| Invoer | Pydantic-validatie op elke route; SQL alleen via SQLAlchemy met parameters |
| CORS | Alleen het domein van de frontend; lokaal `http://127.0.0.1:5173` |
| Persoonsgegevens | Alleen naam, e-mail, telefoon en opmerking (persona §7). Geen persoonsgegevens in logs; de bewaartermijn van 12 maanden wordt in fase 6 geautomatiseerd |
| Netwerk | De database is niet publiek bereikbaar vanaf internet; alleen vanuit de Container Apps-omgeving. Lokaal bindt Compose alleen aan `127.0.0.1` |
| Pipeline | GitHub Actions met OIDC (A7); geen Azure-geheimen in GitHub |

## 12. Foutafhandeling, logging en observability

- **Gestructureerde logs (JSON)** met `request_id`, `display_code` en uitkomst. Geen e-mail, telefoon of opmerking.
- **Traces en metrics** via OpenTelemetry naar Application Insights (A5). Belangrijke tellers: het aantal 409 `slot_unavailable` (gelijktijdigheid in de praktijk), ongeldige webhookhandtekeningen, webhookverwerking die mislukt en automatische terugbetalingen bij late betalingen.
- **Health checks:** `/health/live` voor herstarten, `/health/ready` voor verkeer (database bereikbaar).
- **Alerts** (fase 5): ready-check faalt langer dan 5 minuten; 5xx-percentage boven 5%; budgetalarm EUR 5 (A8).
- **Fouten naar de klant** bevatten nooit interne details (patroon uit het referentieprototype: database onbereikbaar → 503 met een vaste tekst).

## 13. Frontendontwerp

| Route | Pagina | Gedrag |
|---|---|---|
| `/` | Home en diensten | Diensten uit `/api/services` |
| `/boeken` | Boekingsflow in 3 stappen | 1. Diensten kiezen; 2. Datum en tijdslot kiezen; 3. Gegevens invullen → doorsturen naar betaalpagina |
| `/afspraak/:token` | Statuspagina | Toont status, display-code, resterend bedrag; ververst automatisch zolang HELD; annuleerknop indien toegestaan |
| `/beheer` | Inloggen en overzicht | Afspraken per week met status; acties annuleren, no-show, afgerond; blokkades beheren |

- **Routing:** React Router, omdat de boekingsflow meerdere stappen en een terugkeer-URL vanaf de betaalpagina heeft. Dit wijkt af van het referentieprototype, dat geen router gebruikte (analyse §8).
- **Datastatussen:** elke datavraag toont laden, leeg, fout met opnieuw proberen, en resultaat (patroon uit het prototype).
- **Eerlijke status:** "Bevestigd" verschijnt pas als de API CONFIRMED teruggeeft (BR8). Na terugkomst van de betaalpagina toont de pagina "Betaling wordt verwerkt…" tot de status definitief is.
- **Toegankelijkheid (R12):** volledige toetsenbordbediening, zichtbare focus, labels bij elk invoerveld en een fouttekst die aan het veld gekoppeld is.

## 14. Deployment-architectuur en CI/CD

### Lokaal

Docker Compose start `db` (alleen gebonden aan `127.0.0.1`), `api`, `maintenance` en `fake-provider`. De frontend draait via Vite met een proxy naar de API. Een aparte Compose-profiel `test` start een lege testdatabase voor integratietests.

### Azure (Terraform, A6)

| Terraform-module | Resources |
|---|---|
| `state` (eenmalig) | Opslagaccount voor de remote state |
| `core` | Resourcegroep, Log Analytics, Application Insights, Key Vault, budgetalarm |
| `database` | PostgreSQL Flexible Server B1MS, 32 GB, automatisch groeien uit (A8), firewall/netwerk |
| `apps` | Container Apps-omgeving, API (min. 0 replicas), nep-provider, onderhoudsjob, migratiejob, managed identity met toegang tot Key Vault |
| `frontend` | Static Web App |

Eén omgeving (`dev`) is voldoende voor het leerdoel. De opbouw in modules maakt een tweede omgeving later mogelijk.

### Pipeline (GitHub Actions, A7)

| Trigger | Stappen |
|---|---|
| Pull request | Lint en typecontrole (backend en frontend) → unittests → integratietests tegen een PostgreSQL-service → frontendtests en build → `terraform fmt` en `validate` |
| Merge naar `main` | Images bouwen en pushen (registry volgens A4) → `terraform plan` → **handmatige goedkeuring** (GitHub-environment) → `terraform apply` → migratiejob (Alembic) → nieuwe revisie API → rooktest `/health/ready` |

### Ontwerpkeuze: migraties als aparte job vóór de nieuwe revisie

Databasemigraties draaien als eenmalige Container Apps Job vóór het activeren van de nieuwe API-revisie. Daardoor start een API-versie nooit tegen een schema dat ze niet kent. Migraties worden achterwaarts compatibel geschreven (eerst toevoegen, later pas verwijderen), zodat de oude revisie tijdens de uitrol blijft werken.

## 15. Projectstructuur

```
salon-platform/
├── backend/
│   ├── app/
│   │   ├── api/             # routers, schema's, auth
│   │   ├── application/     # services (use cases)
│   │   ├── domain/          # regels, statusovergangen, money
│   │   ├── infrastructure/  # db, repositories, provideradapters, clock, settings
│   │   └── main.py          # FastAPI-app
│   ├── maintenance.py       # startpunt onderhoudstaak
│   ├── migrations/          # Alembic
│   ├── tests/{unit,integration}/
│   └── Dockerfile
├── fake-provider/           # nep-betaalprovider (eigen Dockerfile)
├── frontend/                # React + TypeScript + Vite
├── infra/terraform/{modules,envs/dev}/
├── .github/workflows/
├── spikes/
├── docs/
└── docker-compose.yml
```

## 16. Traceability matrix

Om zichtbaar te maken hoe de analyse en het advies tot concrete ontwerpkeuzes leiden, is de onderstaande traceability matrix opgesteld.

| Probleem uit analyse | Requirement | Ontwerpprincipe | Ontwerpkeuze |
|---|---|---|---|
| Gelijktijdige reserveringen kunnen hetzelfde slot claimen (race condition) | R4 | OD1 | Exclusion constraint op `tstzrange` (§5) |
| Verlopen reserveringen blokkeren slots | R3, BR7 | OD1, OD3 | Opruimen in de reservering-transactie + elke minuut (§5, §10) |
| Webhooks kunnen dubbel, ongeordend, vervalst of gemist zijn | R5 | OD4 | Inbox met unieke sleutel, status ophalen, handtekening, afstemmingstaak (§8, §10) |
| Betaling kan slagen na het verlopen van de reservering | R5, V1 | OD1, OD4 | Constraint beslist; anders automatische terugbetaling (§6) |
| Tijdgebonden regels zijn moeilijk te testen | R2, R3, R6 | OD3 | `Clock`-interface (§3 C4) |
| Prijswijziging mag bestaande boekingen niet raken | R1, R3 | OD2 | `appointment_item` met snapshot (§5) |
| Betaalprovider moet uitwisselbaar zijn | L2, A2 | OD2 | `PaymentProvider`-interface met adapters (§3, §8) |
| Dubbelklikken mag geen twee reserveringen geven | R3, R4 | OD1 | `Idempotency-Key` per boekingspoging (§9) |
| Klant heeft geen account maar moet de eigen afspraak kunnen zien en annuleren | R3, R6, V5 | OD6 | Onraadbaar `public_token` (§5) |
| Azure-kosten kunnen oplopen | R10, A8 | OD5, OD6 | Min. 0 replicas, één job, één database, budgetalarm (§14) |
| Secrets mogen niet in Git of GitHub | R11, A7 | — | Key Vault + managed identity; OIDC in pipeline (§11) |
| Nieuwe API-versie tegen oud schema | R10 | OD5 | Migratiejob vóór revisiewissel (§14) |

Deze traceability laat zien dat elke ontwerpkeuze direct voortkomt uit een geanalyseerd probleem of een besluit uit het ontwerponderzoek. Het ontwerp is daardoor geen losse technische voorkeur maar een onderbouwd gevolg van de analyse.

## 17. Risico's van het ontwerp

| Risico | Type | Kans | Impact | Maatregel |
|---|---|---|---|---|
| Exclusion constraint gedraagt zich anders dan verwacht | Technisch | Laag | Hoog | Spike 01 geslaagd (18-12-2026); daarnaast integratietests tegen echte PostgreSQL en een gelijktijdigheidstest |
| Onderhoudstaak elke minuut kost meer dan verwacht in Azure | Financieel | Middel | Middel | Kosten meten in de eerste week van fase 5; zo nodig interval verhogen (het opruimen bij reserveren blijft de primaire bescherming) |
| Nep-provider verliest staat bij herstart | Technisch | Middel | Laag | Acceptabel (geen echt geld); API behandelt onbekende betalingen als gelogde fout |
| Gelaagdheid voelt zwaar voor een klein project | Kwaliteit | Middel | Laag | Lagen zijn mappen, geen frameworks; geen extra abstracties zonder tweede implementatie |
| Sessiecookie over domeinen heen (frontend op Static Web Apps, API op Container Apps) | Technisch | Middel | Middel | In fase 5 de API achter dezelfde host routeren (Static Web Apps linked backend) of de cookie-instellingen aanpassen; te onderzoeken |
| Migratie breekt de draaiende versie | Technisch | Laag | Hoog | Achterwaarts compatibele migraties; migratiejob vóór revisiewissel |

## 18. Conclusie technisch ontwerp

Dit ontwerp vertaalt het Booking Core Model en de besluiten A1–A8 naar een concrete opbouw. De kern is gelaagd: een frameworkvrij domein met de bedrijfsregels, use cases die transacties sturen, en infrastructuur die database en betaalprovider aansluit. De twee grootste risico's uit de analyse worden in de opslag- en integratielaag afgedwongen: dubbele boekingen door een databaseconstraint, onbetrouwbare betaalmeldingen door een inbox en het opvragen van de actuele status.

**Aangetoond:** de exclusion constraint gedraagt zich zoals ontworpen (spike 01, H1–H4 bevestigd op 18-12-2026).

**Nog niet aangetoond:** de constraint onder echte parallelle verbindingen en op Azure (fase 4–5), en de cookie-instellingen tussen Static Web Apps en Container Apps (fase 5).

**Volgende documenten:** de [product backlog](05-product-backlog.md) deelt dit ontwerp op in uitvoerbare items. Het testplan (07) koppelt testgevallen aan de requirements en scenario's S1–S17. Daarna volgt de realisatie in fase 4.

## Bronnenlijst

### Interne bronnen

Eric. (2026). *Persona-briefing v1.1*. Projectdocumentatie salon-platform.
Gebruikt als bron voor de bedrijfsregels BR1–BR13 en de instellingen in §6.

Eric. (2026). *Projectplan & Roadmap v1.1*. Projectdocumentatie salon-platform.
Gebruikt voor de requirements R1–R12 en de leerdoelen L1–L6 in de traceability matrix.

Eric. (2026). *Technische analyse v1.0*. Projectdocumentatie salon-platform.
Gebruikt als basis voor het datamodel, de statusovergangen, het beschikbaarheidsalgoritme en de besluiten V1–V5.

Eric. (2026). *Ontwerponderzoek & advies v1.0*. Projectdocumentatie salon-platform.
Gebruikt voor de besluiten A1–A8 over provider, hosting, IaC en pipeline.

### Externe bronnen

Brown, S. (z.d.). *The C4 model for visualising software architecture*. https://c4model.com [GERAADPLEEGD-DATUM AANVULLEN]
Gebruikt voor de opbouw van hoofdstuk 3.

PostgreSQL Global Development Group. (z.d.). *Constraints: exclusion constraints* (PostgreSQL 16). https://www.postgresql.org/docs/16/ddl-constraints.html [GERAADPLEEGD-DATUM AANVULLEN]
Gebruikt om de exclusion constraint in §5 te onderbouwen; wordt praktisch getoetst met spike 01.

PostgreSQL Global Development Group. (z.d.). *Range types* (PostgreSQL 16). https://www.postgresql.org/docs/16/rangetypes.html [GERAADPLEEGD-DATUM AANVULLEN]
Gebruikt voor `tstzrange` en de halfopen intervallen in §5.

Stripe. (z.d.). *Receive Stripe events in your webhook endpoint*. https://docs.stripe.com/webhooks [GERAADPLEEGD-DATUM AANVULLEN]
Gebruikt als voorbeeld voor het handtekeningschema van de nep-provider in §8.

Microsoft. (z.d.). *Jobs in Azure Container Apps*. https://learn.microsoft.com/azure/container-apps/jobs [GERAADPLEEGD-DATUM AANVULLEN]
Gebruikt voor de onderhouds- en migratiejob in §10 en §14.

Microsoft. (z.d.). *Enable Azure Monitor OpenTelemetry*. https://learn.microsoft.com/azure/azure-monitor/app/opentelemetry-enable [GERAADPLEEGD-DATUM AANVULLEN]
Gebruikt voor de observability-opzet in §12.

Overige bronnen van het ontwerponderzoek (Azure-prijzen, Stripe, Mollie, GitHub OIDC) staan in de bronnenlijst van [document 03](03-ontwerponderzoek-advies.md).
