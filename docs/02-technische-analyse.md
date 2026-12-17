# Technische analyse

Versie 1.0 · 17 december 2026 · Fase 1 · Status: **goedgekeurd door Eric op 17 december 2026**, inclusief de besluiten V1–V5 (§10). De keuze voor de oplossing tegen dubbele boekingen (§6) blijft een voorstel tot de spike in fase 3.

## 1. Inleiding en doel

Deze analyse vertaalt de goedgekeurde [persona-briefing](00-persona-briefing.md) en het [projectplan](01-projectplan-roadmap.md) naar een technisch fundament. Het hart is het **Booking Core Model**: een provideronafhankelijk domeinmodel voor diensten, tijdsloten, afspraken en betalingen, vergelijkbaar met het Event Core Model uit het afstudeerproject.

De analyse beantwoordt vier vragen:

1. Welke begrippen en statussen heeft het domein? (§3–§4)
2. Hoe bepalen we welke tijdsloten echt vrij zijn? (§5)
3. Hoe voorkomen we dubbele boekingen en onbetrouwbare betaalstatussen? (§6–§7)
4. Wat nemen we over uit het referentieprototype, en wat niet? (§8)

Keuzes in dit document zijn **analysebevindingen en voorstellen**. Definitieve technische keuzes volgen in fase 2 (advies) en fase 3 (technisch ontwerp).

## 2. Uitgangspunten

| ID | Uitgangspunt | Herkomst |
|---|---|---|
| U1 | Eén artiest, één werkplek: er is maar één agenda | Persona §1 |
| U2 | De database is de laatste verdediging tegen dubbele boekingen, niet alleen applicatiecode | R4, BR12 |
| U3 | Bedragen in hele centen (integer), nooit floats | Referentieprototype, bewezen werkwijze |
| U4 | Tijden opgeslagen in UTC (`timestamptz`); getoond en berekend in tijdzone Europe/Amsterdam | BR1–BR4 zijn lokale tijden |
| U5 | De betaalprovider is uitwisselbaar via één interface; het domein kent geen providerspecifieke velden behalve een extern ID | Besluit nep → testmodus |
| U6 | Een status gaat alleen vooruit; terugvallen naar een eerdere status kan niet | R5, BR8 |

## 3. Booking Core Model

### 3.1 Begrippen

| Entiteit | Betekenis | Belangrijkste velden |
|---|---|---|
| **Service** | Een boekbare dienst | naam, duur (min), prijs (cent), actief |
| **Customer** | De klant zoals bij boeken opgegeven | naam, e-mail, telefoon |
| **Appointment** | Eén afspraak op één tijdslot; kan meerdere diensten bevatten | start, eind, status, vasthouden-tot, totaalprijs, aanbetaling |
| **AppointmentItem** | Een dienst binnen een afspraak, met prijs en duur **zoals op het moment van boeken** | service, duur, prijs (snapshot) |
| **Payment** | Eén betaalpoging bij de provider | bedrag, status, provider, extern ID, idempotentiesleutel |
| **PaymentEvent** | Eén ontvangen webhook, precies zoals binnengekomen (inbox) | provider, event-ID (uniek), type, payload, verwerkt-op |
| **Refund** | Een terugbetaling op een betaling | bedrag, status, reden |
| **AvailabilityRule** | Vaste werktijden per weekdag | weekdag, open, sluit |
| **Closure** | Een geblokkeerde periode (vakantie, ziekte) | van, tot, reden — persona BR13 (CR1) |

Productverkoop (fase 6) voegt later **Product**, **ProductVariant** en **Order/OrderLine** toe. Een Order gebruikt **dezelfde** Payment-, PaymentEvent- en Refund-entiteiten. Dat is de bewuste validatie van de betaalabstractie (zoals de tweede ticketprovider in het afstudeerproject).

### 3.2 Relaties

```mermaid
erDiagram
    CUSTOMER ||--o{ APPOINTMENT : boekt
    APPOINTMENT ||--|{ APPOINTMENT_ITEM : bevat
    SERVICE ||--o{ APPOINTMENT_ITEM : "snapshot van"
    APPOINTMENT ||--o{ PAYMENT : "betaald via"
    PAYMENT ||--o{ REFUND : "terugbetaald via"
    PAYMENT ||--o{ PAYMENT_EVENT : "bijgewerkt door"
    AVAILABILITY_RULE }o--|| SCHEDULE : "bepaalt"
    CLOSURE }o--|| SCHEDULE : "blokkeert"
```

