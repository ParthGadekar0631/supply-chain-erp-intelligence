# Procurement handoffs

The AS-IS map describes the fictional case. The TO-BE map defines the proposed roles and controls for SC-05.

## AS-IS

```mermaid
flowchart LR
    subgraph Requester
        R[Identify shortage and send request]
    end
    subgraph Approver
        A[Review request in separate queue]
    end
    subgraph Buyer
        B[Issue PO and record promise]
        F[Chase missing or short receipt manually]
    end
    subgraph Receiving
        D[Post receipt and actual units in warehouse record]
    end
    R --> A --> B --> D
    D -->|Discrepancy| F
```

Disconnected purchasing and warehouse records make elapsed approval time, missing receipts and short deliveries difficult to investigate together.

## TO-BE

```mermaid
flowchart LR
    subgraph Requester
        R[Submit item, location, units, need date and reason]
        V[Revise incomplete request]
    end
    subgraph Approver
        A{Complete and authorized?}
        X[Log rejection reason and close request]
        Y[Log approval and time]
    end
    subgraph Buyer
        B[Issue PO with committed date]
        E[Own exception and record next action]
    end
    subgraph Receiving
        D[Record date and actual quantity]
        Q{Full quantity?}
        C[Close matched receipt]
    end
    R --> A
    A -->|Missing information| V --> R
    A -->|Rejected| X
    A -->|Approved| Y --> B
    B -->|Delivery| D --> Q
    B -->|Past promise and open| E
    Q -->|Yes| C
    Q -->|Short| E
```

**Walkthrough checks.** A rejected request ends before issuance. An unreceived line due today remains open. On the following date it becomes overdue and the buyer owns follow-up. A short receipt preserves its actual units and receipt date for supplier reporting. The dashboard provides evidence for these decisions. The proposed transaction approvals remain a workflow design.
