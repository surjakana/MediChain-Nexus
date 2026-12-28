# Workflow 05: Two-Person Batch Release (`docs/workflows/05_batch_release.md`)

**Owner:** Member A (Manufacturing & Quality)  
**Portals:** Quality & Manufacturer Portals

## Plain-Language Steps

1. Manufacturing finishes and moves the batch from `in_production` to `pending_qc`. Material genealogy (`batch_materials`) links the batch to every dispensed raw material lot.
2. In-process checks and finished-product QC tests are recorded and compared against the product's `quality_specifications`.
3. A **Quality Analyst** reviews batch records, test results, deviations, and CoA, then submits a **Quality Decision** (`release`, `quarantine`, or `reject`).
4. **Blocking gates before release:**
   * Any open `deviation` or `out_of_specification` test result **blocks batch release**.
   * A previously `rejected` batch can never be switched directly to `released` (it requires a separate approved rework/reprocessing workflow and repeat testing).
5. A **different Quality Approver** (and Qualified Person where the regional profile requires) reviews the submission, enters password for **e-signature**, and approves or rejects.
6. Only when approved as `released` does `BatchEligibility.is_released()` return `True` — allowing Member B's Supply Chain module to dispatch or dispense units from that batch.

```mermaid
flowchart TD
    A["Batch Moves to PENDING_QC"] --> B["Record Finished-Product QC Tests & CoA"]
    B --> C["Quality Analyst Submits Quality Decision"]
    C --> D{"Open Deviations or OOS Results?"}
    D -- Yes --> E["BLOCK Release; Require Quarantine/Reject or Investigation"]
    D -- No --> F{"Different Quality Approver + Valid E-Signature?"}
    F -- No --> G["Reject Self-Approval or Invalid Signature"]
    F -- Yes --> H["Approver Decides: RELEASED / QUARANTINED / REJECTED"]
    H --> I["Update Batch State + Audit Event + Unlock BatchEligibility if RELEASED"]
```
