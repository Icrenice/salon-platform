# Testplan

Studio Noa (werknaam) — boekings- en verkoopplatform
Gemaakt door: Eric
Versienummer: 1.0
Datum: 18-12-2026
Status: goedgekeurd door Eric op 18-12-2026 (v0.2 verwerkte de eigen review van v0.1: 13 punten)

## Inhoudsopgave

1. Inleiding
2. Doel van het testen
3. Testomgeving
4. Teststrategie
5. Testtypen en testgevallen
6. Testdekking per requirement
7. Testgegevens en bewijsvoering
8. Start- en stopcriteria
9. Beperkingen van de teststrategie
10. Conclusie testplan
Bronnenlijst

## 1. Inleiding

Het [technisch ontwerp](04-technisch-ontwerp.md) beschrijft hoe het platform is opgebouwd. De [product backlog](05-product-backlog.md) deelt dat op in items met acceptatiecriteria. Dit testplan vertaalt de requirements (R1–R12), de scenario's S1–S17 uit de [technische analyse](02-technische-analyse.md) en de acceptatiecriteria naar een teststrategie. Zo is het testen **reproduceerbaar en navolgbaar**: elke test is terug te voeren op een requirement, en elke requirement die in fase 4–5 wordt gebouwd heeft minstens één test. R8 en R9 (fase 6) krijgen hun tests zodra ze worden gebouwd.

Dit document beschrijft wat er getest wordt, hoe, waarmee en welk bewijs wordt vastgelegd. Het bouwt voort op technisch ontwerp v1.1 en product backlog v1.1, die beide naar aanleiding van de review van dit testplan zijn bijgewerkt. De uitkomsten komen in het testrapport (08). De testcode zelf wordt in fase 4 gebouwd, tegelijk met de functionaliteit. De commando's in hoofdstuk 3 zijn daarom de **geplande** commando's; in het realisatiedocument (06) worden ze bevestigd of bijgesteld.

## 2. Doel van het testen

De tests moeten aantonen dat:

- een klant alleen tijdsloten krijgt aangeboden die volgens BR1–BR4 en BR13 echt beschikbaar zijn;
- er nooit twee actieve afspraken op hetzelfde tijdslot staan, ook niet bij gelijktijdige verzoeken (R4);
- een afspraak pas bevestigd is als de aanbetaling echt binnen is, ook bij dubbele, ongeordende, vervalste of gemiste betaalmeldingen (R5);
- annuleren en terugbetalen precies volgens de 48-uursregel werken (R6);
- Noa haar agenda kan beheren en dat alleen zij daar toegang toe heeft (R7);
- de omgeving in Azure via code opnieuw op te bouwen, te volgen en veilig is (R10, R11);
- de boekingsflow werkt op een telefoonscherm en met alleen een toetsenbord (R12).

Dit is belangrijk omdat de grootste risico's van dit project (dubbele boekingen en onjuiste betaalstatus) zich niet tonen bij normaal gebruik. Ze verschijnen alleen bij gelijktijdigheid, netwerkproblemen of randgevallen in tijd. Die situaties moeten daarom bewust worden nagespeeld in plaats van afgewacht.

## 3. Testomgeving

De tabel beschrijft de onderdelen van de testomgeving. Exacte versies worden in het realisatiedocument vastgelegd.

| Onderdeel | Beschrijving |
|---|---|
| Werkplek | Windows 11 met Docker Desktop; Git Bash of PowerShell |
| Backend-tests | Python 3.12, pytest; API-aanroepen via de testclient van FastAPI |
| Testdatabase | PostgreSQL 16 in Docker Compose-profiel `test`, gebonden aan `127.0.0.1`, apart van de ontwikkeldatabase; schema via Alembic-migraties; per test een schone toestand |
| Nep-betaalprovider | Eigen container (PB-08) met scenariomodus; in tests ook in hetzelfde proces te starten |
| Klok | Vaste `Clock` in tests (OD3); referentiemoment **dinsdag 12-01-2027 09:00 Europe/Amsterdam** tenzij een test anders zegt |
| Frontend-tests | Vitest en React Testing Library (zelfde aanpak als het referentieprototype) |
| Handmatige acceptatietests | Lokale volledige stack (PB-03) in een browser; mobiele breedte 375 px via de ontwikkeltools van de browser |
| CI | GitHub Actions op een Ubuntu-runner met een PostgreSQL 16-service (PB-20) |
| Cloud | Azure-omgeving `dev`, opgebouwd met Terraform (fase 5) |

De tabel laat zien dat lokaal, in CI en in Azure dezelfde soort database wordt gebruikt: PostgreSQL 16. Hierdoor gedragen de constraint en de transacties zich in elke omgeving gelijk, en is een geslaagde test lokaal ook betekenisvol voor Azure.

