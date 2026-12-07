# Business requirements v0.1

## Charter

A mid-sized distributor keeps purchasing, sales and warehouse snapshots separately. Managers need to locate stockouts, distinguish incoming supply delays from fulfillment failures, and estimate which inventory positions need attention. The demonstration follows one warehouse and month from a service failure to its underlying records and a proposed replenishment decision.

Build a local, read-only MVP using twelve months of synthetic records, 100 products, 12 suppliers, three warehouses, about 8,000 sales lines and 1,500 purchase lines. Include a configurable replenishment scenario and a business case for purchase-request approval through receipt. Live ERP connections, reservation, production optimization and cloud deployment are outside scope.

## Stakeholders and acceptance

Owners below are assumed roles in the fictional distributor. All six requirements have must-have priority.

| ID | Accountable role | Need and rationale | Acceptance evidence |
|---|---|---|---|
| SC-01 | Supply chain manager | Filter OTIF, stockouts and closing inventory value to isolate service failures. Finance analyst reviews valuation. | Fixed fixture and selected warehouse/month totals reconcile to independent SQL. |
| SC-02 | Procurement lead | Distinguish late receipts from overdue open lines to prioritize supplier follow-up. | Early, on-time, late, partial and open receipt fixtures give expected outcomes. |
| SC-03 | Warehouse supervisor | Identify products below reorder point and assess available days of supply. | Hand calculation over 30 days reconciles, and zero demand yields null days of supply. |
| SC-04 | Supply chain manager | Compare safety stock and lead-time assumptions before suggesting replenishment. | Fixed-input scenario matches hand calculation and higher safety stock never removes an alert. |
| SC-05 | Business analyst | Make handoffs and controls visible from request to receipt. | AS-IS and TO-BE maps name requester, approver, buyer and receiving roles. UAT covers rejection and delayed receipt. |
| SC-06 | Business analyst | Rebuild decision evidence from the same inputs and detect bad rows. | Repeated seed produces identical exports and quality results. Invalid rows fail validation or enter an explicit quarantine. |

## Scope review checklist

- [x] Defined users, decisions, dataset size and exclusions.
- [x] Linked six core requirements to named roles and verifiable outcomes.
- [x] Specified grains, eligibility, snapshot cutoff and replenishment assumptions.
- [ ] Human review of scope and owner assumptions. Formal stakeholder approval has not been recorded.

## Operational review

The manager starts with a warehouse and month, reviews daily stockouts and fulfillment exceptions, then checks supplier receipt performance and month-end replenishment decisions. The buyer and receiving supervisor use request and receipt timestamps to locate delays. Proposed rejection, approval and overdue follow-up controls are specified in the [functional requirements](FRD.md) and [process maps](process_maps.md).
