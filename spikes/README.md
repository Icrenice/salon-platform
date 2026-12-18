# Spikes

Kleine proefopzetten die een ontwerpkeuze bewijzen of weerleggen vóór de realisatie. Een spike is wegwerpcode: de uitkomst gaat naar het technisch ontwerp en het bevindingenrecord, de code niet naar productie.

## Spike 01 — exclusion constraint tegen dubbele boekingen

Bestand: [01-exclusion-constraint.sql](01-exclusion-constraint.sql). Toetst hypotheses H1–H4 uit het technisch ontwerp (§5).

**Voorwaarde:** Docker Desktop draait.

Uitvoeren vanuit de projectmap (PowerShell):

```powershell
docker run --rm -d --name spike-pg -e POSTGRES_PASSWORD=spike -p 127.0.0.1:55432:5432 postgres:16
```

Wacht ongeveer 5 seconden tot de database klaar is, dan:

```powershell
Get-Content -Raw spikes/01-exclusion-constraint.sql | docker exec -i spike-pg psql -U postgres
```

Opruimen:

```powershell
docker stop spike-pg
```

**Verwachte uitvoer:** `PASS T1` t/m `PASS T7` en tot slot `KLAAR`. Een regel met `FAIL` of een afgebroken run betekent dat een hypothese niet klopt; noteer de uitvoer in het bevindingenrecord.

**Uitkomst (18-12-2026, PostgreSQL 16.15):** PASS T1–T7, `KLAAR`, exit 0. H1–H4 bevestigd. Een extra controle laat zien dat een constraint met `artist_id WITH =` zonder `btree_gist` faalt (`data type integer has no default operator class for access method "gist"`) en met `btree_gist` werkt. Bewijsstatus: VERIFIED (lokaal).

**Wat dit niet bewijst:** gelijktijdigheid onder echte parallelle verbindingen (volgt als geautomatiseerde test in fase 4) en het gedrag op Azure PostgreSQL Flexible Server (fase 5).