*SCHEDULE is geen tabel maar het begrip "de ene agenda van de artiest" (U1).*

### 3.3 Waarom snapshots?

Als de artiest later een prijs of duur wijzigt, mag een al geboekte afspraak niet veranderen. AppointmentItem bewaart daarom prijs en duur van het boekmoment. Zonder snapshot zou een prijswijziging het openstaande bedrag van bestaande klanten aanpassen.

## 4. Statusmodel

### 4.1 Afspraak

```mermaid
stateDiagram-v2
    [*] --> HELD: klant kiest slot
    HELD --> CONFIRMED: betaling geslaagd (BR8)
    HELD --> EXPIRED: 15 min verstreken zonder betaling (BR7)
    CONFIRMED --> CANCELLED_REFUNDED: klant annuleert > 48 uur (BR9)
    CONFIRMED --> CANCELLED_FORFEITED: klant annuleert ≤ 48 uur (BR9)
    CONFIRMED --> CANCELLED_BY_ARTIST: artiest annuleert (BR11)
    CONFIRMED --> NO_SHOW: klant verschijnt niet (BR9)
    CONFIRMED --> COMPLETED: afspraak heeft plaatsgevonden
    EXPIRED --> CONFIRMED: te late betaling en slot nog vrij (V1)
    EXPIRED --> [*]
```

| Status | Bezet het slot? | Aanbetaling |
|---|---|---|
| HELD | Ja, tot `held_until` | Nog niet betaald |
| CONFIRMED | Ja | Betaald |
| EXPIRED | Nee | Niet betaald |
| CANCELLED_REFUNDED | Nee | Terug |
| CANCELLED_FORFEITED | Nee | Vervalt |
| CANCELLED_BY_ARTIST | Nee | Terug |
| NO_SHOW | (verleden) | Vervalt |
| COMPLETED | (verleden) | Verrekend |

Verplaatsen (BR10, fase 6) wordt geen aparte status: het is een gecontroleerde wijziging van start/eind van een CONFIRMED-afspraak, met een teller zodat het maar één keer kosteloos kan.

### 4.2 Betaling

```mermaid
stateDiagram-v2
    [*] --> PENDING: betaling aangemaakt
    PENDING --> PAID
    PENDING --> FAILED
    PENDING --> EXPIRED
    PAID --> REFUNDED: volledige terugbetaling
```

Een mislukte betaling (FAILED) beëindigt **niet** de afspraak: zolang `held_until` niet verstreken is, mag de klant opnieuw proberen met een nieuwe Payment. Pas als de tijd om is, gaat de afspraak naar EXPIRED.

## 5. Beschikbaarheid (BR1–BR4, BR2, BR7)

### 5.1 Algoritme

Invoer: gekozen diensten (totale duur *D*), datum, het huidige moment *nu*.

1. **Venster:** de datum moet liggen tussen *nu + 24 uur* en *nu + 8 weken* (BR3). Per kandidaat-slot geldt de 24-uursgrens op het **exacte starttijdstip**, niet per dag.
2. **Werkdag:** dinsdag t/m zaterdag; niet binnen een Closure (BR1, BR13).
3. **Kandidaten:** starttijden op :00 en :30, van 10:00 tot het laatste tijdstip waarop *start + D ≤ 18:00* (BR4).
4. **Bezette blokken:** alle afspraken met status CONFIRMED, of HELD met `held_until > nu`. Elk bezet blok loopt van *start* tot *eind + 15 min buffer* (BR2).
5. **Vrij** als het interval *[start, start + D + 15 min)* met geen enkel bezet blok overlapt. De buffer van het kandidaat-slot zelf mag na 18:00 vallen (BR4: "exclusief buffer").

### 5.2 Voorbeeld

Bezet: 10:00–11:30 (+ buffer tot 11:45). Klant wil een dienst van 60 min.

| Start | Interval incl. buffer | Vrij? | Waarom |
|---|---|---|---|
| 10:00 | 10:00–11:15 | Nee | Overlapt bezette afspraak |
| 11:30 | 11:30–12:45 | Nee | Overlapt buffer tot 11:45 |
| 12:00 | 12:00–13:15 | Ja | |
| 17:00 | 17:00–18:15 | Ja | Eindigt 18:00; buffer na sluiting mag |
| 17:30 | 17:30–18:45 | Nee | Eindigt 18:30, na sluiting (BR4) |

