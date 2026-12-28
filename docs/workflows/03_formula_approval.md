# Workflow 03: Master Formula Approval (`docs/workflows/03_formula_approval.md`)

**Owner:** Member A (Manufacturing & Quality)  
**Portals:** Manufacturer & Quality Portals

## Plain-Language Steps

1. A Manufacturer Admin or Production Manager creates a draft **Master Formula** (or a **new version** of an existing formula) for a registered product, listing each raw material, target quantity + unit, tolerance percentage, and approved suppliers.
2. An **approved** master formula version can **never** be edited in place. Any modification creates a new draft version linked to a **Change Control** record (`change_controls`).
3. The author submits the formula version for approval via `ApprovalService`.
4. A **different Quality Approver** reviews the ingredients, quantities, tolerances, and change-control rationale, provides an electronic signature, and approves or rejects it.
5. Self-approval is rejected by the backend and logged as an insider-risk event.
6. Upon approval, the new formula version becomes `active/approved`, superseding the previous version for future manufacturing orders.

```mermaid
flowchart TD
    A["Create Formula Draft or Propose Change"] --> B{"Editing Existing Approved Formula?"}
    B -- Yes --> C["Block In-Place Edit; Create New Version + Change Control"]
    B -- No --> D["Save Formula Draft with Ingredients, Units & Tolerances"]
    C --> D
    D --> E["Submit Formula Version for Approval"]
    E --> F{"Approver != Submitter?"}
    F -- No --> G["Reject Self-Approval + Emit Insider Event"]
    F -- Yes --> H["Quality Approver E-Signs & Approves"]
    H --> I["Formula Version Marked APPROVED + Audit Event"]
```
