# System architecture

## 1. Architecture objective

Convert approved company and contact source data into a consistent, scored prospect dataset that can support account-based marketing (ABM) and targeted outbound. Clay is the enrichment and workflow-orchestration layer. The accompanying Python package demonstrates the downstream data-processing and decision layer.

This architecture is provider-neutral. It does not assume which enrichment or verification vendors are connected to a particular Clay workspace.

## 2. Logical components

| Component | Responsibility | Primary output |
|---|---|---|
| Source intake | Import approved account lists, CRM exports, partner/event lists or licensed provider data. | Source company name, URL/domain, source name and source reference. |
| Clay company enrichment | Resolve domain and append firmographic/technographic/business-signal fields using configured provider actions. | Normalized account attributes. |
| Clay contact discovery | Search for relevant people at target accounts and constrain results by buyer function, title and seniority. | Contact identity and role fields. |
| Email waterfall | Try configured work-email data sources in an ordered fallback sequence. | Candidate work email and provider provenance. |
| Email verification | Pass candidate emails to the configured verifier and retain its returned status. | `verified`, `risky`, `invalid` or `unknown` status plus verifier name/time. |
| Data contract/export | Map Clay columns into the stable schema in `clay_table_blueprint.csv`. | CSV rows or JSON records. |
| Python processing | Normalize values, deduplicate contacts and calculate account/contact scores. | Scored unique prospect rows. |
| Eligibility gate | Check score, buyer-role fit, email status, source approval and suppression state. | Outbound-ready or held record with reason codes. |
| CRM/sequence handoff | Send only approved records to downstream systems after any required human review. | Assigned account/contact and campaign membership. |
| Feedback loop | Capture responses, meetings, disqualification reasons and account engagement at an appropriate level. | Inputs for ICP and workflow refinement. |

## 3. Architecture diagram

```mermaid
flowchart TB
  subgraph SOURCES[Approved data sources]
    S1[CRM / historical accounts]
    S2[Partner and event lists]
    S3[Licensed company and contact data]
    S4[Approved intent / hiring signals]
  end
  subgraph CLAY[Clay enrichment workspace]
    C1[Source table]
    C2[Company/domain resolution]
    C3[Firmographic and technographic enrichment]
    C4[Contact discovery and role filtering]
    C5[Work-email waterfall]
    C6[Email verification]
    C7[Final standardized table]
  end
  subgraph PROCESS[Reference processing service]
    P1[CSV batch or HTTPS API]
    P2[Normalize and validate fields]
    P3[Deduplicate contacts]
    P4[ICP account scoring]
    P5[Contact fit scoring]
    P6[Eligibility policy gates]
  end
  subgraph ACTIVATION[Activation and learning]
    A1[Manual review queue]
    A2[CRM account/contact records]
    A3[Outbound sequence platform]
    A4[Campaign outcome and engagement fields]
  end
  S1 --> C1
  S2 --> C1
  S3 --> C1
  S4 --> C1
  C1 --> C2 --> C3 --> C4 --> C5 --> C6 --> C7
  C7 --> P1 --> P2 --> P3 --> P4 --> P5 --> P6
  P6 -->|Hold / reject| A1
  P6 -->|Pass| A2 --> A3 --> A4
  A4 -. ICP and source refinement .-> C1
```

## 4. Data movement and trust boundaries

- Source systems and enrichment providers are external data sources. Store source name, source URL/reference and enrichment timestamp so a record can be traced.
- Clay performs the enrichment workflow but should not be treated as the authoritative source for every field. Preserve provider provenance where possible.
- The Python service receives only the fields required for normalization, scoring and policy checks. It does not need raw enrichment-provider credentials.
- The CRM remains the operational system of record for account ownership, suppression and campaign status.
- The sequencing platform receives only records that pass eligibility and any internal approval process.

## 5. Deployment patterns

**Batch-first:** export a Clay table as CSV and run `prospect-pipeline`. This is easiest to inspect, audit and reproduce.

**API handoff:** deploy the optional FastAPI service behind HTTPS and configure Clay to POST mapped records to `/score`. Use a shared secret header for the simple reference implementation; use a managed identity or stronger gateway controls in production.

**CRM activation:** treat the `outbound_ready` dataset as a handoff contract. The current repository intentionally stops before writing to CRM or sending outbound email. Add a downstream connector only after defining ownership, duplicate handling, retries and suppression synchronization.
