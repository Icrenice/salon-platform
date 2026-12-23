# Product backlog

Studio Noa (working name) — booking and sales platform
Author: Eric
Version: 1.1
Date: 18-12-2026
Status: v1.0 and v1.1 approved by Eric on 18-12-2026; v1.1 moves PB-20 forward after the test plan review

## 1. Introduction

This backlog breaks the [technical design](04-technisch-ontwerp.md) down into items that can be built, tested and accepted one at a time. Each item traces back to a requirement (R1–R12), a business rule (BR1–BR13) or a decision (V1–V5, A1–A8) from the earlier documents. The test plan (07) links test cases to the same item IDs.

The backlog is written in English, following the user-story convention of the project's documentation method. The other project documents are in Dutch.

## 2. How to read this backlog

- **ID:** `PB-nn`. Items stay numbered even when they are reordered.
- **Priority (MoSCoW):** Must / Should / Could, aligned with the MUST and SHOULD labels in the project plan.
- **Size:** S (≤ half a day), M (1–2 days), L (3–5 days). These are rough estimates for planning order, not commitments.
- **Phase:** the project-plan phase in which the item is built.
- **Definition of done** (applies to every item, per AGENTS.md §9): acceptance criteria met; relevant tests pass; change reviewed; decisions recorded in the findings record; remaining risks named.

## 3. Overview

The overview lists every item in build order. Items in phase 4 together form the local MVP (release 1). IDs keep their number when an item moves: PB-20 is built right after PB-03 (version 1.1), so every later change is tested automatically on each pull request.

| ID | Title | Epic | Priority | Size | Phase | Traces to |
|---|---|---|---|---|---|---|
| PB-01 | Verify the exclusion constraint (spike 01) — done 18-12-2026 | Foundation | Must | S | 3 | R4, H1–H4 |
| PB-02 | Set up the backend skeleton with layered structure | Foundation | Must | M | 4 | OD2, OD3 |
| PB-03 | Run the full stack locally with Docker Compose | Foundation | Must | M | 4 | OD5, R11 |
| PB-20 | Run tests and checks on every pull request | CI/CD | Must | M | 4 | L4 |
| PB-04 | Create the database schema with migrations | Data | Must | M | 4 | §5, R4 |
| PB-05 | Show active services | Booking | Must | S | 4 | R1 |
| PB-06 | Calculate available time slots | Booking | Must | L | 4 | R2, BR1–BR4, BR13 |
| PB-07 | Reserve a time slot | Booking | Must | L | 4 | R3, R4, BR7 |
| PB-08 | Build the fake payment provider | Payments | Must | L | 4 | A1, R5 |
| PB-09 | Start a deposit payment for a reservation | Payments | Must | M | 4 | R3, BR5 |
| PB-10 | Process payment webhooks reliably | Payments | Must | L | 4 | R5, BR8, OD4 |
| PB-11 | Handle late payments | Payments | Must | M | 4 | V1 |
| PB-12 | Run the maintenance job | Payments | Must | M | 4 | BR7, §10 |
| PB-13 | Show the appointment status page | Booking | Must | M | 4 | R3, V5 |
| PB-14 | Cancel an appointment as a customer | Booking | Must | M | 4 | R6, BR9 |
| PB-15 | Log in to the admin area | Admin | Must | M | 4 | R7, §11 |
| PB-16 | Manage appointments as the artist | Admin | Must | M | 4 | R7, BR11, V4 |
| PB-17 | Block periods in the calendar | Admin | Must | M | 4 | R7, BR13 |
| PB-18 | Build the booking flow in the frontend | Frontend | Must | L | 4 | R1–R3, R12 |
| PB-19 | Add structured logging and health checks | Operations | Must | S | 4 | R11 |
| PB-21 | Provision Azure infrastructure with Terraform | Cloud | Must | L | 5 | R10, A3, A6, A8 |
| PB-22 | Deploy from GitHub Actions with OIDC | Cloud | Must | L | 5 | R10, A7 |
| PB-23 | Store secrets in Key Vault | Cloud | Must | M | 5 | R11, A5 |
| PB-24 | Monitor the platform in Azure | Cloud | Must | M | 5 | R11, A5 |
| PB-25 | Add a Stripe adapter in test mode | Extension | Should | L | 6 | A2, L2 |
| PB-26 | Sell products with full prepayment | Extension | Should | L | 6 | R8, PR1–PR4 |
| PB-27 | Reschedule an appointment once | Extension | Should | M | 6 | R9, BR10 |
| PB-28 | Send confirmation e-mails | Extension | Could | M | 6 | V5 |
| PB-29 | Import old appointments from CSV | Extension | Could | M | 6 | Persona §8 |
| PB-30 | Delete customer data after the retention period | Extension | Could | S | 6 | Persona §7 |

