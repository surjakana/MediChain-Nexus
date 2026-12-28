# Workflow 04: Material Dispensing and Reconciliation (`docs/workflows/04_material_dispensing.md`)

**Owner:** Member A (Manufacturing & Quality)  
**Portals:** Manufacturer Portal

## Plain-Language Steps

1. A Production Manager creates a **Manufacturing Order** linked to a product and an **approved master formula version**.
2. Before dispensing, the Manufacturing Operator scans the material lot barcode/QR.
3. The backend checks deterministically:
   * Is this raw material in the approved formula?
   * Is the lot status `approved` (not `quarantined`, `rejected`, or `expired`)?
   * Is the lot from an approved supplier for this material?
   * Does the operator have permission?
   If any check fails, **dispensing is blocked immediately** and an insider/risk event is emitted.
4. For critical weighings, a **second authorized person** must verify and sign off on the dispensing event.
5. The operator records the **actual dispensed quantity + unit**.
6. During **Reconciliation**, the backend compares planned formula quantity (plus/minus tolerance) against actual dispensed quantity.
   * Example: If formula requires `100 kg` (±2%) and `112 kg` is recorded, reconciliation fails, the **next manufacturing step is blocked**, a **Deviation** is opened automatically, and an insider-risk alert is emitted.
7. Only reconciled orders can proceed to batch completion and QC testing.

```mermaid
flowchart TD
    A["Authorized Manufacturing Order"] --> B["Operator Scans Material Lot"]
    B --> C{"Approved Lot, Valid Expiry, Approved Supplier & In Formula?"}
    C -- No --> D["BLOCK Dispensing + Emit Insider/Risk Event"]
    C -- Yes --> E["Record Actual Quantity + Unit (2nd-Person Check if Critical)"]
    E --> F["Run Quantity Reconciliation vs. Formula Tolerance"]
    F --> G{"Within Tolerance?"}
    G -- No --> H["BLOCK Next Step + Open Deviation + Emit Insider Alert"]
    G -- Yes --> I["Link Material Lot to Batch Genealogy + Proceed"]
```