### Geplande commando's

Testdatabase starten:

```powershell
docker compose --profile test up -d db-test
```

Backend-tests (unit, daarna integratie), met een rapport als bewijs:

```powershell
pytest backend/tests/unit
pytest backend/tests/integration --junitxml=test-results/backend-integration.xml
```

Frontend-tests en build:

```powershell
npm --prefix frontend test -- --run
npm --prefix frontend run build
```

Infrastructuurcontrole:

```powershell
terraform -chdir=infra/terraform/envs/dev fmt -check -recursive
terraform -chdir=infra/terraform/envs/dev validate
```

**Verwacht resultaat:** elk commando eindigt met exitcode 0; pytest en Vitest melden 0 gefaalde tests. In CI blokkeert een niet-nul exitcode het samenvoegen van de pull request.

**Vastleggen van bewijs:** de JUnit-XML-rapporten en de link naar de CI-run worden in het testrapport opgenomen. Handmatige tests worden vastgelegd met schermafbeeldingen (`Figuur N`).

## 4. Teststrategie

De strategie volgt de lagen uit het technisch ontwerp (§4): hoe dichter bij de bedrijfsregels, hoe meer en hoe snellere tests.

| Testniveau | Doel | Voorbeelden |
|---|---|---|
| Unit (UT) | Bedrijfsregels en frontendcomponenten los testen, zonder database of netwerk | Beschikbaarheid, statusovergangen, annuleringsregels, webhookhandtekening, dienstenlijst |
| Integratie (IT) | Code samen met een echte database en de nep-provider testen | Exclusion constraint, gelijktijdige reserveringen, webhookverwerking, onderhoudstaak |
| Acceptatie (AT) | Volledige gebruikersflows doorlopen zoals klant en artiest ze ervaren | Boeken en betalen op een telefoonscherm, beheer, annuleren |
| Regressie (RT) | Voorkomen dat iets wat werkte later breekt | Volledige testset bij elke pull request; zelfde betaalscenario's tegen elke provider |
| Niet-functioneel (NF) | Cloud, beveiliging, observability en kosten | Opnieuw opbouwen met Terraform, geen secrets, alerts, budget |
| Review (RV) | Controles die (deels) menselijke beoordeling vragen | Architectuurregels, codereview per pull request |

Het niveau **IT** is een aanvulling op de standaardindeling van de documentatiemethode (UT, AT, RT, RV, NF). Het is nodig omdat de belangrijkste regel van dit project (geen dubbele boekingen) door de database wordt bewaakt en dus alleen met een echte database te testen is.

### Keuzes in de strategie

- **Echte PostgreSQL in plaats van een nagebootste database.** Het referentieprototype testte met een nagebootste database (technische analyse §8). Dat kan de exclusion constraint, transacties en gelijktijdigheid niet aantonen. Er is daarom gekozen voor integratietests tegen een echte, aparte testdatabase.
- **Nep-provider in plaats van een externe sandbox in fase 4.** Foutscenario's zoals een dubbele, ongeordende of nooit verstuurde webhook zijn bij een echte provider moeilijk op te roepen. De nep-provider kan ze op verzoek nabootsen (A1). In fase 6 draait dezelfde scenarioset tegen de Stripe-sandbox (RT-02).
- **Vaste klok.** Tijdgebonden regels (24 uur, 15 minuten, 48 uur, zomertijd) worden met een vaste `Clock` getest in plaats van te wachten of de systeemtijd te wijzigen.
- **Handmatige acceptatietests voor mobiel en toetsenbord.** Geautomatiseerde browsertests (bijvoorbeeld Playwright) voegen een extra hulpmiddel en onderhoud toe. Voor één boekingsflow is een vaste handmatige checklist met schermafbeeldingen voldoende (OD6). Dit wordt heroverwogen als de flow vaak verandert.
- **Testen in de pull request, niet achteraf.** Elk backlog-item levert zijn tests mee (definition of done, doc 05 §2).

## 5. Testtypen en testgevallen

Elke tabel noemt per testgeval het doel of scenario, het verwachte resultaat en de gekoppelde requirement of regel. De kolom "Item" verwijst naar het backlog-item waarin de test wordt gebouwd; de acceptatiecriteria van dat item staan in de [product backlog](05-product-backlog.md). Het verwachte resultaat is steeds de toetsbare vorm van zo'n acceptatiecriterium.

Tenzij anders vermeld, gebruiken tests het referentiemoment uit hoofdstuk 3. Tests die zelf een moment kiezen, noemen dat in de kolom "Doel / scenario".

### 5.1 Unittests: backend

Type: Unit

