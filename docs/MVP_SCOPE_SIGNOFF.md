# MVP Scope Agreement & Phase P0 Acceptance Checklist (`docs/MVP_SCOPE_SIGNOFF.md`)

## 1. Agreed MVP Scope (Core — Phases P0 to P7, `v1.0-mvp`)

The MVP demonstrates the complete 10-step pharmaceutical safety & traceability journey:
1. Configurable medicine registration with quality/storage/packaging specifications (no code changes per dosage form).
2. Supplier onboarding, raw material lot reception (starts `quarantined`), and lab-result verification (OOS auto-quarantines; passing lot requires 2-person approval).
3. Versioned master formula, manufacturing order, scanned dispensing control, and quantity reconciliation (over-tolerance blocks + deviation).
4. Batch manufacturing, finished-product QC, and two-person maker-checker release (`BatchEligibility`).
5. Serialization (`GTIN + serial` uniqueness), DataMatrix/QR rendering, carton/pallet aggregation, and code reconciliation.
6. Shipment dispatch (blocked unless `released`), receipt acknowledgement, short-receipt discrepancy, single-custodian custody, inventory & FEFO.
7. Pharmacy receipt, physical inspection, dispensing (2nd sale blocked), and returns.
8. Public consumer verification (`/public/verify`, `/01/{gtin}/21/{serial}`) with severity precedence and suspicious-product reporting.
9. Recall declaration, overriding `recall_hold` propagation, controlled returns, reconciliation, and 2-person closure.
10. Per-tenant SHA-256 audit hash chain, tamper verification, cross-tenant isolation, and all mandatory negative tests.

## 2. Out of Scope (All Phases)

* IoT sensors, Arduino, Bluetooth modules, gateways, sensor streaming, or automatic GPS tracking.
* Replacing ERP, WMS, MES, LIMS, or pharmacy management systems.
* Any claim that a QR/DataMatrix scan or blockchain hash proves chemical genuineness or regulatory certification.
* AI/ML autonomously releasing/rejecting batches, approving CoAs, or removing holds/recalls.

## 3. Phase P0 Acceptance Checklist

- [x] Monorepo directory layout initialized (`docs/`, `fixtures/`, `backend/`, `frontend/`, `migrations/`, `integrity/`, `gs1/`, `contracts/`, `ml/`, `infra/`).
- [x] `docs/CONVENTIONS.md` written and aligned with Section 8.
- [x] `docs/PERMISSION_MATRIX.csv` and `docs/PERMISSION_MATRIX.md` drafted.
- [x] `docs/ER_DIAGRAM.md` drafted with table ownership across Members A, B, and C.
- [x] Five plain-language workflow docs with diagrams written under `docs/workflows/`.
- [x] `docs/VALIDATION_RULES.md` and `docs/SRS_V2_MEMBER_A.md` written.
- [x] Sample P0 fixtures (`3` medicines, `5` materials + specs, `1` master formula + sample lab reports) created in `fixtures/`.
- [ ] Team walkthrough & Design Freeze sign-off by Members A, B, and C (completed when B & C review and approve PR).
