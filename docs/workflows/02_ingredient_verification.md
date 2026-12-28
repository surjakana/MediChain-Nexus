# Workflow 02: Ingredient Verification (`docs/workflows/02_ingredient_verification.md`)

**Owner:** Member A (Manufacturing & Quality)  
**Portals:** Quality Portal

## Plain-Language Steps

1. A physical sample is taken from the `quarantined` material lot and tested in the laboratory (e.g., HPLC, FTIR, moisture, purity, impurity levels).
2. A **Quality Analyst** uploads the Certificate of Analysis / lab report (PDF/CSV/JSON) and enters or maps test results with method, instrument, analyst, timestamp, and **explicit units**.
3. The backend compares each test result deterministically against the **currently approved version** of the `material_specifications`.
4. **If any parameter is Out of Specification (OOS):**
   * The lot stays in `quarantined` status and is blocked from manufacturing.
   * An OOS investigation / deviation record is opened automatically, and QC is notified.
5. **If all parameters pass specification:**
   * The Quality Analyst submits a QC approval request through the **Maker-Checker `ApprovalService`**.
   * A **different Quality Approver** reviews the lab evidence, re-enters password (e-signature), and approves the lot → status moves to `approved`.
6. Every action writes an audit event.

```mermaid
flowchart TD
    A["Quarantined Material Lot"] --> B["Analyst Uploads CoA / Lab Results with Units"]
    B --> C["Backend Compares Results vs. Approved Spec Version"]
    C --> D{"All Parameters Within Specification?"}
    D -- "No (OOS)" --> E["Keep Lot QUARANTINED + Block Manufacturing"]
    E --> F["Open OOS Investigation & Notify QC"]
    D -- Yes --> G["Analyst Submits QC Approval Request"]
    G --> H["Different Quality Approver Reviews + E-Signs"]
    H --> I{"Approver != Submitter?"}
    I -- No --> J["Reject Self-Approval + Emit Insider Event"]
    I -- Yes --> K["Lot Status -> APPROVED + Audit Event"]
```