Phase 4 contains 19 Must items: the full local MVP, including CI. Cloud work starts only after these, which keeps one main task active at a time (project plan, risk "scope grows").

## 4. Items

### Epic: Foundation

**PB-01 — Verify the exclusion constraint (spike 01)**
Labels: Database & data model, Spike

As a developer
I want to prove that PostgreSQL rejects overlapping active appointments
so that I can rely on the database for BR12 before building on it

Acceptance criteria
- `spikes/01-exclusion-constraint.sql` runs in a disposable PostgreSQL 16 container and prints PASS for T1–T7;
- the outcome of H1–H4 is recorded in the findings record and in §5 of the technical design;
- if any hypothesis fails, the design is updated before PB-04 starts.

**PB-02 — Set up the backend skeleton with layered structure**
Labels: Backend, Architecture

As a developer
I want the `api`, `application`, `domain` and `infrastructure` packages with a `Clock` and settings object
so that business rules can be tested without a database, a network or the real time

Acceptance criteria
- the domain package imports nothing from FastAPI or SQLAlchemy (checked by a test or lint rule);
- settings from the technical design §6 exist in one place, each with its business-rule reference;
- a fixed `Clock` can be injected in tests;
- dependencies are pinned to current versions and listed in one file.

**PB-03 — Run the full stack locally with Docker Compose**
Labels: DevOps

As a developer
I want one command to start the database, API, fake provider and maintenance job
so that I can develop and test the whole chain on my machine

Acceptance criteria
- `docker compose up` starts all services; the database is bound only to `127.0.0.1`;
- configuration comes from `.env`, with a committed `.env.example` that contains no real secrets;
- a separate test profile starts an empty test database.

### Epic: Data

**PB-04 — Create the database schema with migrations**
Labels: Database & data model

As a developer
I want all tables from the technical design created through Alembic migrations
so that the schema is reproducible locally and in Azure

Acceptance criteria
- all tables, unique keys and check constraints from technical design §5 exist;
- the exclusion constraint `appointment_no_overlap` exists;
- integration tests against real PostgreSQL show that overlapping HELD/CONFIRMED appointments, including ones with different durations, are rejected and adjacent ones are accepted (S5);
- seed data (services and working hours from the persona) is loaded only by an explicit command.

### Epic: Booking

**PB-05 — Show active services**
Labels: Backend, Frontend

As a customer
I want to see the services with their duration and price
so that I know what I can book and what it costs

Acceptance criteria
- `GET /api/services` returns only active services, ordered, with price in cents;
- the frontend shows loading, empty, error-with-retry and result states;
- prices are displayed as euros in Dutch format.

**PB-06 — Calculate available time slots**
Labels: Backend, Domain

As a customer
I want to see only start times that are really available
so that I don't pick a time that cannot be booked

Acceptance criteria
- slots respect working hours, 30-minute steps, closing time excluding buffer, the 15-minute buffer, 24 hours minimum and 8 weeks maximum (BR1–BR4);
- no slots are offered on closed days or inside a blocked period (BR13);
- the duration of several services is added up (V2);
- unit tests cover the example from technical analysis §5.2 and scenarios S12, S13, S16, S17.

