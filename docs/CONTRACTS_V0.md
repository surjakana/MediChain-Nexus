# MediChain Nexus — Shared Contracts v0 (`docs/CONTRACTS_V0.md`)

Shared contracts let Members A, B, and C work independently using stand-in stubs until the real implementation is merged. Contracts freeze at the end of P1/P2 (`v1.0`) and thereafter change only via a PR labelled `contract-change` approved by all 3 members.

## 1. Contract Ownership & Stand-Ins

| Contract | Provider | Used By | Stand-In Until Ready |
|---|---|---|---|
| **Authentication & Tenant Context** | Member A | B, C | Fake current user fixture; mock login |
| **Audit Interface (`AuditSink`)** | Member A | B, C | `InMemoryAuditSink` |
| **Approval Service (Two-Person Rule)** | Member A | B | `FakeApprovalService` (tests only) |
| **Batch Eligibility (`BatchEligibility`)** | Member A | B, C | `FakeBatchRegistry` with configurable statuses |
| **Restriction & Unit Eligibility** | Member B | A, C | `FakeRestrictionService` |
| **Event Envelope & Outbox** | Member C | A, B | Synthetic JSONL fixtures |
| **Agent Tool API (Read-Only Facts)** | Member B | C | Fixture tool responses |
| **Anchor Interface (`AnchorInterface`)** | Member C | A | `LocalAnchor` adapter |
| **Interface Kit (Shared UI Components)** | Member A | B, C | Copy of UI kit v0 from Foundation Sprint |
| **OpenAPI Definitions** | Module Owner | All | Mock API from `make mock` |

## 2. Python Protocol Signatures (Baseline)

### Audit Interface (`app/core/audit.py`)
```python
from typing import Protocol

class AuditSink(Protocol):
    def record_event(self, event: EventEnvelope) -> None: ...
```

### Batch Eligibility (`app/modules/quality/public.py`)
```python
from typing import Protocol
from uuid import UUID

class BatchEligibility(Protocol):
    def get_status(self, tenant_id: UUID, batch_id: UUID) -> BatchStatus: ...
    def is_released(self, tenant_id: UUID, batch_id: UUID) -> bool: ...
```

### Two-Person Approval Service (`app/modules/quality/approvals.py` or `app/core/approvals.py`)
```python
from typing import Protocol
from uuid import UUID

class ApprovalService(Protocol):
    def submit(
        self, tenant_id: UUID, submitter_id: UUID, entity_type: str, entity_id: UUID, reason: str
    ) -> UUID: ...

    def decide(
        self, tenant_id: UUID, approval_id: UUID, approver_id: UUID, approved: bool, comment: str
    ) -> None:
        """Must raise SelfApprovalForbiddenError if approver_id == submitter_id."""
        ...
```

### Restriction & Unit Eligibility (`app/modules/serialization/public.py` / `inventory/public.py`)
```python
from typing import Protocol
from uuid import UUID

class RestrictionService(Protocol):
    def apply_hold(
        self, tenant_id: UUID, scope_type: str, scope_id: UUID, restriction: str, reason: str, actor_id: UUID
    ) -> None: ...

    def can_dispatch(self, tenant_id: UUID, unit_id: UUID) -> EligibilityResult: ...
    def can_dispense(self, tenant_id: UUID, unit_id: UUID) -> EligibilityResult: ...
```

### Anchor Interface (`app/modules/blockchain/public.py` — consumed by Member A in P8)
```python
from typing import Protocol
from uuid import UUID

class AnchorInterface(Protocol):
    def get_status_summary(self, tenant_id: UUID) -> AnchorStatusSummary:
        """Returns network_name (e.g. 'sepolia'), chain_id (11155111), explorer_base_url,
        last_anchor, pending_count, and failed_count for the Admin/Auditor Integrity Status page."""
        ...
```