| ID | Testcase | Doel / scenario | Verwacht resultaat | Item | Gekoppeld |
|---|---|---|---|---|---|
| UT-01 | Starttijden binnen werktijden | Lege dinsdag, lege zondag en lege maandag; dienst 60 min | Starttijden 10:00 t/m 17:00 op :00 en :30; geen tijden op zondag of maandag | PB-06 | R2, BR1, BR4 |
| UT-02 | Voorbeeld technische analyse §5.2 | Bezet 10:00–11:30, dienst 60 min | 10:00 en 11:30 niet vrij (overlap en buffer); 12:00 en 17:00 vrij; 17:30 niet vrij | PB-06 | R2, BR2, BR4 |
| UT-03 | Dienst eindigt na sluitingstijd | Dienst 240 min om 14:30 (S12) | Niet aangeboden | PB-06 | R2, BR4 |
| UT-04 | Minimaal 24 uur vooraf | Nu: dinsdag 12-01-2027 11:00. Woensdag 13-01 10:00 (over 23 uur, S13) en 11:00 (over precies 24 uur) | 10:00 niet aangeboden; 11:00 wel | PB-06 | R2, BR3 |
| UT-05 | Maximaal 8 weken vooruit | Nu: dinsdag 12-01-2027 11:00. Dinsdag 09-03-2027 11:00 (precies 8 weken) en woensdag 10-03-2027 11:00 (8 weken + 1 dag) | Eerste wel, tweede niet aangeboden | PB-06 | R2, BR3 |
| UT-06 | Blokkade | Dag met blokkade 12:00–18:00, dienst 60 min (S16) | Starttijden t/m 11:00 (afspraak eindigt om 12:00; buffer mag in de blokkade vallen, doc 04 §7); 11:30 en later niet | PB-06, PB-17 | R2, BR13 |
| UT-07 | Meerdere diensten | 60 + 45 min (S17) | Eén blok van 105 min + 15 min buffer; aanbetaling 2500 cent | PB-06 | R2, V2, BR5 |
| UT-08 | Zomertijd | Dinsdag 23-03-2027 en dinsdag 30-03-2027, beide 10:00 lokaal | Opgeslagen als 09:00 UTC respectievelijk 08:00 UTC; weergave beide 10:00 | PB-06 | U4 |
| UT-09 | Statusovergangen | Elke combinatie uit doc 04 §6 en elke niet-genoemde combinatie | Toegestane overgangen slagen; alle andere geven een fout | PB-07 | U6 |
| UT-10 | Annuleren meer dan 48 uur vooraf | 3 dagen vooraf (S9) | CANCELLED_REFUNDED, terugbetaling 2500 cent | PB-14 | R6, BR9 |
| UT-11 | Annuleren 48 uur of minder vooraf | 1 dag vooraf (S10) en precies 48 uur | CANCELLED_FORFEITED, geen terugbetaling | PB-14 | R6, BR9 |
| UT-12 | No-show en afgerond | Vóór en na de starttijd | Vóór starttijd geweigerd; erna toegestaan | PB-16 | R7, V4 |
| UT-13 | Bedragen | Totaal 16000 cent | Aanbetaling 2500, restant 13500; geen kommagetallen | PB-09 | BR5, U3 |
| UT-14 | Webhookhandtekening | Geldig; gewijzigde body; verkeerd geheim; tijdstempel 6 min oud | Alleen de eerste geaccepteerd | PB-10 | R5 |
| UT-15 | Alleen vooruit bij betaalstatus | PAID gevolgd door FAILED (S7) | Status blijft PAID | PB-10 | R5, U6 |
| UT-16 | Domein is frameworkvrij | Imports in `domain/` | Geen import van FastAPI, SQLAlchemy of provideradapters | PB-02 | OD2 |
| UT-17 | Nep-provider | Betaling en terugbetaling twee keer aanmaken met dezelfde sleutel; webhook versturen; elk scenario (dubbel, vertraagd, verkeerde volgorde, niet versturen) | Eén betaling en één terugbetaling; webhook ondertekend en met alleen event-ID, type en betaling-ID; elk scenario gedraagt zich zoals ingesteld | PB-08 | R5, A1 |

De backend-unittests dekken alle tijdgebonden regels met expliciete momenten, zodat een regel niet "toevallig" slaagt doordat een tijdstip al buiten de werktijden valt. UT-14 en UT-17 testen de infrastructuurlaag en UT-16 de architectuur; ze staan hier omdat ze net als de domeintests zonder database draaien.

### 5.2 Unittests: frontend

Type: Unit (frontend)