### 5.3 Tijdzone

Werktijden zijn lokale tijd (Europe/Amsterdam). Overgangen naar zomer- en wintertijd vallen in Nederland op zondag, een gesloten dag (BR1). Het risico is daarom klein, maar opslag in UTC en berekenen in de lokale tijdzone blijft verplicht (U4). Testgeval: een afspraak in de week vóór en na de overgang.

## 6. Gelijktijdigheid: dubbele boekingen voorkomen (BR12, R4)

### 6.1 Het probleem

De naïeve aanpak is "eerst controleren of het slot vrij is, dan opslaan". Twee klanten die tegelijk boeken, zien allebei "vrij" en slaan allebei op. Dit heet een *race condition* (check-then-act). Code-controles alleen kunnen dit niet voorkomen; dit is waarom U2 bestaat.

### 6.2 Onderzochte oplossingen

| Optie | Werking | Voordeel | Nadeel |
|---|---|---|---|
| **A. Exclusion constraint** (PostgreSQL, `btree_gist`) | De database weigert twee actieve afspraken waarvan de tijdsintervallen (incl. buffer) overlappen | Database garandeert het, ook bij bugs in code; geen extra locks | Constraint kan `now()` niet gebruiken, dus verlopen HELD-afspraken moeten eerst hun status krijgen (zie 6.3) |
| B. Rij-lock per dag (`SELECT … FOR UPDATE`) | Eerst een vergrendeling op "de agenda van die dag", dan controleren en opslaan | Eenvoudig te begrijpen | Bescherming zit in code; vergeten lock = bug |
| C. Serializable isolatie | Database breekt conflicterende transacties af | Algemeen correct | Klant krijgt soms een fout die opnieuw geprobeerd moet worden; lastiger te testen |
| D. Unieke sleutel op starttijd | Geen twee afspraken met dezelfde start | Heel eenvoudig | Werkt niet: afspraken van verschillende duur overlappen zonder dezelfde start |

**Voorstel:** optie A, aangevuld met een korte opruimstap. Definitief besluit in fase 3.

### 6.3 Verlopen reserveringen

Omdat de constraint geen "nu" kent, moet een verlopen HELD eerst EXPIRED worden voordat het slot vrijkomt. Voorstel in twee lagen:

1. **Bij elke nieuwe reservering**, in dezelfde transactie: zet alle HELD-afspraken met `held_until < nu` op EXPIRED. Daardoor is een slot nooit langer bezet dan nodig.
2. **Periodieke opruimtaak** (bijv. elke minuut): hetzelfde, zodat ook de beschikbaarheidsweergave klopt zonder nieuwe boekingen.

## 7. Betaalverwerking en webhooks (R5)

### 7.1 Wat er mis kan gaan

| Scenario | Gevolg zonder maatregel |
|---|---|
| Webhook komt **twee keer** binnen | Afspraak dubbel verwerkt, dubbele mail of dubbele terugbetaling |
| Webhook komt **niet** binnen | Klant heeft betaald, afspraak blijft HELD en verloopt |
| Webhooks komen **in verkeerde volgorde** (bijv. FAILED na PAID) | Betaalde afspraak wordt teruggezet |
| Betaling slaagt **na** het verlopen van de reservering | Geld ontvangen voor een slot dat inmiddels vrij of door een ander geboekt is |
| Webhook is **vervalst** | Afspraak bevestigd zonder betaling |

### 7.2 Maatregelen (voorstel)

1. **Inbox met unieke sleutel:** elk event eerst opslaan in PaymentEvent met unieke `(provider, event_id)`. Een tweede keer hetzelfde event wordt herkend en genegeerd.
2. **Alleen vooruit (U6):** een PAID-betaling kan nooit meer FAILED worden; een CONFIRMED-afspraak nooit meer HELD.
3. **Herstel bij gemiste webhooks:** bij openstaande betalingen periodiek de status bij de provider opvragen (de "fallback via full/cron sync" uit het afstudeerproject).
4. **Handtekening controleren:** webhooks alleen accepteren met geldige handtekening van de provider; de nep-provider doet dit ook, zodat de code-route gelijk is.
5. **Te late betaling (besluit V1):** is het slot nog vrij, dan wordt de afspraak alsnog bevestigd. Is het slot inmiddels bezet, dan volgt automatisch een volledige terugbetaling en ziet de klant dat op de statuspagina.