**PB-07 — Reserve a time slot**
Labels: Backend, Domain

As a customer
I want my chosen time held for 15 minutes while I pay
so that nobody else can take it during payment

Acceptance criteria
- the server re-checks all availability rules; an unavailable slot returns 409 `slot_unavailable`;
- expired holds are cleaned up in the same transaction before inserting;
- the same `Idempotency-Key` returns the same reservation instead of a new one;
- a concurrency test with parallel reservations for the same slot yields exactly one success (S4);
- item prices and durations are stored as snapshots (S14).

### Epic: Payments

**PB-08 — Build the fake payment provider**
Labels: Payments, Integration

As a developer
I want a separate fake provider that behaves like a real payment service
so that I can test every payment scenario without real money or external accounts

Acceptance criteria
- endpoints from technical design §8 exist; payment creation and refunds are idempotent;
- webhooks are signed with HMAC-SHA256 including a timestamp and carry only the event ID, type and payment ID;
- scenario mode can make a webhook duplicate, delayed, out of order or not sent at all;
- the fake provider runs as its own container.

**PB-09 — Start a deposit payment for a reservation**
Labels: Payments

As a customer
I want to be sent to a payment page for the EUR 25 deposit right after reserving
so that I can confirm my appointment straight away

Acceptance criteria
- a reservation creates one payment of 2500 cents through the `PaymentProvider` interface (BR5);
- the response contains the checkout URL;
- after a failed payment, a new attempt is possible while the hold is still valid (S3).

**PB-10 — Process payment webhooks reliably**
Labels: Payments, Integration

As the artist
I want an appointment confirmed only when the deposit is really paid
so that no one holds a slot without paying and no one is wrongly rejected

Acceptance criteria
- an invalid or outdated signature returns 400 and changes nothing;
- every event is stored first; a duplicate event is processed once (S6);
- the status is always fetched from the provider; an out-of-order FAILED after PAID changes nothing (S7);
- if processing fails, the API returns 500 and a retry completes it;
- the appointment becomes CONFIRMED only after PAID (S1, BR8).

**PB-11 — Handle late payments**
Labels: Payments, Domain

As a customer
I want a payment that arrives after my hold expired to be handled fairly
so that I either get my appointment or get my money back

Acceptance criteria
- slot still free: EXPIRED becomes CONFIRMED (S15a);
- slot taken: the appointment stays EXPIRED and a full refund is created automatically with an idempotency key (S15b);
- the status page shows the outcome.

**PB-12 — Run the maintenance job**
Labels: Payments, Operations

As the artist
I want expired holds released and missed payments recovered automatically
so that my calendar stays correct without manual work

Acceptance criteria
- every minute, HELD appointments past `held_until` become EXPIRED and the slot is offered again (S2);
- payments that have been PENDING for more than 2 minutes are checked with the provider and processed like a webhook (S8);
- running the job twice in a row has no extra effect (idempotent).

### Epic: Booking (continued)

**PB-13 — Show the appointment status page**
Labels: Frontend, Backend

As a customer
I want a page that shows the status of my appointment
so that I know for certain whether my booking is confirmed

Acceptance criteria
- the page is reachable only with the unguessable token; an unknown token gives 404;
- it shows the display code, date, services, deposit paid and remaining amount;
- "Confirmed" appears only for CONFIRMED; while HELD the page shows "Payment is being processed…" and refreshes.

**PB-14 — Cancel an appointment as a customer**
Labels: Backend, Domain, Frontend

As a customer
I want to cancel my appointment from the status page
so that I don't have to send a message, and I know whether I get my deposit back

Acceptance criteria
- more than 48 hours before: CANCELLED_REFUNDED and a refund of 2500 cents (S9);
- 48 hours or less before: CANCELLED_FORFEITED and no refund (S10);
- the customer sees which rule applies before confirming;
- cancelling twice has no extra effect.

### Epic: Admin

**PB-15 — Log in to the admin area**
Labels: Security, Backend

As the artist
I want a protected admin area
so that only I can see customer details and change appointments

