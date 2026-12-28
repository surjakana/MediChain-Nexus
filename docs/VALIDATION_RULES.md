# Validation Rules and Screen Mapping (`docs/VALIDATION_RULES.md`)

These are the validation rules the FastAPI backend must enforce (returning the standard error envelope) and the frontend portal must surface clearly.

| Code | HTTP | Rule Description | Target Module | Screen Where Error Is Shown |
|---|---|---|---|---|
| `TENANT_ACCESS_DENIED` | 403 | Caller attempted to read/write a record belonging to another `tenant_id` | All modules (`tenant_context`) | Global Error Banner / Access Denied page |
| `FORBIDDEN_ROLE` | 403 | Caller lacks the required RBAC permission for the action | Permission decorator | Current Portal Action Modal / Banner |
| `MFA_REQUIRED` | 401 | Organization user attempted login without valid TOTP code | `auth` | `/login` (MFA step) |
| `INVALID_ESIGNATURE` | 401 | Password re-verification failed during critical approval/release | `quality` / `approvals` | Approval & E-Signature Modal |
| `SELF_APPROVAL_FORBIDDEN` | 403 | Submitter attempted to approve/reject their own submission | `ApprovalService` | Quality Approvals / Formula Approval / Recall Closure Modal |
| `DUPLICATE_IDEMPOTENCY_KEY` | 409/200 | Repeated request with identical `Idempotency-Key` returns stored result or rejects payload mismatch | Idempotency middleware | Inline form warning / toast |
| `STALE_RECORD_VERSION` | 409 | Optimistic locking mismatch (`version` changed by another user) | Repository update helper | Edit Form ("Record modified; reload") |
| `INVALID_FILE_TYPE_OR_SIZE` | 400 | Uploaded CoA/document exceeds size limit or disallowed MIME/extension | `documents` / MinIO service | CoA / Lab Report Upload Dropzone |
| `APPROVED_SPEC_IMMUTABLE` | 409 | Attempt to edit an already approved material specification or formula in place | `materials` / `manufacturing` | Specification / Formula Editor |
| `UNIT_REQUIRED_OR_MISMATCH` | 422 | Quantity or test result missing unit, or unit incompatible with specification | `materials` / `quality` | Lab Result Entry & Dispensing Forms |
| `UNAPPROVED_SUPPLIER` | 422 | Material lot received or scanned from a supplier not on approved list | `materials` / `manufacturing` | Material Lot Receipt / Dispensing Scanner |
| `LOT_NOT_APPROVED` | 422 | Attempt to dispense a `quarantined`, `rejected`, or `expired` material lot | `manufacturing` | Dispensing Station Screen |
| `OOS_RESULT_QUARANTINED` | 422 | Imported/entered lab result falls outside approved specification limits | `materials` / `quality` | Lab Results Screen & Lot Detail Banner |
| `RECONCILIATION_OUT_OF_TOLERANCE` | 422 | Dispensed quantity falls outside approved formula tolerance; blocks next step | `manufacturing` | Manufacturing Order Reconciliation Screen |
| `OPEN_DEVIATION_BLOCKS_RELEASE` | 422 | Batch cannot move to `released` while an open deviation or OOS result exists | `quality` | Batch Release Decision Screen |
| `INVALID_BATCH_TRANSITION` | 422 | Forbidden transition in batch state machine (e.g., `rejected` → `released`) | `quality` | Batch Quality Status Modal |
| `STORAGE_EXCURSION_HOLD` | 422 | Storage condition outside `storage_profiles` min/max triggers automatic `storage_hold` | `quality` / `storage` | Warehouse / Quality Storage Records Screen |
| `BATCH_NOT_RELEASED` | 422 | Dispatch or dispensing attempted for non-`released` batch | `BatchEligibility` / Supply Chain | Shipment Dispatch & Pharmacy Dispensing Screens |
