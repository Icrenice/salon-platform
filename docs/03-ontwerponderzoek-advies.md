# Ontwerponderzoek & advies

Versie 1.0 · 17 december 2026 · Fase 2 · Status: **goedgekeurd door Eric op 17 december 2026**; adviezen A1–A8 zijn besluiten (§7). De controles onder "Nog te controleren" blijven open tot fase 5 en 6.

Dit document combineert de **provideranalyse** (betaalproviders) met het **ontwerpadvies** voor Azure en infrastructure as code, net als de afzonderlijke documenten "Provider analyse" en "Ontwerponderzoek & Advies" uit het afstudeerproject.

## 1. Onderzoeksvragen

| # | Vraag | Waarom nodig |
|---|---|---|
| OV1 | Hoe moet de nep-betaalprovider werken zodat hij later één-op-één vervangbaar is door een echte provider? | Fase 4 bouwt erop; besluit "C nu, B later" |
| OV2 | Welke echte provider (Stripe of Mollie) past het best voor fase 6, en kan dat zonder KvK? | Beperking: fictief bedrijf, geen echte betalingen |
| OV3 | Welke Azure-diensten hosten frontend, backend en database, en wat kost dat? | Leerdoel L3/L5, risico "Azure-kosten" |
| OV4 | Bicep of Terraform? | Leerdoel L3, requirement R10 |
| OV5 | Hoe rolt de pipeline uit naar Azure zonder wachtwoorden in GitHub? | Leerdoel L4, risico "secrets in Git" |

## 2. Methode en betrouwbaarheid