| ID | Testcase | Doel / scenario | Verwacht resultaat | Item | Gekoppeld |
|---|---|---|---|---|---|
| UT-20 | Dienstenlijst | API geeft laden, lege lijst, fout, resultaat | Juiste weergave per toestand; knop opnieuw proberen bij fout; prijzen als `€ 45,00` | PB-05 | R1 |
| UT-21 | Eén idempotentiesleutel per poging | Dubbelklik op "Reserveren" | Beide verzoeken hebben dezelfde `Idempotency-Key` | PB-18 | R3, R4 |
| UT-22 | Slot niet meer beschikbaar | API geeft 409 `slot_unavailable` | Duidelijke melding en een vernieuwde lijst met tijden | PB-18 | R2, R4 |
| UT-23 | Eerlijke status | Status HELD, daarna CONFIRMED | Eerst "Betaling wordt verwerkt…", pas bij CONFIRMED "Bevestigd" | PB-13 | R3, BR8 |
| UT-24 | Formulier toegankelijk | Formulier met ontbrekend e-mailadres | Elk veld heeft een label; foutmelding is aan het veld gekoppeld | PB-18 | R12 |

De frontendtests controleren vooral eerlijkheid naar de klant: de juiste toestand tonen en niet te vroeg "Bevestigd" melden. De bedrijfsregels zelf worden in de backend getest.

### 5.3 Integratietests: database en API

Type: Integratie (echte PostgreSQL)

| ID | Testcase | Doel / scenario | Verwacht resultaat | Item | Gekoppeld |
|---|---|---|---|---|---|
| IT-01 | Migraties | Lege database → laatste migratie | Alle tabellen en constraints uit doc 04 §5 aanwezig, inclusief `appointment_no_overlap` | PB-04 | R4 |
| IT-02 | Overlap met andere duur | Afspraak 240 min, daarna 60 min die erin valt (S5); daarna aansluitend blok | Tweede geweigerd door de database; aansluitend blok geaccepteerd | PB-04 | R4, BR12 |
| IT-03 | Gelijktijdige reserveringen | 10 parallelle verzoeken op hetzelfde slot, elk met een eigen klant, een eigen `Idempotency-Key` en een eigen verbinding, tegelijk gestart; 20 herhalingen (S4) | Per herhaling precies 1× 201 en 9× 409; precies één actieve afspraak | PB-07 | R4, BR12 |
| IT-04 | Herhaald verzoek | Twee keer `POST /api/appointments` met dezelfde `Idempotency-Key` | Zelfde antwoord; één afspraak en één betaling | PB-07 | R3, R4 |
| IT-05 | Verlopen reservering | HELD met verlopen `held_until`, daarna nieuwe reservering op hetzelfde slot (S2) | Oude wordt EXPIRED; nieuwe slaagt | PB-07 | R3, BR7 |
| IT-06 | Prijssnapshot | Prijs wijzigen na boeking (S14) | Bestaande afspraak houdt de oude prijs | PB-07 | R1, R3 |
| IT-07 | Diensten-endpoint | Actieve en inactieve diensten | Alleen actieve, in vaste volgorde, prijs in centen | PB-05 | R1 |
| IT-08 | Database onbereikbaar | De API wijst in deze test naar een onbereikbare database (andere verbindingsgegevens); de testdatabase zelf blijft draaien | 503 met vaste tekst zonder interne details; `/health/ready` 503; `/health/live` 200 | PB-19 | R11 |
| IT-09 | Beheer afgeschermd | Admin-endpoints zonder sessie; inloggen met fout en goed wachtwoord | 401 zonder sessie en bij fout wachtwoord; bij goed wachtwoord een cookie met `HttpOnly`, `Secure`, `SameSite=Strict` | PB-15 | R7, R11 |
| IT-10 | Logs | Volledige boeking met herkenbaar test-e-mailadres en telefoonnummer | Elke logregel is geldige JSON met een `request_id`; e-mailadres en telefoonnummer komen in geen enkele regel voor | PB-19 | R11 |
| IT-11 | Blokkade via beheer | Blokkade toevoegen op een dag met een bestaande afspraak (S16); daarna de blokkade verwijderen | Geen slots in de periode; bestaande afspraak blijft en toont een waarschuwing; na verwijderen zijn de slots terug | PB-17 | R7, BR13 |
| IT-12 | Onbekend token | `GET /api/appointments/{onbekend}` | 404 | PB-13 | R3 |
| IT-13 | Servercontrole bij reserveren | `POST /api/appointments` rechtstreeks, buiten de frontend om, voor een slot over 23 uur, om 09:00, om :15, eindigend na 18:00 en binnen een blokkade | Elk verzoek 409 `slot_unavailable`; geen afspraak en geen betaling aangemaakt | PB-07 | R2, R4, BR1–BR4, BR13 |
| IT-14 | Sessie verloopt | Inloggen; klok 8 uur en 1 minuut vooruit; admin-endpoint aanroepen | 401; opnieuw inloggen nodig | PB-15 | R7, R11 |

