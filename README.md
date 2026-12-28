# MediChain Nexus

**Every Medicine. Every Movement. Every Transaction. Verified.**

A universal, medicine-agnostic, multi-organization pharmaceutical supply chain intelligence, traceability, quality, and physical-integrity platform.

## Core Principles

1. **Rules decide, AI advises.** Deterministic backend controls and human maker-checker approvals govern all safety-critical actions (batch release, quarantine, recall, restriction removal).
2. **Backend enforces, never the UI.** All authorization, tenant isolation, and state transitions are enforced server-side.
3. **Dual-Integrity Framework.** Digital integrity (scans, signatures, hash chains, Merkle anchors) is strictly separated from physical integrity (tamper inspections, lab results). A code scan never proves chemical genuineness.
4. **Software only.** No IoT sensors, Arduino, Bluetooth, or GPS streaming dependencies.

## Team of 3 Ownership

| Member | Role | Owns | Reviews | Second Owner (Backup) For |
|---|---|---|---|---|
| **Member A (Member 1)** | Platform, Manufacturing & Quality Developer | Auth, tenancy, permissions, admin/regulator portals, products, suppliers, materials, manufacturing, quality | Member B | Supply Chain (B), Blockchain & Crypto (C), DevOps (C) |
| **Member B** | Supply Chain, Recall & Consumer Developer | GS1, serialization, packaging hierarchy, custody, shipments, inventory/FEFO, dispensing, recall, consumer verification | Member C | Platform (A), Intelligence & Integrity (C) |
| **Member C** | Integrity, Intelligence & DevOps Developer | Audit hash chain, Merkle trees, Ed25519 signing, Solidity/Hardhat anchor, risk rules, ML anomaly detection, graph, agents, EPCIS, Docker/CI | Member A | Manufacturing & Quality (A) |

## Repository Layout

```text
medichain-nexus/
  frontend/                  # Next.js app (one app, role-based portals + public verification)
  backend/
    app/core/                # Settings, security, tenant context, permissions, error/API helpers
    app/modules/             # Vertical domain modules (router, service, repository, schemas, public.py, tests)
  migrations/                # Single linear Alembic migration history
  integrity/                 # Stand-alone canonical JSON, SHA-256 hash chain & Merkle package
  gs1/                       # Stand-alone GS1 check digit, AI parser & Digital Link package
  contracts/                 # Solidity & Hardhat anchor contract project
  ml/                        # Notebooks, reference datasets (with provenance), evaluation
  fixtures/                  # Sample data and mock handlers
  docs/                      # Conventions, ER diagram, permission matrix, workflows, SRS, decisions
  infra/                     # Docker Compose and deployment files
  scripts/                   # Setup and helper scripts
  .github/workflows/         # CI/CD pipelines
```

## Quick Start (P0 Setup)

1. Run the local toolchain check on Windows PowerShell:
   ```powershell
   .\scripts\check_setup.ps1
   ```
2. Copy `.env.example` to `.env` (never commit `.env`).
3. Start infrastructure services (`postgres`, `redis`, `minio`) via Docker Compose:
   ```powershell
   docker compose --env-file .env -f infra/docker-compose.yml up -d
   ```
   *(If GNU `make` is installed, you can also run `make dev`, `make test`, `make lint`, `make seed`.)*

## Documentation Index

* [Conventions & Standards](docs/CONVENTIONS.md)
* [Shared Contracts v0](docs/CONTRACTS_V0.md)
* [Role & Permission Matrix](docs/PERMISSION_MATRIX.md) ([CSV](docs/PERMISSION_MATRIX.csv))
* [ER Diagram & Table Ownership](docs/ER_DIAGRAM.md)
* [Validation Rules & Screen Mapping](docs/VALIDATION_RULES.md)
* [Member A SRS v2.0](docs/SRS_V2_MEMBER_A.md)
* [MVP Scope & P0 Sign-Off](docs/MVP_SCOPE_SIGNOFF.md)
* Workflows: [Material Receipt](docs/workflows/01_material_receipt.md), [Ingredient Verification](docs/workflows/02_ingredient_verification.md), [Formula Approval](docs/workflows/03_formula_approval.md), [Material Dispensing](docs/workflows/04_material_dispensing.md), [Batch Release](docs/workflows/05_batch_release.md)