- Deskresearch op 17 december 2026 in officiële documentatie (Microsoft Learn, Azure-prijspagina's, Stripe, Mollie, GitHub) en waar nodig tweede bronnen. Zie §8.
- **Niet uitgevoerd:** geen account aangemaakt, geen resource gestart, geen testbetaling. Alle bevindingen zijn dus documentatie, geen praktijkbewijs.
- **Prijzen:** veel Azure-prijspagina's tonen bedragen pas na regiokeuze; waar geen bedrag bevestigd is, staat "te controleren". Controleer alle bedragen in de Azure-prijscalculator vóór het aanmaken van resources.

## 3. Deel A — Betaalproviders (OV1, OV2)

### 3.1 Criteria

Afgeleid uit de technische analyse (§7) en de projectbeperkingen:

1. Werkt zonder echt geld en zonder geactiveerd bedrijf.
2. Duidelijk webhookmodel dat te beveiligen is.
3. Ondersteunt de scenario's uit de technische analyse: dubbel, gemist, vertraagd, verkeerde volgorde.
4. Ondersteunt iDEAL (realistisch voor een Nederlandse persona).
5. Leerwaarde en arbeidsmarktwaarde voor FDE.

### 3.2 Twee webhookmodellen

| | **Stripe** | **Mollie (klassieke webhooks)** |
|---|---|---|
| Wat zit in de webhook? | Het volledige event, met een handtekening (`Stripe-Signature`) | Alleen het ID van de betaling; geen status |
| Wat doet de ontvanger? | Handtekening controleren op de **ruwe** request-body; event verwerken | De actuele status ophalen via de API en verwerken als die veranderd is |
| Vervalste webhook | Geweigerd door handtekeningcontrole | Onschadelijk: de status komt altijd van de API zelf |
| Volgorde | Niet gegarandeerd; advies: bij twijfel actuele status opvragen | Niet relevant: je haalt altijd de laatste status op |
| Retries | Tot ongeveer 3 dagen met exponentiële backoff (live mode, volgens tweede bronnen) | Ja (aantal niet onderzocht) |
| Nieuwere variant | — | "Next-gen webhooks" met type, entityId en handtekening; documentatie over de handtekening is nog onduidelijk |

**Bevinding:** beide modellen worden robuust met hetzelfde patroon: **"melding ontvangen → actuele status bij de provider opvragen → alleen-vooruit verwerken"**. Dat patroon dekt dubbele, vervalste en ongeordende events in één keer af, en sluit aan op de herstelroute voor gemiste webhooks (technische analyse §7.2).

### 3.3 Testomgevingen en KvK

| | Stripe | Mollie |
|---|---|---|
| Testomgeving | Sandboxes (max. 5) en de oudere test mode; geen echte geldstromen | Testmodus met test-API-sleutel; betaalmethoden direct actief in testmodus |
| Activatie nodig voor live | Ja, bedrijfsverificatie | Ja, bedrijfsprofiel en verificatie |
| Werkt testen zonder bedrijfsverificatie? | Waarschijnlijk wel; **niet expliciet bevestigd** voor Nederland | Waarschijnlijk wel (alleen account en e-mail); **niet expliciet bevestigd** in officiële docs |
| iDEAL | Ja, met NL-testkaarten en 3D Secure | Ja (Nederlandse aanbieder) |

**Conclusie:** voor beide geldt dat testen zonder KvK hoogstwaarschijnlijk kan. Dit moet in de praktijk bevestigd worden bij het aanmaken van het testaccount in fase 6. Het project blijft werken als dat niet lukt, dankzij de nep-provider.

### 3.4 Ontwerp nep-provider (OV1)

De nep-provider is een **apart proces** (eigen container), zodat hij zich gedraagt als een externe dienst en niet als functie binnen de backend.

| Onderdeel | Gedrag |
|---|---|
| `POST /payments` | Maakt een betaling (PENDING) aan; geeft betaal-URL en extern ID; respecteert een idempotentiesleutel |
| Betaalpagina | Eenvoudige pagina met knoppen: *Betalen*, *Mislukt*, *Annuleren* |
| `GET /payments/{id}` | Geeft de actuele status: de "bron van waarheid" |
| `POST /payments/{id}/refunds` | Terugbetaling, idempotent |
| Webhook naar backend | Ondertekend, met **dun** event (alleen ID en type); backend haalt de status op (patroon §3.2) |
| Scenariomodus | Instelbaar per betaling: webhook dubbel, vertraagd, in verkeerde volgorde of helemaal niet versturen |

Door de nep-provider zowel te laten ondertekenen als een dun event te laten sturen, test de backend beide beveiligingslagen. Het mapt op Stripe (handtekening) én op Mollie (dun event + ophalen).

### 3.5 Advies betaalprovider

| Optie | Voor | Tegen |
|---|---|---|
| **Stripe** | Grootste arbeidsmarktwaarde internationaal; uitgebreide documentatie; sandboxes; officiële CLI om webhooks lokaal door te sturen | Volledige events vragen strikte handtekeningcontrole op ruwe body |
| Mollie | Nederlands, iDEAL-native; dun webhookmodel is eenvoudig veilig | Kleiner internationaal; next-gen webhooks nog onduidelijk gedocumenteerd |

**Advies:** nep-provider in fase 4 volgens §3.4; **Stripe** als eerste echte adapter in fase 6. Mollie optioneel als tweede adapter, als extra validatie van de abstractielaag (zoals de tweede ticketprovider in het afstudeerproject).

## 4. Deel B — Azure-diensten (OV3)

### 4.1 Vergelijking per onderdeel

| Onderdeel | Opties | Advies | Reden |
|---|---|---|---|
| **Frontend** (React, statisch) | Static Web Apps Free; Blob Storage static website; Container Apps | **Static Web Apps Free** | Gratis (100 GB bandbreedte/maand, 2 eigen domeinen); bouwt rechtstreeks uit GitHub; geen SLA, acceptabel voor een leerproject |
| **Backend** (FastAPI-container) | Container Apps (Consumption); App Service; AKS | **Container Apps, Consumption** | Draait de Docker-container die we lokaal al gebruiken; schaalt naar nul; maandelijks gratis tegoed (180.000 vCPU-seconden, 360.000 GiB-seconden, 2 miljoen requests per abonnement). AKS is te zwaar voor één API |
| **Nep-provider** | Container Apps (tweede app) | **Container Apps** | Zelfde omgeving; valt binnen hetzelfde gratis tegoed |
| **Opruimtaak verlopen reserveringen** | Container Apps Job; achtergrondtaak in de API | **Container Apps Job** (cron, elke minuut) | Scheidt de opruimtaak van de API; leerwaarde. *Kosten bij elke minuut draaien nog te controleren* |
| **Database** | PostgreSQL Flexible Server; Cosmos DB for PostgreSQL; zelf in container | **PostgreSQL Flexible Server, Burstable B1MS** | 12 maanden gratis tot 750 uur en 32 GB per maand; `btree_gist` ondersteund (moet worden toegestaan in parameter `azure.extensions`) — nodig voor de exclusion constraint |
| **Container-images** | Azure Container Registry Basic; GitHub Container Registry | **Te kiezen**, zie §4.3 | ACR Basic ≈ USD 0,167/dag (≈ USD 5/maand); GHCR mogelijk gratis binnen GitHub-limieten (niet onderzocht) |
| **Secrets** | Key Vault; Container Apps-secrets | **Key Vault** | Centraal, met toegang via managed identity; leerwaarde. Kosten per operatie niet gevonden, naar verwachting enkele centen |
| **Logging en monitoring** | Log Analytics + Application Insights | **Log Analytics + Application Insights** | Eerste 5 GB per maand per factuuraccount gratis; queries gratis |

### 4.2 Kosten

**Gratis account (nieuwe klant):** USD 200 tegoed, geldig 30 dagen; daarnaast 12 maanden gratis diensten en altijd-gratis diensten. Eén gratis account per nieuwe klant.

| Onderdeel | Maand 1–12 (verwacht) | Na 12 maanden |
|---|---|---|
| PostgreSQL B1MS + 32 GB | EUR 0 binnen 750 uur en 32 GB | **Betaald, bedrag te controleren**: grootste kostenpost |
| Container Apps (API, nep-provider, job) | EUR 0 binnen het gratis tegoed (bij schalen naar nul) | Idem |
| Static Web Apps Free | EUR 0 | EUR 0 |
| Container Registry | ACR ≈ USD 5/maand, of EUR 0 met GHCR | Idem |
| Key Vault | Enkele centen (te controleren) | Idem |
| Log Analytics | EUR 0 tot 5 GB/maand | Idem |

**Verwachting:** EUR 0–5 per maand in het eerste jaar, mits binnen de limieten. Er is geen bedrag geclaimd zonder bron; deze schatting moet in de prijscalculator worden bevestigd.

### 4.3 Kostenvallen (gevonden in de bronnen)

| Val | Maatregel |
|---|---|
| Opslag van PostgreSQL groeit automatisch boven 32 GB; het gratis tegoed telt **ingerichte** opslag, niet gebruikte | Automatisch groeien uitzetten; 32 GB vastzetten in IaC |
| Twee PostgreSQL-servers tellen samen voor de gratis limiet | Precies één server; tests lokaal |
| Een gestopte PostgreSQL-server **start na 7 dagen automatisch** weer | Niet vertrouwen op "stoppen"; omgeving afbreken via IaC als die lang niet nodig is, of een geplande stoptaak |
| B1MS soms niet beschikbaar in bepaalde regio's | Regio in West- of Noord-Europa kiezen en vooraf testen |
| Container Apps met minimaal één replica draait altijd | `minReplicas = 0` in IaC |
| Na 12 maanden lopen diensten door tegen betaald tarief | Budgetalarm vanaf dag één; einddatum gratis periode noteren |

## 5. Deel C — Infrastructure as code (OV4)

| | **Bicep** | **Terraform** |
|---|---|---|
| Cloud | Alleen Azure | Meerdere clouds |
| State | Geen state-bestand; Azure is de bron van waarheid | State-bestand nodig; moet veilig opgeslagen en vergrendeld worden (bijv. Azure Storage) |
| Voorvertoning | `az deployment group what-if` | `terraform plan` |
| Nieuwe Azure-functies | Direct beschikbaar | Kan dagen tot weken achterlopen (bron: één communitybron) |
| Wijzigingen buiten IaC om | Azure ziet de echte staat | Importeren in state nodig |
| Arbeidsmarktwaarde FDE | Goed voor Azure-specifieke rollen | Breder: FDE's werken in de cloud van de klant |

**Advies: Terraform**, met remote state in een Azure Storage-account.

- **Waarom:** een FDE werkt in de omgeving van de klant, en dat is niet altijd Azure. Terraform is daarom breder toepasbaar. Het beheren van state (opslag, vergrendeling) is zelf ook een vaardigheid die in productie telt.
- **Nadeel:** extra complexiteit (state-bestand, één opslagaccount voor de state). Bicep is eenvoudiger als het project alleen om Azure zou draaien.
- **Alternatief:** Bicep. Redelijke keuze als Eric zich volledig op Azure-rollen richt.

## 6. Deel D — Uitrollen zonder wachtwoorden (OV5)

**Advies:** GitHub Actions met **OpenID Connect (OIDC)**.

- GitHub krijgt geen Azure-wachtwoord; er wordt per run een kortlevend token uitgewisseld via een Microsoft Entra-applicatie met *federated credentials*.
- In GitHub staan alleen ID's (client-, tenant- en abonnements-ID), geen geheimen.
- Vertrouwen beperken tot deze repository en de `main`-branch of een GitHub-environment met goedkeuring.
- Let op: voor repositories die na 15 juli 2026 zijn aangemaakt, gebruikt GitHub een nieuw standaardformaat voor de OIDC-subject claim (met eigenaar- en repository-ID). De federated credential moet daarop aansluiten.

## 7. Besluiten (goedgekeurd door Eric op 17 december 2026)

| # | Onderwerp | Besluit | Afgewezen alternatief |
|---|---|---|---|
| A1 | Nep-provider | Aparte container; dun ondertekend event + status ophalen; scenariomodus | Nep-functie binnen de backend (minder realistisch) |
| A2 | Echte provider (fase 6) | Stripe; Mollie optioneel als tweede adapter | Alleen Mollie |
| A3 | Hosting | Static Web Apps (frontend), Container Apps (API, nep-provider, opruimjob), PostgreSQL Flexible B1MS | App Service voor de API |
| A4 | Registry | GitHub Container Registry als gratis blijkt; anders ACR Basic (definitieve keuze na controle in fase 5) | Altijd ACR |
| A5 | Secrets en monitoring | Key Vault met managed identity; Log Analytics + Application Insights | Container Apps-secrets |
| A6 | IaC | Terraform met remote state in Azure Storage | Bicep |
| A7 | CI/CD | GitHub Actions met OIDC | Service principal met geheim (afgeraden) |
| A8 | Kostenbeheersing | Budgetalarm bij EUR 5; opslag vast op 32 GB; `minReplicas = 0`; afbreken bij lang niet-gebruik | — |

### Nog te controleren vóór fase 5 (niet nu)

1. Werkelijke prijzen in de Azure-prijscalculator (regio West-Europa), met name PostgreSQL na 12 maanden en de Container Apps Job.
2. Of GitHub Container Registry voor een privépakket gratis blijft binnen de limieten.
3. Of de 12 maanden ingaan bij aanmelding of bij de eerste resource.
4. Bij aanmaken testaccount (fase 6): bevestigen dat Stripe-sandbox werkt zonder bedrijfsverificatie.

Een Azure-account aanmaken is een **aparte stap die Eric zelf uitvoert**, met eigen betaalgegevens en na dit besluit.

## 8. Bronnen (geraadpleegd 17 december 2026)

**Betaalproviders**
- Stripe — Testing use cases: https://docs.stripe.com/test-mode
- Stripe — Testing (testkaarten, 3D Secure): https://docs.stripe.com/testing
- Stripe — Set up your account (activatie): https://docs.stripe.com/payments/account/activate
- Stripe — Manage webhook endpoints: https://docs.stripe.com/events/manage-webhook-endpoints
- Hookdeck — Stripe webhooks: duplicates, ordering, retries (tweede bron): https://hookdeck.com/webhooks/stripe/guide-duplicates-ordering-retries-timeouts
- Mollie — Testing: https://docs.mollie.com/docs/testing
- Mollie — Go-live checklist: https://docs.mollie.com/docs/go-live-checklist
- Mollie — Webhooks: https://docs.mollie.com/docs/webhooks
- Mollie — Next-gen webhooks: https://docs.mollie.com/reference/webhooks-new.md
- Hookdeck — Guide to Mollie webhooks (tweede bron): https://hookdeck.com/webhooks/platforms/guide-to-mollie-webhooks-features-and-best-practices.md

**Azure**
- Azure free account: https://azure.microsoft.com/pricing/purchase-options/azure-account
- Azure Database for PostgreSQL (gratis tegoed): https://azure.microsoft.com/en-us/products/postgresql
- Microsoft Q&A — PostgreSQL Flexible Server free tier (opslaglimieten): https://learn.microsoft.com/en-us/answers/questions/6087708/azure-postgresql-flexible-server-free-tier-standar
- PostgreSQL Flexible Server — extensies per versie: https://learn.microsoft.com/azure/postgresql/extensions/concepts-extensions-versions
- PostgreSQL Flexible Server — stoppen/starten (7 dagen): https://learn.microsoft.com/en-us/azure/postgresql/flexible-server/how-to-stop-start-server-cli
- Container Apps — billing: https://learn.microsoft.com/en-us/azure/container-apps/billing
- Container Apps — pricing: https://azure.microsoft.com/pricing/details/container-apps/
- Static Web Apps — quotas: https://learn.microsoft.com/azure/static-web-apps/quotas
- Container Registry — service tiers: https://learn.microsoft.com/azure/container-registry/container-registry-skus
- Azure Monitor / Application Insights pricing: https://azure.microsoft.com/pricing/details/application-insights/

**IaC en CI/CD**
- Microsoft Learn — Comparing Terraform and Bicep: https://learn.microsoft.com/azure/developer/terraform/comparing-terraform-and-bicep
- Microsoft Learn — Azure Resource Manager and Terraform state: https://learn.microsoft.com/en-us/training/modules/terraform-introduction-to-infrastructure-as-code/3-azure-resource-manager-terraform-state
- GitHub Docs — OIDC in Azure: https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-azure
