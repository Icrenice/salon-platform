# Projectplan & Roadmap

Versie 1.1 · 17 december 2026 · Fase: Define · Status: **goedgekeurd door Eric op 17 december 2026** (zonder wijzigingen t.o.v. concept 0.1 van 15 december). v1.1: R2 en R7 aangevuld als gevolg van change request CR1 (persona BR13) en besluit V4 uit de technische analyse. Wijzigingen in scope of fasering via een change request in het bevindingenrecord.

## Inleiding

Dit projectplan beschrijft de aanpak van een leerproject waarin Eric een werkende boekings- en verkoopwebsite bouwt voor een fictieve haar- en make-upartiest (zie [persona-briefing](00-persona-briefing.md)). Het project volgt dezelfde onderzoeksmatige, gefaseerde aanpak als Erics afstudeerproject: analyse, ontwerp, validatie en realisatie wisselen elkaar af, en elke fase levert een concreet document of product op.

Verschil met het afstudeerproject: het doel is nu groei richting **Forward Deployed Engineer (FDE)**. Dat betekent naast backend en frontend ook cloud (Azure), infrastructure as code, CI/CD, betrouwbaarheid in productie en klantgerichte communicatie.

## Doel van het project

**Productdoel:** een werkende, testbare website waarop klanten van de persona zelf een afspraak boeken met aanbetaling, en haarproducten bestellen en betalen. De boekings- en betaallogica is eigen software.

**Leerdoelen (Eric):**

| ID | Leerdoel | Hoe aangetoond |
|---|---|---|
| L1 | Backenddiepte: domeinmodel, gelijktijdigheid, idempotentie | Geen dubbele boekingen of dubbele betalingsverwerking onder test |
| L2 | Integreren met externe systemen | Betaalprovider via een abstractielaag; eerst nep, later echte testmodus |
| L3 | Azure en infrastructure as code | Volledige omgeving opnieuw op te bouwen met één commando |
| L4 | CI/CD en kwaliteit | Elke wijziging getest en uitgerold via een pipeline |
| L5 | Productiebetrouwbaarheid | Logging, monitoring, health checks, secrets buiten de code |
| L6 | FDE-communicatie | Documentenset en een casus die Eric kan uitleggen en verdedigen |

**Tech stack (besloten door Eric):** Python (FastAPI) backend, React/TypeScript frontend, PostgreSQL, Docker, Azure.

## Requirements en acceptatiecriteria

Afgeleid uit de persona-briefing. "MUST" hoort bij de MVP (release 1), "SHOULD" bij release 2.

| ID | Requirement | Prio | Acceptatiecriterium | Bron |
|---|---|---|---|---|
| R1 | Klant ziet diensten met duur en prijs | MUST | Alle diensten uit de persona tonen correcte duur en prijs | §4 |
| R2 | Klant ziet alleen écht beschikbare tijdsloten | MUST | Sloten respecteren BR1–BR4 en BR13; geteste randgevallen (sluitingstijd, buffer, 24 uur/8 weken, geblokkeerde periode) | BR1–BR4, BR13 |
| R3 | Klant reserveert een slot en betaalt EUR 25 aanbetaling | MUST | Slot vastgehouden 15 min; na betaling status "bevestigd"; zonder betaling vervalt het slot | BR5, BR7, BR8 |
| R4 | Nooit twee bevestigde afspraken op hetzelfde slot | MUST | Gelijktijdigheidstest (meerdere gelijktijdige reserveringen) levert precies één succes | BR12 |
| R5 | Betaalstatus is betrouwbaar | MUST | Dubbele, mislukte, vertraagde en ongeordende webhooks leiden tot de juiste eindstatus | BR8 |
| R6 | Annuleren en terugbetalen volgens regels | MUST | Testgevallen voor > 48 uur, ≤ 48 uur, no-show en annulering door artiest | BR9, BR11 |
| R7 | Beheeroverzicht voor de artiest | MUST | Lijst van afspraken met status; periodes blokkeren; afspraak op no-show/afgerond zetten; beveiligd met inlog | §3, BR13 |
| R8 | Klant bestelt producten en betaalt volledig vooraf | SHOULD | Voorraad gereserveerd tijdens betalen; uitverkocht niet bestelbaar | PR1–PR4 |
| R9 | Verplaatsen van een afspraak | SHOULD | Eén keer kosteloos tot 48 uur vooraf; aanbetaling gaat mee | BR10 |
| R10 | Draait in Azure, reproduceerbaar uitgerold | MUST | Infrastructuur via IaC; deploy via pipeline; geen handmatige portalstappen nodig | L3, L4 |
| R11 | Observeerbaar en veilig | MUST | Health check incl. database; gecentraliseerde logs; secrets niet in Git | L5 |
| R12 | Bruikbaar op telefoon en met toetsenbord | MUST | Boekingsflow getest op mobiele breedte en met toetsenbord | — |