### 7.3 Betaalprovider-interface (concept)

Het domein praat met één interface; de nep-provider en later Stripe/Mollie implementeren die.

| Operatie | Doel |
|---|---|
| `create_payment(bedrag, referentie, idempotentiesleutel)` | Betaling starten, geeft betaal-URL en extern ID |
| `get_payment(extern_id)` | Status opvragen (voor herstel) |
| `refund(extern_id, bedrag, idempotentiesleutel)` | Terugbetalen |
| `parse_webhook(headers, body)` | Handtekening controleren en omzetten naar een intern event |

De **nep-provider** moet scenario's kunnen naspelen: geslaagd, mislukt, verlopen, dubbele webhook, vertraagde webhook, webhook in verkeerde volgorde, geen webhook. Zo is R5 testbaar zonder externe dienst.

## 8. Analyse referentieprototype

Het eerdere prototype (privéarchief) is gelezen op 17 december 2026. Er wordt **geen code gekopieerd**; patronen worden opnieuw en schoon opgebouwd.

| Onderdeel | Bevinding | Besluit |
|---|---|---|
| Bedragen in centen, getoond met `Intl.NumberFormat('nl-NL')` | Werkt en voorkomt afrondingsfouten | **Overnemen** als patroon (U3) |
| API-responsemodellen met Pydantic; databasefout → HTTP 503 zonder interne details | Veilig en testbaar | **Overnemen** als patroon |
| React-statussen laden / leeg / fout / opnieuw proberen, met `AbortController` | Goed gedrag, 36 tests | **Overnemen** als patroon, voor alle datavragen |
| Expliciete seed los van opstarten; named volume | Voorkomt verlies van gewijzigde data | **Overnemen** |
| Isolatie van een lege-databasetest in een tijdelijk schema | Slim, maar ingewikkeld | **Vervangen** door een aparte testdatabase in Docker Compose |
| Ruwe SQL via SQLAlchemy `text()`, geen migraties | Voldoende voor één tabel; niet voor dit model | **Vervangen**: databasemigraties (bijv. Alembic) — keuze in fase 3 |
| Unittests met gemockte database-engine | Test geen echte constraints | **Vervangen**: tests tegen echte PostgreSQL, nodig voor R4 |
| Navigatie op `window.location.pathname` zonder router | Bewuste keuze voor een kleine site | **Heroverwegen** in fase 3: boekingsflow heeft meerdere stappen |
| Afhankelijkheden vastgepind op 2023-versies | Verouderd | **Niet overnemen**: actuele versies, controleren in fase 3 |
| Database-wachtwoord `postgres/postgres` in Compose; poort 5432 open naar het netwerk | Alleen geschikt voor lokaal | **Niet overnemen**: configuratie via `.env`, alleen binden aan localhost |
| Code-bindmount in de container (`.:/app`) | Handig voor ontwikkeling | **Alleen** in een aparte ontwikkelconfiguratie |
| Boekingslink naar extern platform | Niet meer van toepassing | **Vervalt** (besluit eigen boekingssysteem) |

## 9. Validatie van het model

Elk scenario moet met het model en de statusovergangen te beschrijven zijn. Dit wordt in fase 3 omgezet naar testgevallen.