Deze tests tonen aan dat de regels in de database en op de server gelden, en niet alleen in de frontend. IT-13 is daarbij de tegenhanger van de unittests UT-01 t/m UT-07: dezelfde regels, maar dan via de API.

### 5.4 Integratietests: betaalscenario's

Type: Integratie (echte PostgreSQL en nep-provider in scenariomodus)

Deze set is dezelfde als in de validatiestrategie van het projectplan: "nep-provider en echte testprovider doorlopen dezelfde testset". De set wordt daarom providerneutraal opgezet (zie RT-02).

| ID | Testcase | Doel / scenario | Verwacht resultaat | Item | Gekoppeld |
|---|---|---|---|---|---|
| IT-20 | Geslaagde betaling | Reserveren en binnen 15 min betalen (S1) | HELD → CONFIRMED; betaling PAID | PB-09, PB-10 | R3, R5, BR8 |
| IT-21 | Mislukt en opnieuw | Eerste betaling FAILED, tweede PAID binnen 15 min (S3) | CONFIRMED; twee betalingen, één PAID | PB-09 | R3 |
| IT-22 | Dubbele webhook | Zelfde event twee keer (S6) | Eén verwerking; één statuswijziging; tweede antwoord 204 | PB-10 | R5 |
| IT-23 | Ongeordende webhook | FAILED-event komt na PAID (S7) | Status blijft PAID / CONFIRMED | PB-10 | R5, U6 |
| IT-24 | Webhook komt nooit | Scenario "niet versturen", daarna onderhoudstaak (S8) | Na de onderhoudstaak CONFIRMED | PB-12 | R5 |
| IT-25 | Vervalste webhook | Ongeldige handtekening | 400; niets veranderd in de database | PB-10 | R5, R11 |
| IT-26 | Verwerking faalt halverwege | Fout opgewekt na het opslaan van het event | Antwoord 500; `processed_at` leeg; bij herhaling alsnog verwerkt | PB-10 | R5 |
| IT-27 | Late betaling, slot vrij | Betaling na verlopen reservering; slot nog vrij (S15a) | EXPIRED → CONFIRMED | PB-11 | R5, V1 |
| IT-28 | Late betaling, slot bezet | Betaling na verlopen reservering; slot inmiddels bezet (S15b) | Blijft EXPIRED; precies één terugbetaling, ook als het event twee keer komt | PB-11 | R5, V1 |
| IT-29 | Annuleren door klant | Meer dan 48 uur en 48 uur of minder vooraf; daarna nogmaals annuleren (S9, S10) | Juiste eindstatus; terugbetaling alleen bij meer dan 48 uur; tweede annulering geen extra effect | PB-14 | R6, BR9 |
| IT-30 | Annuleren door artiest | Noa annuleert (S11) | CANCELLED_BY_ARTIST; terugbetaling 2500 cent | PB-16 | R6, R7, BR11 |
| IT-31 | Onderhoudstaak herhaald | Verlopen reservering met openstaande betaling; taak twee keer direct na elkaar | Afspraak EXPIRED; betaling blijft PENDING (alleen de provider wijzigt de betalingsstatus, doc 04 §10); tweede run verandert niets | PB-12 | BR7, V1 |
| IT-32 | Nieuwe betaalpoging na verlopen reservering | `POST /api/appointments/{token}/payments` na `held_until` | 409 `hold_expired`; geen nieuwe betaling | PB-09 | R3, BR7 |
| IT-33 | Onbekende betaling bij de provider | Nep-provider opnieuw gestart (staat kwijt); onderhoudstaak of webhook vraagt de status op | Fout gelogd zonder persoonsgegevens; geen statuswijziging; API blijft werken | PB-10, PB-12 | R5, R11 |

De betaalscenario's dekken elke manier waarop een betaalmelding kan afwijken: dubbel, ongeordend, vervalst, te laat, nooit, of over een betaling die de provider niet meer kent. In alle gevallen moet de eindstatus kloppen zonder handmatig ingrijpen.

### 5.5 Acceptatietests

Type: Acceptatie (handmatig, lokale volledige stack; AT-06 in Azure)