**Buiten scope (versie 1):** echte betalingen, verzending van producten, klantaccounts, meerdere medewerkers, sms, marketing, agenda-synchronisatie (ICS), meertaligheid.

## Stakeholders en input

| Stakeholder | Belang | Geleverde input | Hoe opgehaald | Invloed op project |
|---|---|---|---|---|
| Noa (persona, gespeeld door Eric) | Minder DM-werk, geen no-shows | Wensen en bedrijfsregels | Persona-briefing | Bepaalt requirements en acceptatie |
| Klanten van Noa (fictief) | Snel en zeker kunnen boeken | Verwachtingen over boekingsflow | Afgeleid; later eventueel testpersonen | Bepaalt UX en duidelijkheid van status |
| Eric als engineer | Leerdoelen L1–L6 | Technische keuzes en scope | Eigen planning | Bepaalt stack, fasering en diepgang |
| Betaalprovider (nep, later test) | Correcte betaalverwerking | API- en webhookgedrag | Documentatie en tests | Leidt tot abstractielaag en idempotente verwerking |
| Reviewer (mentor/collega, optioneel) | Kwaliteit en uitlegbaarheid | Feedback | Reviewmomenten | Aanscherpen van ontwerp en documentatie |

## Huidige voortgang

- Eerder klanttraject (privéarchief) leverde: requirements-ervaring, kostenonderzoek naar boekings- en betaalsystemen en een lokaal prototype (React + FastAPI + PostgreSQL, 36 frontendtests). Dit project begint **opnieuw** en gebruikt dat alleen als referentie.
- Besloten: eigen boekingssysteem; eerst een lokale nep-betaalprovider, later een echte provider in testmodus; geen extern boekingsplatform.
- Gereed in deze fase: persona-briefing v1.0 (goedgekeurd 15 december 2026) en dit projectplan v1.0 (goedgekeurd 17 december 2026). Fase 0 is afgerond.

## Onderzoek en ontwikkelaanpak

