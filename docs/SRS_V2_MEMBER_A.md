# Software Requirements Specification (SRS) v2.0 — Member A Modules (`docs/SRS_V2_MEMBER_A.md`)

**Scope:** Platform Core, Manufacturing, and Quality (aligned with Final Integrated Project Plan v3.0 & Implementation Plan for 3 Members v1.0).

## 1. Platform Core (`auth`, `organizations`, `core`)
* **FR-PLT-001 (Multi-Tenant Isolation):** All business records carry `tenant_id`. Every query uses `tenant_context`; PostgreSQL RLS provides defense-in-depth.
* **FR-PLT-002 (Authentication & MFA):** Short-lived JWT access tokens, refresh tokens, Argon2 password hashing, and mandatory TOTP MFA for organization users.
* **FR-PLT-003 (Organization Onboarding & GLN):** Organizations apply, Platform Admin approves/suspends, and orgs manage physical locations with optional GLNs.
* **FR-PLT-004 (Maker-Checker `ApprovalService`):** Any critical approval (lot QC, formula change, batch release, hold removal, recall closure) enforces `approver_id != submitter_id` and records an electronic signature (re-authenticated password + meaning).
* **FR-PLT-005 (Audit & File Integrity):** All critical actions emit an `EventEnvelope` to `AuditSink`. Documents are stored in MinIO with MIME/size checks, malware-scan hook, versioning, and expiry reminders.
* **FR-PLT-006 (Idempotency & Concurrency):** Critical POST endpoints honor `Idempotency-Key`; updates check optimistic `version`.

## 2. Configurable Medicine-Agnostic Product Master (`products`)
* **FR-PRD-001:** Support medicines of any dosage form, strength, formulation, manufacturer, and packaging configuration without core code changes.
* **FR-PRD-002:** Products absent from openFDA/DailyMed/CDSCO can still be registered cleanly.
* **FR-PRD-003:** Each product maintains versioned `packaging_profiles`, `storage_profiles`, `quality_specifications`, and validated JSON `attribute_definitions` / `attribute_values`.

## 3. Suppliers, Raw Materials & Ingredient Verification (`materials`)
* **FR-MAT-001:** Maintain supplier qualification status and approved supplier lists per raw material.
* **FR-MAT-002:** Material specifications are versioned and immutable once approved.
* **FR-MAT-003:** Newly received material lots start in `quarantined` status.
* **FR-MAT-004:** Uploaded CoAs/lab reports (PDF/CSV/JSON) and manual test entries enforce explicit units and ALCOA+ provenance metadata (method, instrument, analyst, timestamp, raw-data reference).
* **FR-MAT-005:** Automatic comparison against approved specification places OOS lots in `quarantined`, blocks manufacturing use, and opens an investigation.

## 4. Manufacturing Integrity & Insider Threat Controls (`manufacturing`)
* **FR-MFG-001:** Master formulas are versioned, change-controlled, and maker-checker approved.
* **FR-MFG-002:** Manufacturing orders authorize only against an approved formula version.
* **FR-MFG-003:** Material dispensing scans lots and deterministically blocks unapproved, expired, quarantined, or wrong-supplier lots; critical weighings require second-person verification.
* **FR-MFG-004:** Planned vs. actual quantity reconciliation blocks the next step and opens a deviation if outside formula tolerance.
* **FR-MFG-005:** Deterministic insider rules emit events on unapproved supplier scans, self-approval attempts, unauthorized formula changes, and repeated blocked attempts.

## 5. Quality Management, Batch Release & Storage (`quality`)
* **FR-QUA-001:** Batches track unique batch number per product, dates, facility, and `batch_materials` genealogy.
* **FR-QUA-002:** Batch quality state machine enforces valid transitions across `in_production`, `pending_qc`, `released`, `quarantined`, and `rejected`.
* **FR-QUA-003:** Two-person batch release is blocked if any deviation is open or any finished-product test is OOS; rejected batches require separate rework workflow.
* **FR-QUA-004:** `BatchEligibility` public interface exposes authoritative release status to Supply Chain.
* **FR-QUA-005:** Storage condition records exceeding `storage_profiles` trigger automatic `storage_hold` and investigation; clearing holds requires maker-checker approval.