| ID | Testcase | Doel / scenario | Verwacht resultaat | Item | Gekoppeld |
|---|---|---|---|---|---|
| AT-01 | Boeken op een telefoon | Op 375 px breedte: dienst kiezen, tijd kiezen, gegevens invullen, betalen op de nep-betaalpagina | Statuspagina toont "Bevestigd" met display-code en restant | PB-18 | R1, R2, R3, R12 |
| AT-02 | Boeken met alleen het toetsenbord | Zelfde flow zonder muis | Elke stap bereikbaar met Tab, Enter en spatie; focus steeds zichtbaar | PB-18 | R12 |
| AT-03 | Beheer door Noa | Inloggen, weekoverzicht bekijken, afspraak op afgerond en no-show zetten, afspraak annuleren | Juiste statussen; terugbetaling bij annulering; uitloggen werkt | PB-15, PB-16 | R7 |
| AT-04 | Periode blokkeren | Noa blokkeert een dag; klant zoekt een tijd op die dag | Geen tijden zichtbaar | PB-17 | R7, BR13 |
| AT-05 | Klant annuleert | Via de statuspagina: een afspraak meer dan 48 uur vooraf annuleren, en bij een tweede afspraak binnen 48 uur alleen tot de bevestigingsstap gaan | Eerste: na annuleren "Geannuleerd, aanbetaling terugbetaald". Tweede: vóór bevestigen een duidelijke waarschuwing dat de aanbetaling vervalt | PB-14 | R6, BR9 |
| AT-06 | Boeken in Azure | AT-01 op de Azure-omgeving | Zelfde uitkomst als lokaal | PB-22 | R10 |

De acceptatietests volgen de flows van de twee gebruikers uit de persona. Ze laten zien dat de onderdelen samen werken zoals een klant en Noa ze ervaren, wat de unit- en integratietests afzonderlijk niet aantonen.

### 5.6 Regressietests

Type: Regressie

| ID | Testcase | Doel / scenario | Verwacht resultaat | Item | Gekoppeld |
|---|---|---|---|---|---|
| RT-01 | Volledige set per pull request | Alle UT en IT plus frontendbuild in GitHub Actions | Alles groen; bij een fout is samenvoegen geblokkeerd | PB-20 | L4 |
| RT-02 | Zelfde betaalscenario's per provider | IT-20 t/m IT-33 tegen de Stripe-sandbox (fase 6), voor zover de sandbox het scenario kan opwekken | Zelfde eindstatussen als bij de nep-provider; geen wijziging in `application` of `domain` nodig | PB-25 | L2, A2 |

RT-02 is de toets voor leerdoel L2: als dezelfde scenarioset zonder wijzigingen in de kern tegen een echte provider slaagt, is de betaalabstractie aangetoond.

### 5.7 Niet-functionele tests

Type: Niet-functioneel

| ID | Testcase | Doel / scenario | Verwacht resultaat | Item | Gekoppeld |
|---|---|---|---|---|---|
| NF-01 | Geen secrets | Repository en images scannen op secrets (hulpmiddel kiezen in fase 4) | Geen echte secrets gevonden; `.env` niet in Git | PB-03, PB-23 | R11 |
| NF-02 | Infrastructuurcode geldig | `terraform fmt -check` en `validate` in de pipeline | Beide slagen | PB-21 | R10 |
| NF-03 | Opnieuw opbouwen | `terraform destroy`, daarna `apply` en de pipeline | Werkende omgeving; `/health/ready` geeft 200; geen handmatige stappen in de portal | PB-21, PB-22 | R10, L3 |
| NF-04 | Geen Azure-secrets in GitHub | Instellingen van repository en workflows nalopen | Alleen ID's (tenant, subscription, client); authenticatie via OIDC | PB-22 | R11, A7 |
| NF-05 | Secrets uit Key Vault | Configuratie van de Container Apps bekijken | Secrets verwijzen naar Key Vault via managed identity; geen waarden in de configuratie | PB-23 | R11, A5 |
| NF-06 | Logs en traces | Een boeking uitvoeren in Azure | Verzoek terug te vinden in Application Insights met `request_id` | PB-24 | R11 |
| NF-07 | Alert bij uitval | Ready-check laten falen (bijv. de API tijdelijk naar een niet-bestaande database laten wijzen) | Alert binnen de ingestelde termijn | PB-24 | R11 |
| NF-08 | Kosten | Na de eerste week: kostenoverzicht en budgetalarm controleren | Kosten binnen het budget; alarm van EUR 5 ingesteld; opslag 32 GB zonder automatisch groeien; API met minimaal 0 replicas | PB-21 | A8 |

De niet-functionele tests kunnen grotendeels alleen in Azure worden uitgevoerd. Ze tonen aan dat de cloudleerdoelen (L3, L5) en de kostenafspraken uit het ontwerponderzoek (A8) in de praktijk zijn waargemaakt.

### 5.8 Reviews

Type: Review

| ID | Testcase | Doel / scenario | Verwacht resultaat | Item | Gekoppeld |
|---|---|---|---|---|---|
| RV-01 | Codereview per pull request | Elke wijziging nalopen tegen de definition of done (AGENTS.md §9) | Tests aanwezig, beslissingen vastgelegd, risico's benoemd | Alle | — |
| RV-02 | Ontwerp tegen realisatie | Na fase 4: realisatie vergelijken met doc 04 | Afwijkingen beschreven in het realisatiedocument | — | — |