Gefaseerd en onderzoeksmatig, zoals in het afstudeerproject. Elke fase heeft een doel, activiteiten en een deliverable. Elke materiële keuze krijgt een beslisrecord in [Eric's tech stack and finding](../Erics-tech-stack-and-finding.md) met alternatieven, voor- en nadelen, meetmethode en bewijsstatus (PLANNED / BUILT / VERIFIED / DELIVERED). Eén hoofdtaak tegelijk.

## Projectfasering

Geen kalenderweken: het project loopt naast werk. Een fase is klaar als de deliverable er is en gecontroleerd is.

### Fase 0 — Define (nu)

- **Doel:** probleem, persona en scope vastleggen.
- **Activiteiten:** persona-briefing, projectplan, requirements en acceptatiecriteria.
- **Deliverable:** goedgekeurde persona-briefing en projectplan.

### Fase 1 — Technische analyse

- **Doel:** begrijpen wat er nodig is en wat herbruikbaar is.
- **Activiteiten:** referentieprototype analyseren (wat hergebruiken, wat niet); **Booking Core Model** opstellen (dienst, tijdslot, reservering, betaling, bestelling) met randgevallen; beschikbaarheidsalgoritme uitwerken; gelijktijdigheidsrisico's in kaart brengen.
- **Deliverable:** Technische analyse met domeinmodel.

### Fase 2 — Ontwerponderzoek & advies (incl. provideranalyse)

- **Doel:** onderbouwde keuzes voor betaling en cloud.
- **Activiteiten:** betaalprovideranalyse (nep-provider-ontwerp; Stripe en Mollie testmodus: webhooks, idempotentie, voorwaarden, KvK-vereiste); Azure-dienstenanalyse (hosting, database, secrets, monitoring, kosten en gratis tegoed); keuze IaC-tool (Bicep of Terraform).
- **Deliverable:** Ontwerponderzoek & advies met beslisrecords en kostenoverzicht.

### Fase 3 — Technisch ontwerp

- **Doel:** bouwklaar ontwerp.
- **Activiteiten:** databaseschema met constraints tegen dubbele boekingen; statusmachine voor afspraken en betalingen; API-contract; webhookverwerking; architectuurdiagram lokaal en Azure; product backlog.
- **Deliverable:** Technisch ontwerp en product backlog.

### Fase 4 — MVP lokaal (Proof of Concept)

- **Doel:** werkende boekingsflow met nep-betaalprovider, volledig lokaal.
- **Activiteiten:** backend, frontend, nep-provider met webhooks, Docker Compose, geautomatiseerde tests (incl. gelijktijdigheid en webhookscenario's).
- **Deliverable:** werkende lokale MVP en testresultaten voor R1–R7, R12.

### Fase 5 — Cloud (Azure)

- **Doel:** dezelfde MVP betrouwbaar in Azure.
- **Activiteiten:** infrastructuur via IaC; CI/CD via GitHub Actions; secrets in een kluis; logging en monitoring; budgetalarm; health checks; herstel- en afbraakprocedure.
- **Deliverable:** draaiende omgeving in Azure; R10, R11 aangetoond.

### Fase 6 — Uitbreiding

- **Doel:** de abstractielaag en het model valideren met echte uitbreidingen (zoals de tweede ticketprovider in het afstudeerproject).
- **Activiteiten:** echte betaalprovider in testmodus achter dezelfde interface; productbestellingen (R8) via dezelfde betaallaag; verplaatsen (R9); optioneel CSV-import van oude afspraken.
- **Deliverable:** uitgebreide versie en evaluatie van de abstractielaag.

### Fase 7 — Afronding

- **Doel:** project overdraagbaar en uitlegbaar maken.
- **Activiteiten:** testrapport, handover-document, casus/eindverslag, demo.
- **Deliverable:** volledige documentenset en een demo.

## Validatiestrategie

| Onderdeel | Validatiemethode | Moment |
|---|---|---|
| Persona en requirements | Elke requirement herleidbaar naar een bedrijfsregel; geen regel zonder requirement | Fase 0 |
| Booking Core Model | Randgevallen doorlopen: sluitingstijd, buffer, verlopen reservering, annulering, verplaatsing | Fase 1 |
| Betaalabstractie | Nep-provider en echte testprovider doorlopen dezelfde testset | Fase 2, 4, 6 |
| Database | Constraint-tests: dubbele boeking wordt door de database geweigerd, niet alleen door code | Fase 4 |
| Webhooks | Dubbele, mislukte, vertraagde en ongeordende events geven de juiste eindstatus | Fase 4, 6 |
| Cloud | Omgeving afbreken en opnieuw opbouwen via IaC; deploy via pipeline | Fase 5 |
| Eindresultaat | Requirements en acceptatiecriteria nalopen, afwijkingen vastleggen | Fase 7 |

## Risicoanalyse

| Risico | Type | Kans | Impact | Maatregel |
|---|---|---|---|---|
| Scope groeit (shop + booking + cloud tegelijk) | Project | Hoog | Hoog | Producten pas in fase 6; één hoofdtaak tegelijk; release 1 = boeken |
| Azure-kosten lopen op | Financieel | Middel | Hoog | Budgetalarm vanaf dag één; kleinste tiers; omgeving afbreken als die niet gebruikt wordt; kosten vooraf in fase 2 |
| Dubbele boekingen bij gelijktijdige aanvragen | Technisch | Middel | Hoog | Databaseconstraint + transacties; gelijktijdigheidstests |
| Webhooks dubbel, te laat of in verkeerde volgorde | Technisch | Hoog | Hoog | Idempotente verwerking op event-ID; statusovergangen alleen vooruit; tests |
| Testmodus echte provider vereist bedrijfsgegevens | Extern | Middel | Middel | Nep-provider eerst; voorwaarden checken in fase 2; project werkt ook zonder |
| Persona-regels worden "aangepast" voor gemak | Kwaliteit | Middel | Middel | Change requests met reden en datum (persona §9) |
| Te weinig tijd naast werk | Project | Hoog | Middel | Kleine fases met eigen deliverable; elke fase op zichzelf waardevol |
| Secrets in Git | Beveiliging | Laag | Hoog | `.env` in `.gitignore`; secrets in Azure-kluis; controle vóór push |

## Verwacht eindresultaat

- Een werkende website met eigen boekingssysteem, aanbetaling en productbestellingen.
- Een betaallaag met nep-provider en een echte provider in testmodus achter één interface.
- Een reproduceerbare Azure-omgeving via IaC, met CI/CD, monitoring en secrets-beheer.
- Een volledige documentenset (zie README) en een casus die Eric kan uitleggen in een FDE-sollicitatie.

## Bronnenlijst

- Persona-briefing v0.1 (dit project).
- Eigen eerdere projectdocumentatie (privéarchief): requirements-, betaal- en ontwerpdocumenten van een gestopt klanttraject; alleen als structuurreferentie gebruikt.
- Eigen afstudeerproject (2026): projectplan en documentenset, als methodische referentie.
- roadmap.sh, Forward Deployed Engineer Roadmap: rol en benodigde vaardigheden.