Acceptance criteria
- login checks the password against an Argon2 hash from configuration;
- a signed `HttpOnly`, `Secure`, `SameSite=Strict` session cookie is valid for 8 hours;
- every admin endpoint returns 401 without a valid session.

**PB-16 — Manage appointments as the artist**
Labels: Admin

As the artist
I want an overview of my appointments with actions
so that I can cancel, mark no-shows and complete appointments

Acceptance criteria
- appointments are listed per week with status and customer details;
- cancelling by the artist always refunds the deposit (S11, BR11);
- no-show and completed are only possible after the start time (V4).

**PB-17 — Block periods in the calendar**
Labels: Admin, Domain

As the artist
I want to block holidays and sick days
so that customers can't book when I'm not available

Acceptance criteria
- the artist can add and remove blocked periods;
- no slots are offered inside a blocked period (S16);
- existing appointments in that period stay, and are visible as a warning in the overview.

### Epic: Frontend

**PB-18 — Build the booking flow in the frontend**
Labels: Frontend, Accessibility

As a customer
I want to book in three clear steps on my phone
so that booking takes less effort than sending messages

Acceptance criteria
- steps: choose services → choose date and time → enter details → payment page;
- one `Idempotency-Key` per booking attempt;
- a 409 shows a clear message and a fresh list of times;
- the flow works on a 375 px wide screen and with keyboard only, with visible focus and labelled fields (R12).

### Epic: Operations and CI/CD

**PB-19 — Add structured logging and health checks**
Labels: Operations

As a developer
I want JSON logs and health endpoints
so that I can diagnose problems locally and in Azure

Acceptance criteria
- logs are JSON with a request ID and contain no e-mail, phone or note;
- `/health/live` returns 200; `/health/ready` returns 503 when the database is unreachable;
- internal errors never reach the client.

**PB-20 — Run tests and checks on every pull request**
Labels: CI/CD

As a developer
I want automatic checks on every pull request
so that broken changes are caught before they are merged

Acceptance criteria
- the GitHub Actions workflow runs linting, type checks, backend unit and integration tests (with a PostgreSQL service), frontend tests and build;
- a failing step blocks the merge.

### Epic: Cloud

**PB-21 — Provision Azure infrastructure with Terraform**
Labels: Cloud, IaC

As a developer
I want the whole Azure environment described in Terraform
so that I can build it, destroy it and rebuild it with one command

Acceptance criteria
- the modules `state`, `core`, `database`, `apps` and `frontend` from technical design §14 exist;
- remote state is stored in Azure Storage;
- the PostgreSQL storage is fixed at 32 GB with auto-grow off; Container Apps have minimum 0 replicas;
- a budget alert at EUR 5 exists;
- `terraform destroy` followed by `apply` rebuilds a working environment.

**PB-22 — Deploy from GitHub Actions with OIDC**
Labels: Cloud, CI/CD

As a developer
I want merges to main to deploy automatically after my approval
so that every release is repeatable and no Azure secrets live in GitHub

Acceptance criteria
- GitHub authenticates to Azure with OIDC; only IDs are stored in GitHub;
- `terraform plan` waits for manual approval in a GitHub environment;
- the migration job runs before the new API revision; a smoke test on `/health/ready` must pass.

**PB-23 — Store secrets in Key Vault**
Labels: Cloud, Security

As a developer
I want all secrets in Key Vault, read through a managed identity
so that no secret appears in code, images or pipeline logs

Acceptance criteria
- the four secrets from technical design §11 are in Key Vault;
- the Container Apps read them through a managed identity;
- a scan of the repository and images finds no secrets.

**PB-24 — Monitor the platform in Azure**
Labels: Cloud, Operations

As the artist
I want problems to be noticed before customers complain
so that bookings keep working

Acceptance criteria
- traces and logs arrive in Application Insights and Log Analytics;
- alerts exist for the ready check failing more than 5 minutes and for a 5xx rate above 5%;
- counters exist for 409 conflicts, invalid webhook signatures and late-payment refunds.