Reviews leveren geen "geslaagd" of "gefaald" op zoals een test, maar wel bewijs dat het werk is nagelopen. Ze vangen wat geen test vangt: leesbaarheid, ontbrekende beslissingen en afwijkingen van het ontwerp.

### Al uitgevoerde validatie

Spike 01 (PB-01) is op 18-12-2026 uitgevoerd: de exclusion constraint gedraagt zich zoals ontworpen (H1–H4 bevestigd). Dit is validatie van het ontwerp, geen test van de gebouwde applicatie. IT-01 t/m IT-03 herhalen dit tegen het echte schema.

## 6. Testdekking per requirement

De volgende tabel breidt de traceability matrix uit met de testgevallen. Zo is per requirement zichtbaar met welke tests hij wordt aangetoond.

| Requirement | Testvorm | Testcase-ID's |
|---|---|---|
| R1 Diensten met duur en prijs | Unit, integratie, acceptatie | UT-20, IT-06, IT-07, AT-01 |
| R2 Alleen echt beschikbare tijdsloten | Unit, integratie, acceptatie | UT-01 t/m UT-07, UT-22, IT-11, IT-13, AT-01, AT-04 |
| R3 Reserveren en aanbetalen | Unit, integratie, acceptatie | UT-21, UT-23, IT-04, IT-05, IT-06, IT-12, IT-20, IT-21, IT-32, AT-01 |
| R4 Nooit twee bevestigde afspraken op hetzelfde slot | Integratie, unit | IT-01, IT-02, IT-03, IT-04, IT-13, UT-21, UT-22 |
| R5 Betrouwbare betaalstatus | Unit, integratie | UT-14, UT-15, UT-17, IT-20 t/m IT-28, IT-31, IT-33 |
| R6 Annuleren en terugbetalen | Unit, integratie, acceptatie | UT-10, UT-11, IT-29, IT-30, AT-03, AT-05 |
| R7 Beheeroverzicht | Unit, integratie, acceptatie | UT-12, IT-09, IT-11, IT-14, IT-30, AT-03, AT-04 |
| R8 Producten (SHOULD, fase 6) | — | Testgevallen worden toegevoegd bij PB-26 |
| R9 Verplaatsen (SHOULD, fase 6) | — | Testgevallen worden toegevoegd bij PB-27 |
| R10 Azure, reproduceerbaar | Niet-functioneel, acceptatie | NF-02, NF-03, AT-06 |
| R11 Observeerbaar en veilig | Integratie, niet-functioneel | IT-08, IT-09, IT-10, IT-14, IT-25, IT-33, NF-01, NF-04 t/m NF-07 |
| R12 Telefoon en toetsenbord | Unit, acceptatie | UT-24, AT-01, AT-02 |

Elke MUST-requirement wordt met minstens twee testvormen aangetoond. R2 wordt nu ook via de API getest (IT-13), zodat de regels niet alleen in de frontend en de domeinfunctie gelden. R4 leunt bewust op integratietests, omdat de database de regel bewaakt; de unittests controleren alleen het gedrag van de frontend. R10 en R11 kunnen grotendeels alleen in Azure worden aangetoond. R8 en R9 krijgen testgevallen zodra ze in fase 6 worden gebouwd.

### Dekking van de scenario's S1–S17

| Scenario | Testcase | Scenario | Testcase |
|---|---|---|---|
| S1 | IT-20 | S10 | UT-11, IT-29 |
| S2 | IT-05 | S11 | IT-30 |
| S3 | IT-21 | S12 | UT-03 |
| S4 | IT-03 | S13 | UT-04, IT-13 |
| S5 | IT-02 | S14 | IT-06 |
| S6 | IT-22 | S15a | IT-27 |
| S7 | UT-15, IT-23 | S15b | IT-28 |
| S8 | IT-24 | S16 | UT-06, IT-11, IT-13 |
| S9 | UT-10, IT-29 | S17 | UT-07 |

Alle scenario's uit de technische analyse hebben minstens één testgeval.

## 7. Testgegevens en bewijsvoering

- **Testgegevens:** de diensten en werktijden uit de persona, geladen via het seed-commando. Testklanten hebben verzonnen namen en e-mailadressen op het gereserveerde domein `example.com`. Er worden nooit echte persoonsgegevens gebruikt.
- **Schone toestand:** elke integratietest begint met een lege testdatabase op het laatste schema. Tests hangen niet van elkaar af en mogen in willekeurige volgorde draaien.
- **Gelijktijdigheidstest (IT-03):** de parallelle verzoeken gebruiken elk een eigen databaseverbinding en starten pas als alle verzoeken klaarstaan. De test wordt 20 keer herhaald om toevalstreffers te voorkomen. Eén mislukte herhaling is een fout, geen "flaky test".
- **Bewijs per testtype:**

