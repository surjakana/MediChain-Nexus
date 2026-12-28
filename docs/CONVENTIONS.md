# MediChain Nexus — Engineering Conventions (`docs/CONVENTIONS.md`)

**Status:** Phase P0 Baseline (aligned with Implementation Plan Section 8 & Final Project Plan v3.0)

## 1. Naming Conventions

| Layer / Context | Convention | Examples |
|---|---|---|
| Python modules, variables, functions | `snake_case` | `material_lots`, `get_batch_status`, `tenant_id` |
| Database tables & columns | `snake_case` | `serialized_units`, `created_at`, `approved_by` |
| TypeScript variables & JSON fields | `camelCase` in TS UI state; API JSON payloads follow backend `snake_case` schemas generated via OpenAPI | `batchStatus`, `serialNumber` |
| React components & Python/TS classes | `PascalCase` | `BatchRecordPage`, `ApprovalService`, `AuditSink` |
| API paths | Plural nouns, versioned `/v1/...`; public endpoints start with `/public/...` | `/v1/batches`, `/v1/material-lots`, `/public/verify` |

## 2. Identifiers & Timestamps

* **Primary IDs:** `UUID` (v4/v7) for every database record (`id`).
* **Business Identifiers:** Batch numbers, serial numbers, GTINs, SSCCs, GLNs, and lot numbers are stored as separate indexed business fields — never overloaded as primary keys.
* **Timestamps:** Stored in **UTC** (`TIMESTAMPTZ`) in PostgreSQL, serialized in ISO-8601 UTC (`2027-03-01T10:15:00Z`) alongside source time-zone offset where captured, and formatted in the user's local time zone in the UI.

## 3. Multi-Tenancy, History & Quantities

* **Tenancy:** Every business table includes `tenant_id UUID NOT NULL`. Every query must go through the platform `tenant_context` query helper (with PostgreSQL Row-Level Security added as a second barrier).
* **History (Append-Only):** Critical records (audit events, batch records, quality decisions, custody events, dispensing records, approved specifications/formulas) are **never overwritten**. A correction or revision is always a **new linked record** or **new version**.
* **Quantities:** Always stored paired with a validated unit (e.g., `quantity: 100.0`, `unit: "kg"`). Never store bare unitless numbers for material or batch quantities.
* **Secrets:** Never in source code, tests, logs, or the database. Local keys live in `.env` (git-ignored).

## 4. Standard Error Response

Every backend module returns this exact JSON error shape:

```json
{
  "error": {
    "code": "BATCH_NOT_RELEASED",
    "message": "The batch is not released.",
    "details": {},
    "request_id": "req_01J..."
  }
}
```

## 5. Standard Event Envelope

Every business event emitted to `AuditSink` / `outbox_events` uses this shape:

```json
{
  "event_id": "uuid",
  "event_type": "unit.dispensed",
  "tenant_id": "uuid",
  "actor_id": "uuid",
  "occurred_at": "2027-03-01T10:15:00Z",
  "entity": {
    "type": "serialized_unit",
    "id": "uuid"
  },
  "data": {},
  "source": "pharmacy-portal",
  "idempotency_key": "..."
}
```

## 6. Canonical Status Vocabulary (Never Invent New Names)

| Dimension | Allowed Values |
|---|---|
| **Batch quality** | `in_production`, `pending_qc`, `released`, `quarantined`, `rejected` |
| **Unit lifecycle** | `commissioned`, `packed`, `in_stock`, `in_transit`, `dispensed`, `returned`, `decommissioned`, `destroyed` |
| **Restrictions** | `recall_hold`, `investigation_hold`, `damaged`, `expired`, `storage_hold` |

*(Material lot status uses: `quarantined`, `approved`, `rejected`, `exhausted`, `expired`.)*

## 7. Module Boundaries & Git Workflow

* **Public Interface Only:** Module A never queries Module B's tables directly. Cross-module calls go strictly through each module's `public.py` contract.
* **Branching:** `main` is protected and always green. `develop` collects finished work. Feature branches use `feature/<module>-<short-description>`.
* **PR Size & Commits:** Aim for `< 400` changed lines per PR. Commit format: `<type>(<module>): <summary>` (`feat`, `fix`, `test`, `docs`, `refactor`, `chore`).
* **Migrations:** One migration per PR; pull `develop` first; never edit a merged migration.
* **Reviewers:** Member A reviews B; Member B reviews C; Member C reviews A. Contract changes (`contract-change` label) require all 3 approvals.
* **Definition of Done:** Behavior matches acceptance criteria + automated pass & failure tests + lint/type checks pass + OpenAPI updated + permissions/tenancy tested + audit event emitted + peer reviewed + docs updated.