### Epic: Extension (phase 6)

**PB-25 — Add a Stripe adapter in test mode**
Labels: Payments, Integration

As a developer
I want Stripe behind the same `PaymentProvider` interface
so that I can show the abstraction works with a real external provider

Acceptance criteria
- the Stripe sandbox is reachable without business verification, or the outcome is recorded if it is not;
- the same payment scenario tests pass against the fake provider and the Stripe sandbox;
- no change is needed in `application` or `domain`.

**PB-26 — Sell products with full prepayment**
Labels: Shop

As a customer
I want to order hair products and pay in advance
so that I can pick them up at my appointment

Acceptance criteria
- variants per length with their own price and stock (PR1);
- stock is reserved for 15 minutes during payment (PR3);
- sold-out variants are visible but cannot be ordered (PR4);
- orders reuse the payment, event and refund tables.

**PB-27 — Reschedule an appointment once**
Labels: Booking

As a customer
I want to move my appointment once for free
so that I don't lose my deposit when my plans change

Acceptance criteria
- possible once, up to 48 hours before the start (BR10);
- the deposit moves to the new time; the old slot is released in the same transaction.

**PB-28 — Send confirmation e-mails**
Labels: Notifications

As a customer
I want an e-mail when my appointment is confirmed or cancelled
so that I have a record outside the website

Acceptance criteria
- locally, e-mails go to a fake mail service and are visible there;
- an e-mail is sent once per status change, also when a webhook is processed twice.

**PB-29 — Import old appointments from CSV**
Labels: Integration, Data

As the artist
I want my old appointment list imported
so that my history is in one place

Acceptance criteria
- different date formats, empty fields and duplicate rows are handled;
- a report lists imported, skipped and rejected rows with the reason;
- running the import twice does not create duplicates.

**PB-30 — Delete customer data after the retention period**
Labels: Privacy

As the artist
I want customer details removed 12 months after the last appointment or order
so that I don't keep personal data longer than needed

Acceptance criteria
- the maintenance job anonymises customers past the retention period;
- appointment history remains without personal details.

## 5. Traceability: requirements to backlog items

The table shows that every requirement from the project plan is covered by at least one item.

| Requirement | Backlog items |
|---|---|
| R1 Services | PB-05, PB-18 |
| R2 Available slots | PB-06, PB-17, PB-18 |
| R3 Reserve and pay deposit | PB-07, PB-09, PB-11, PB-13, PB-18 |
| R4 No double bookings | PB-01, PB-04, PB-07 |
| R5 Reliable payment status | PB-08, PB-10, PB-11, PB-12 |
| R6 Cancel and refund | PB-14, PB-16 |
| R7 Admin overview | PB-15, PB-16, PB-17 |
| R8 Products | PB-26 |
| R9 Reschedule | PB-27 |
| R10 Azure, reproducible | PB-21, PB-22 |
| R11 Observable and secure | PB-19, PB-23, PB-24 |
| R12 Mobile and keyboard | PB-18 |

Every requirement has at least one Must item except R8 and R9, which are Should items for phase 6, as agreed in the project plan.

## 6. Conclusion

The backlog contains 30 items: 24 Must, 3 Should and 3 Could. Phase 4 (local MVP) holds 19 of them, phase 5 (Azure) 4, and phase 6 (extension) 6. PB-01 belongs to phase 3, because the design depends on its outcome. The next document is the test plan (07), which links test cases to these items and to scenarios S1–S17.

## References

### Internal sources

Eric. (2026). *Technisch ontwerp v1.1*. Project documentation salon-platform.
Used as the source for the items, endpoints, tables and design choices.

Eric. (2026). *Projectplan & Roadmap v1.1*. Project documentation salon-platform.
Used for requirements R1–R12, the phase split and the MoSCoW priorities.

Eric. (2026). *Technische analyse v1.0* and *Persona-briefing v1.1*. Project documentation salon-platform.
Used for business rules BR1–BR13 and scenarios S1–S17 in the acceptance criteria.