| # | Scenario | Verwachte uitkomst | Regel |
|---|---|---|---|
| S1 | Klant kiest slot en betaalt binnen 15 min | HELD → CONFIRMED | BR7, BR8 |
| S2 | Klant betaalt niet | HELD → EXPIRED, slot weer vrij | BR7 |
| S3 | Betaling mislukt, klant probeert opnieuw binnen 15 min | Tweede Payment PAID → CONFIRMED | §4.2 |
| S4 | Twee klanten reserveren hetzelfde slot tegelijk | Precies één HELD; de ander krijgt "niet meer beschikbaar" | BR12 |
| S5 | Overlappende afspraken met verschillende duur | Database weigert de tweede | BR12, 6.2 |
| S6 | Webhook PAID komt twee keer | Eén verwerking | 7.2 |
| S7 | FAILED-webhook na PAID | Status blijft PAID / CONFIRMED | U6 |
| S8 | Webhook komt nooit | Herstel via statusopvraag | 7.2 |
| S9 | Annulering 3 dagen vooraf | CANCELLED_REFUNDED, Refund EUR 25 | BR9 |
| S10 | Annulering 1 dag vooraf | CANCELLED_FORFEITED, geen Refund | BR9 |
| S11 | Artiest annuleert | CANCELLED_BY_ARTIST, Refund EUR 25 | BR11 |
| S12 | Dienst van 4 uur om 14:30 | Niet aangeboden (eindigt na 18:00) | BR4 |
| S13 | Slot over 23 uur | Niet aangeboden | BR3 |
| S14 | Artiest wijzigt prijs na boeking | Bestaande afspraak houdt oude prijs | §3.3 |
| S15a | Betaling slaagt na verlopen reservering; slot nog vrij | EXPIRED → CONFIRMED | V1 |
| S15b | Betaling slaagt na verlopen reservering; slot bezet | Afspraak blijft EXPIRED; automatische Refund EUR 25 | V1 |
| S16 | Klant probeert te boeken in een geblokkeerde periode | Niet aangeboden | BR13 |
| S17 | Klant boekt twee diensten (60 + 45 min) | Eén afspraak van 105 min, aanbetaling EUR 25 | V2, BR5 |

## 10. Besluiten (goedgekeurd door Eric op 17 december 2026)

| # | Vraag | Besluit |
|---|---|---|
| V1 | Wat gebeurt er als een betaling **na** het verlopen van de reservering slaagt? | Als het slot nog vrij is: alsnog bevestigen (EXPIRED → CONFIRMED, de enige toegestane overgang uit EXPIRED). Anders: automatisch volledig terugbetalen en de klant informeren via de statuspagina. |
| V2 | Mag een klant meerdere diensten in één afspraak boeken? | Ja; totale duur = som van de diensten; één aanbetaling van EUR 25 (BR5). |
| V3 | Kan de artiest tijd blokkeren (vakantie, ziekte)? | Ja, via Closure. Doorgevoerd als change request CR1: persona-regel BR13 (persona v1.1). |
| V4 | Wie zet een afspraak op NO_SHOW of COMPLETED? | De artiest, via het beheeroverzicht (R7). Geen automatische overgang. |
| V5 | Hoe weet de klant dat de afspraak bevestigd is? | MVP: bevestigingspagina met referentienummer. E-mail in fase 6, lokaal met een nep-mailservice. |

**Gevolg V1 voor het statusmodel (§4.1):** EXPIRED is niet langer altijd eindstatus. De overgang EXPIRED → CONFIRMED is alleen toegestaan bij een geslaagde betaling én een vrij slot; de exclusion constraint (§6) beslist over "vrij". Dit is een bewuste uitzondering op U6.

## 11. Risico's uit deze analyse

| Risico | Kans | Impact | Maatregel |
|---|---|---|---|
| Exclusion constraint onbekend terrein | Middel | Middel | Kleine spike (proefopzet) in fase 3 vóór het volledige ontwerp |
| Tijdzonefouten | Laag | Hoog | UTC-opslag; tests rond zomer- en wintertijd |
| Statusmodel groeit met elke uitzondering | Middel | Middel | Nieuwe status alleen via change request met scenario |
| Nep-provider wijkt te veel af van echte providers | Middel | Middel | Interface baseren op gemeenschappelijke kern van Stripe en Mollie (fase 2) |

## 12. Conclusie en volgende stap

Het Booking Core Model dekt alle bedrijfsregels BR1–BR12 en is voorbereid op productverkoop (PR1–PR4) via dezelfde betaallaag. De grootste technische risico's zijn gelijktijdigheid en betrouwbaarheid van webhooks; voor beide is een aanpak voorgesteld die door de database en een inbox wordt afgedwongen in plaats van alleen door code.

**Deliverable fase 1:** dit document, goedgekeurd op 17 december 2026. Fase 1 is afgerond.
**Volgende fase:** 2 — Ontwerponderzoek & advies (betaalproviders, Azure-diensten en kosten, IaC-tool).

## Bronnen

- Persona-briefing v1.0 en Projectplan & Roadmap v1.0 (dit project).
- Referentieprototype (privéarchief), gelezen 17 december 2026.
- Eigen afstudeerproject (2026): Event Core Model, providerabstractie, synchronisatiestrategieën; methodische referentie.
- PostgreSQL-documentatie over exclusion constraints en `btree_gist`: bevestigen bij de spike in fase 3.