| Testtype | Bewijs in het testrapport |
|---|---|
| Unit en integratie | JUnit-XML-rapport en uitvoer van pytest en Vitest; link naar de CI-run |
| Acceptatie | Schermafbeeldingen per stap (`Figuur N`) met datum |
| Niet-functioneel | Uitvoer van Terraform en de pipeline; schermafbeelding van alert, kosten en Key Vault-verwijzing |
| Review | Link naar de pull request met de review |

Een testgeval krijgt in het testrapport alleen de status "Voldaan" als dit bewijs er is.

## 8. Start- en stopcriteria

| Criterium | Inhoud |
|---|---|
| Start per backlog-item | Acceptatiecriteria van het item zijn duidelijk; de bijbehorende testgevallen staan in dit plan |
| Klaar per backlog-item | Alle bijbehorende UT- en IT-gevallen slagen lokaal en in CI. CI bestaat vanaf PB-20, dat in backlog v1.1 direct na PB-03 wordt gebouwd; voor PB-02 en PB-03 geldt alleen "lokaal" |
| Klaar fase 4 (lokale MVP) | Alle UT, IT, AT-01 t/m AT-05, RT-01 en NF-01 voldaan |
| Klaar fase 5 (Azure) | AT-06 en NF-02 t/m NF-08 voldaan |
| Fout gevonden | De fout wordt vastgelegd; eerst een test die de fout aantoont, dan de oplossing. Een falende test blokkeert het samenvoegen |

## 9. Beperkingen van de teststrategie

Niet alles kan of hoeft binnen dit project te worden getest. Dit onderscheid is belangrijk, omdat het duidelijk maakt welke kwaliteit wordt aangetoond en welke niet.

| Onderdeel | Beperking | Vervolgactie |
|---|---|---|
| Belasting | Geen loadtest; het platform is voor één artiest | Uitvoeren als het platform voor meerdere artiesten wordt ingezet |
| Echte betalingen | Alleen nep-provider en sandbox; geen echt geld | Niet nodig binnen dit leerproject |
| Mobiel en toetsenbord | Handmatig, één browser en één schermbreedte | Uitbreiden met geautomatiseerde browsertests als de flow vaak verandert |
| Schermlezers | Niet getest met een echte schermlezer | Toevoegen als vervolgstap op R12 |
| Stripe-scenario's | Niet elk foutscenario is in de sandbox op te wekken | In RT-02 per scenario vastleggen wat wel en niet kon |
| Alert-test in Azure | Het laten falen van de ready-check onderbreekt de omgeving kort | Alleen uitvoeren in `dev` en na afloop herstellen |

Deze beperkingen raken de kernfunctie niet. Ze geven aan welke onderdelen extra validatie nodig hebben voordat de oplossing breder wordt ingezet.

## 10. Conclusie testplan

Dit testplan vertaalt de requirements en scenario's naar 68 testgevallen in zes testtypen:

- 22 unittests (17 backend, 5 frontend);
- 28 integratietests (14 database en API, 14 betaalscenario's);
- 6 acceptatietests;
- 2 regressietests;
- 8 niet-functionele tests;
- 2 reviews.

Elke MUST-requirement en elk scenario S1–S17 is gedekt. De zwaarste nadruk ligt op integratietests met een echte database en de nep-provider, omdat daar de grootste risico's van het project zitten: gelijktijdigheid en onbetrouwbare betaalmeldingen.

De testgevallen worden in fase 4 per backlog-item gebouwd. De uitkomsten worden vastgelegd in het testrapport (08), met bewijs per testgeval en een lijst van wat niet is aangetoond.

## Bronnenlijst

### Interne bronnen

Eric. (2026). *Projectplan & Roadmap v1.1*. Projectdocumentatie salon-platform.
Gebruikt voor de requirements R1–R12 en de validatiestrategie.

Eric. (2026). *Technische analyse v1.0*. Projectdocumentatie salon-platform.
Gebruikt voor de scenario's S1–S17, het rekenvoorbeeld in §5.2 en de tijdzoneregel (U4).

Eric. (2026). *Technisch ontwerp v1.1*. Projectdocumentatie salon-platform.
Gebruikt voor de testniveaus per laag, de endpoints, de statusovergangen, de blokkaderegel (§7), de betalingsstatus (§10) en de uitkomst van spike 01.

Eric. (2026). *Product backlog v1.1*. Projectdocumentatie salon-platform.
Gebruikt om elk testgeval aan een backlog-item en acceptatiecriterium te koppelen.

### Externe bronnen

De gebruikte hulpmiddelen (pytest, Vitest, React Testing Library, Terraform) worden in het realisatiedocument met versie en officiële documentatie vermeld. [BRON TOEVOEGEN: officiële documentatie van pytest en Vitest, bij de realisatie in fase 4]
