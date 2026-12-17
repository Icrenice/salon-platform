# Persona-briefing — fictieve opdrachtgever

Versie 1.1 · 17 december 2026 · Fase: Define · Status: **goedgekeurd door Eric**. v1.0 op 15 december 2026; v1.1 (change request CR1, BR13) op 17 december 2026. Wijzigingen alleen via change request (§9).

> Alles in dit document is verzonnen. Elke gelijkenis met een bestaand bedrijf of persoon is niet bedoeld. Gebruik geen gegevens, prijzen, foto's of teksten van echte ondernemers.

## Waarom een persona?

Dit is een leerproject zonder echte klant. Om toch te oefenen zoals een Forward Deployed Engineer (FDE) werkt, speelt Eric zowel de opdrachtgever als de engineer. Deze briefing legt de wensen en bedrijfsregels **vóór het bouwen** vast. Spelregel: Eric wijzigt een regel niet omdat die technisch lastig is; een wijziging gaat via een change request (§8) met reden en datum.

## 1. Wie is de opdrachtgever?

| Kenmerk | Invulling |
|---|---|
| Naam persona | **Noa** (fictief) |
| Bedrijf | **Studio Noa** (werknaam, nog te bevestigen door Eric) |
| Wat | Zelfstandige haar- en make-upartiest; verkoopt daarnaast haarproducten (extensions, closures) |
| Grootte | Eén persoon, één werkplek, werkt op afspraak |
| Klanten | Particulieren (B2C), vooral via Instagram |
| Digitale vaardigheid | Gemiddeld: gebruikt telefoon, Instagram en een agenda-app; wil geen technisch beheer |

## 2. Huidige werkwijze (as-is)

1. Klant stuurt een DM met gewenste dienst, datum en tijd.
2. Noa checkt haar agenda en stuurt beschikbare alternatieven.
3. Na overeenstemming vraagt ze een aanbetaling via een betaalverzoek uit haar bank-app.
4. Ze controleert handmatig of er betaald is en zet de afspraak dan in haar agenda.
5. Productbestellingen lopen ook via DM; betaling via betaalverzoek, ophalen bij de afspraak.

**Pijnpunten (zoals Noa ze benoemt):**

- Gemiddeld 6–10 berichten per afspraak.
- Klanten die niet betalen, maar wel een tijdstip "claimen".
- No-shows zonder aanbetaling.
- Overzicht kwijt over wie wat besteld en betaald heeft.

## 3. Wat wil Noa? (doelen)

1. Klanten boeken **zelf** een vrij tijdstip en betalen direct een aanbetaling; daarna is de afspraak definitief.
2. Klanten kunnen haarproducten bekijken en **bestellen en betalen** (ophalen bij een afspraak of in de studio).
3. Noa ziet in één overzicht alle afspraken en bestellingen met betaalstatus.

**Succesmaat (door Noa gekozen):** minder dan 2 berichten per afspraak, en geen bevestigde afspraak zonder betaalde aanbetaling.

## 4. Diensten (fictief)

| Dienst | Duur | Prijs |
|---|---|---|
| Wash & style | 45 min | EUR 45 |
| Knotless braids (medium) | 240 min | EUR 160 |
| Sew-in weave | 180 min | EUR 140 |
| Wig install | 90 min | EUR 85 |
| Evening make-up | 60 min | EUR 60 |
| Bridal make-up (proefsessie apart) | 90 min | EUR 150 |

## 5. Bedrijfsregels voor boeken

| ID | Regel |
|---|---|
| BR1 | Werktijden: dinsdag t/m zaterdag 10:00–18:00. Maandag en zondag gesloten. |
| BR2 | Na elke afspraak 15 minuten buffer (opruimen). |
| BR3 | Boeken kan minimaal 24 uur en maximaal 8 weken vooruit. |
| BR4 | Tijdsloten starten op hele en halve uren. Een afspraak moet vóór 18:00 eindigen (exclusief buffer). |
| BR5 | Aanbetaling: vast **EUR 25** per afspraak, ongeacht het aantal diensten. Wordt van het totaal afgetrokken; rest betaalt de klant in de studio. |
| BR6 | Diensten van EUR 25 of minder worden volledig vooraf betaald. (Momenteel geen zulke diensten; regel bestaat voor later.) |
| BR7 | Een tijdslot wordt **15 minuten** vastgehouden tijdens het betalen. Niet betaald binnen 15 minuten: slot komt vrij, afspraak vervalt. |
| BR8 | Een afspraak is pas **bevestigd** na een geslaagde betaling. Nooit eerder "bevestigd" tonen. |
| BR9 | Annuleren door klant > 48 uur vooraf: aanbetaling volledig terug. ≤ 48 uur of no-show: aanbetaling vervalt. |
| BR10 | Verplaatsen: één keer kosteloos tot 48 uur vooraf; de aanbetaling gaat mee. |
| BR11 | Annuleren door Noa: aanbetaling altijd volledig terug. |
| BR12 | Twee klanten kunnen nooit hetzelfde tijdslot bevestigd krijgen. |
| BR13 | Noa kan periodes blokkeren (vakantie, ziekte, privé). In een geblokkeerde periode zijn geen tijdsloten boekbaar. Bestaande afspraken in die periode blijven staan; die annuleert Noa zelf (BR11). *(CR1, 17-12-2026)* |

## 6. Bedrijfsregels voor producten

| ID | Regel |
|---|---|
| PR1 | Producten hebben varianten per lengte (inch) met eigen prijs en voorraad. |
| PR2 | Bestellen = volledig vooraf betalen; ophalen in de studio. Geen verzending in versie 1. |
| PR3 | Voorraad wordt gereserveerd tijdens het betalen (15 minuten, zelfde mechanisme als BR7). |
| PR4 | Uitverkochte varianten zijn zichtbaar maar niet bestelbaar. |

## 7. Informatie die Noa nodig heeft

- Bij boeken: naam, e-mail, telefoonnummer, gekozen dienst(en), optionele opmerking (bijv. haarlengte, allergieën). Niet meer.
- Bij bestellen: naam, e-mail, telefoonnummer.
- Bewaartermijn klantgegevens: tot 12 maanden na de laatste afspraak of bestelling (fictief beleid; juridisch niet getoetst).

## 8. Bestaande systemen en data (integratieoefening)

- **Agenda:** Noa gebruikt een agenda-app; ze wil haar afspraken daar ook zien (later: ICS-feed, niet in de MVP).
- **Oude afspraken:** een rommelig CSV-export uit een spreadsheet (verschillende datumnotaties, lege velden, dubbele regels). Gebruikt voor een importoefening in een latere fase.

## 9. Hoe deze briefing verandert

Change request = korte notitie in het bevindingenrecord: datum, welke regel, waarom, gevolgen voor scope. De persona-versie gaat dan omhoog.

| CR | Datum | Wijziging | Reden | Gevolg voor scope |
|---|---|---|---|---|
| CR1 | 17-12-2026 | BR13 toegevoegd: periodes blokkeren | Technische analyse (V3): zonder blokkade kan Noa geen vakantie of ziekte verwerken | Closure-entiteit en blokkeerfunctie in beheeroverzicht (onder R7); geen nieuwe requirement |

## Bron

Afgeleid van de structuur van een eerder, gestopt klanttraject (privéarchief). Alle inhoud is opnieuw verzonnen; er is niets overgenomen behalve het type vragen.
