# Workflow 01: Material Receipt (`docs/workflows/01_material_receipt.md`)

**Owner:** Member A (Manufacturing & Quality)  
**Portals:** Manufacturer / Warehouse / Quality Portals

## Plain-Language Steps

1. A supplier delivers a shipment of a raw material lot (with lot number, manufacture date, expiry date, quantity + unit, and Certificate of Analysis).
2. Authorized receiving staff scan or enter the supplier, raw material, and lot identifiers.
3. The backend checks that:
   * The supplier is active and on the **Approved Supplier List** for that raw material.
   * The lot is not expired and the lot number is not duplicated for that supplier/material.
4. If the supplier is unapproved, the system blocks normal acceptance, flags the lot as `quarantined`, and emits a suspicious-material event.
5. Even when the supplier is approved, **every newly received material lot starts in `quarantined` status** (`incoming_inspections` created). It can never enter manufacturing until laboratory verification and QC approval succeed.
6. An audit event (`material_lot.received`) is recorded.

```mermaid
flowchart TD
    A["Receive Raw Material Delivery"] --> B["Scan or Enter Supplier, Material & Lot"]
    B --> C{"Approved Supplier for Material?"}
    C -- No --> D["Flag & Quarantine Lot + Emit Insider/Risk Alert"]
    C -- Yes --> E{"Valid Expiry & Unit?"}
    E -- No --> F["Reject Receipt & Show Validation Error"]
    E -- Yes --> G["Create Material Lot in QUARANTINED Status"]
    G --> H["Record Incoming Inspection & Audit Event"]
    H --> I["Ready for Sampling & Lab Verification"]
```
