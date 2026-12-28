# MediChain Nexus — Entity-Relationship Diagram & Table Ownership (`docs/ER_DIAGRAM.md`)

**Status:** ER Diagram v1 (P0 Baseline — aligned with Final Project Plan Section 23 & 3-Member Appendix A)

## Global Database Design Rules

1. Every business table includes `id UUID PRIMARY KEY` and `tenant_id UUID NOT NULL` (with `created_at`, `updated_at` in UTC and `version` for optimistic locking).
2. `GTIN + serial_number` is unique in `serialized_units`.
3. Every unit belongs to a valid product and batch.
4. Distribution requires an authorized `released` batch.
5. Every inter-organization transfer links to a shipment (`shipments`).
6. A unit has at most one active recorded custodian (`custody_events`).
7. Critical historical events (`audit_logs`, `audit_chain`, `custody_events`, `sales`, `manufacturing_events`) are append-only and never overwritten; corrections are new linked events.
8. Inventory balances (`inventory`) reconcile strictly with `inventory_movements`.

---

## Core Entity-Relationship Diagram

```mermaid
erDiagram
    organizations ||--o{ organization_memberships : has
    users ||--o{ organization_memberships : belongs_to
    roles ||--o{ role_permissions : grants
    permissions ||--o{ role_permissions : included_in
    organizations ||--o{ locations : operates

    organizations ||--o{ products : registers
    products ||--o{ product_identifiers : identified_by
    products ||--o{ attribute_values : has
    attribute_definitions ||--o{ attribute_values : defines
    products ||--o{ packaging_profiles : packaged_as
    products ||--o{ storage_profiles : stored_under
    products ||--o{ quality_specifications : tested_against
    products ||--o{ master_formulas : formulated_by

    suppliers ||--o{ supplier_qualifications : qualified_via
    suppliers ||--o{ approved_material_suppliers : approved_for
    raw_materials ||--o{ approved_material_suppliers : supplied_by
    raw_materials ||--o{ material_specifications : governed_by
    raw_materials ||--o{ material_lots : received_as
    suppliers ||--o{ material_lots : provides
    material_lots ||--o{ incoming_inspections : checked_by
    material_lots ||--o{ lab_report_imports : tested_in
    lab_report_imports ||--o{ test_results : contains

    master_formulas ||--o{ formula_ingredients : lists
    master_formulas ||--o{ manufacturing_orders : authorizes
    manufacturing_orders ||--o{ material_dispensing_events : consumes
    material_lots ||--o{ material_dispensing_events : dispensed_from
    manufacturing_orders ||--o{ material_reconciliations : reconciled_in
    manufacturing_orders ||--o{ batches : produces

    batches ||--o{ batch_materials : genealogy
    batches ||--o{ quality_tests : undergoes
    batches ||--o{ quality_decisions : evaluated_by
    quality_decisions ||--o{ quality_approvals : approved_by
    batches ||--o{ deviations : raises
    deviations ||--o{ capa_actions : triggers

    batches ||--o{ serialized_units : contains
    batches ||--o{ code_reconciliation : tracks
    packaging_units ||--o{ packaging_relationships : aggregates
    serialized_units ||--o{ unit_restrictions : restricted_by

    shipments ||--o{ shipment_items : carries
    shipments ||--o{ custody_events : transfers
    shipments ||--o{ discrepancies : flags
    locations ||--o{ inventory : holds
    inventory ||--o{ inventory_movements : updated_by
    locations ||--o{ storage_condition_records : logs

    serialized_units ||--o{ sales : dispensed_in
    serialized_units ||--o{ returns : returned_in
    serialized_units ||--o{ tamper_inspections : inspected_in
    tamper_inspections ||--o{ package_images : attaches

    recalls ||--o{ recall_items : scopes
    recalls ||--o{ recall_responses : acknowledged_by
    organizations ||--o{ audit_chain : hashes
    merkle_batches ||--o{ blockchain_anchors : anchors
```

---

## Table Ownership by Team Member (Appendix A)

> **Rule:** A table is changed *only* by its owner's Alembic migrations. Other modules access data strictly via the owner's `public.py` interface.

### Member A (Member 1) — Platform, Manufacturing & Quality (49 tables)
* **Platform & Shared:** `organizations`, `users`, `organization_memberships`, `roles`, `permissions`, `role_permissions`, `locations`, `audit_logs`, `documents`, `document_versions`, `notifications`, `approvals`, `electronic_signatures`, `access_activity_logs`, `idempotency_keys`, `api_keys`, `webhook_deliveries`
* **Products, Materials & Manufacturing:** `products`, `attribute_definitions`, `attribute_values`, `packaging_profiles`, `storage_profiles`, `quality_specifications`, `suppliers`, `supplier_qualifications`, `raw_materials`, `material_specifications`, `material_lots`, `incoming_inspections`, `lab_report_imports`, `test_results`, `master_formulas`, `formula_ingredients`, `approved_material_suppliers`, `manufacturing_orders`, `material_dispensing_events`, `material_reconciliations`, `batches`, `batch_materials`, `manufacturing_events`
* **Quality, Storage & Complaints:** `quality_tests`, `quality_decisions`, `quality_approvals`, `deviations`, `capa_actions`, `change_controls`, `storage_condition_records`, `complaints`, `laboratory_samples`

### Member B — Supply Chain, Recall & Consumer (20 tables)
* `product_identifiers`, `serialized_units`, `packaging_units`, `packaging_relationships`, `unit_restrictions`, `code_reconciliation`, `shipments`, `shipment_items`, `custody_events`, `discrepancies`, `inventory`, `inventory_movements`, `sales`, `returns`, `recalls`, `recall_items`, `recall_responses`, `suspicious_reports`, `tamper_inspections`, `package_images`

### Member C — Integrity, Intelligence & Blockchain (21 tables)
* `audit_chain`, `scan_events`, `traceability_events`, `outbox_events`, `risk_alerts`, `insider_risk_alerts`, `investigations`, `investigation_evidence`, `agent_tasks`, `tool_calls`, `recommendations`, `agent_approvals`, `model_versions`, `integration_partners`, `integration_messages`, `provenance_records`, `regulatory_profiles`, `merkle_batches`, `blockchain_anchors`, `key_metadata`, `signatures`
