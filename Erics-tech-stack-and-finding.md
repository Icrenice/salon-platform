# Eric’s tech stack and finding

Doorlopend beslis- en bewijsrecord voor dit project. Nieuwste bovenaan. Oudere items worden nooit vervangen of verwijderd.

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
