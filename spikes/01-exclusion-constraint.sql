-- Spike 01: PostgreSQL exclusion constraint tegen dubbele boekingen (BR12, R4)
-- Doel: aantonen dat de database zelf overlappende actieve afspraken weigert.
-- Hypothese H1: voor één agenda (alleen een tijdsbereik) is btree_gist NIET nodig.
-- Hypothese H2: alleen HELD en CONFIRMED tellen mee; EXPIRED/geannuleerd niet.
-- Hypothese H3: aansluitende blokken ('[)') zijn toegestaan.
-- Hypothese H4: EXPIRED -> CONFIRMED (besluit V1) wordt geweigerd als het slot bezet is.
-- Uitvoeren: zie spikes/README.md. Draait in een wegwerpcontainer; raakt geen projectdata.

\set ON_ERROR_STOP on
BEGIN;

CREATE TABLE appointment (
    id            integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    status        text        NOT NULL CHECK (status IN ('HELD','CONFIRMED','EXPIRED','CANCELLED_REFUNDED','CANCELLED_FORFEITED','CANCELLED_BY_ARTIST','NO_SHOW','COMPLETED')),
    starts_at     timestamptz NOT NULL,
    blocked_until timestamptz NOT NULL,  -- eind + 15 min buffer (BR2)
    CHECK (blocked_until > starts_at),
    CONSTRAINT appointment_no_overlap
        EXCLUDE USING gist (tstzrange(starts_at, blocked_until, '[)') WITH &&)
        WHERE (status IN ('HELD','CONFIRMED'))
);

-- Hulpfunctie: verwacht dat een statement de exclusion constraint schendt.
CREATE FUNCTION expect_overlap_violation(sql text, label text) RETURNS void AS $$
BEGIN
    EXECUTE sql;
    RAISE EXCEPTION 'FAIL %: statement werd geaccepteerd, verwacht exclusion_violation', label;
EXCEPTION WHEN exclusion_violation THEN
    RAISE NOTICE 'PASS %: geweigerd door appointment_no_overlap', label;
END;
$$ LANGUAGE plpgsql;

-- T1: basisafspraak 10:00-11:00 + buffer tot 11:15 (CONFIRMED)
INSERT INTO appointment (status, starts_at, blocked_until)
VALUES ('CONFIRMED', '2027-01-12 10:00+01', '2027-01-12 11:15+01');
\echo 'PASS T1: basisafspraak opgeslagen'

-- T2 (H2/BR12): overlappende HELD-reservering 11:00-12:15 moet worden geweigerd
SELECT expect_overlap_violation(
    $q$INSERT INTO appointment (status, starts_at, blocked_until)
       VALUES ('HELD', '2027-01-12 11:00+01', '2027-01-12 12:15+01')$q$, 'T2');

-- T3 (H3): aansluitend blok vanaf 11:15 is toegestaan
INSERT INTO appointment (status, starts_at, blocked_until)
VALUES ('HELD', '2027-01-12 11:15+01', '2027-01-12 12:30+01');
\echo 'PASS T3: aansluitend blok toegestaan'

-- T4 (H2): overlappende EXPIRED-afspraak telt niet mee
INSERT INTO appointment (status, starts_at, blocked_until)
VALUES ('EXPIRED', '2027-01-12 10:30+01', '2027-01-12 11:45+01');
\echo 'PASS T4: EXPIRED overlap toegestaan (telt niet mee)'

-- T5 (H4/V1): EXPIRED -> CONFIRMED op bezet slot moet worden geweigerd
SELECT expect_overlap_violation(
    $q$UPDATE appointment SET status = 'CONFIRMED'
       WHERE status = 'EXPIRED' AND starts_at = '2027-01-12 10:30+01'$q$, 'T5');

-- T6 (H4/V1): EXPIRED -> CONFIRMED op vrij slot is toegestaan
INSERT INTO appointment (status, starts_at, blocked_until)
VALUES ('EXPIRED', '2027-01-12 14:00+01', '2027-01-12 15:15+01');
UPDATE appointment SET status = 'CONFIRMED' WHERE starts_at = '2027-01-12 14:00+01';
\echo 'PASS T6: late betaling op vrij slot bevestigd'

-- T7 (H1): btree_gist is niet geïnstalleerd en toch werkt de constraint
SELECT CASE WHEN EXISTS (SELECT 1 FROM pg_extension WHERE extname = 'btree_gist')
            THEN 'INFO T7: btree_gist WEL aanwezig; H1 niet aangetoond'
            ELSE 'PASS T7: constraint werkt zonder btree_gist' END AS t7;

ROLLBACK;  -- niets blijft achter
\echo 'KLAAR: alle stappen doorlopen; transactie teruggedraaid'
