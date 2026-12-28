# Role and Permission Matrix (`docs/PERMISSION_MATRIX.md`)

The machine-readable spreadsheet is maintained in [PERMISSION_MATRIX.csv](PERMISSION_MATRIX.csv).

## Core Authorization Rules

1. **Tenant Isolation:** Every non-public action is scoped to the caller's `tenant_id` (plus `location_id` where applicable). Cross-tenant reads or writes are always denied (`403` / `404`).
2. **Platform Admin Separation:** `platform_admin` manages tenants, onboarding approvals, and platform health, and has **no authority** to approve product quality, release batches, or clear quality holds.
3. **Maker-Checker (Two-Person Rule):** A user can never approve their own critical submission across:
   * Material lot QC approval
   * Master formula approval / change control
   * Batch release / rejection
   * Removal of quality, storage, or recall restrictions
   * Recall declaration / closure
   * CAPA closure
4. **Regulator & Auditor Scope:** `regulator_auditor` has **strictly read-only** access scoped to authorized organizations, recalls, custody evidence, and audit proofs.
5. **Consumer Scope:** Public verification (`/public/verify`, `/01/{gtin}/21/{serial}`) and suspicious-product reporting (`/public/reports`) require no login and never expose commercial terms, prices, inventory counts, or personal data.
