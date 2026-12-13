# B2B Prospecting & ABM Pipeline with Clay

A reference system for building a structured B2B prospecting workflow around **Clay**: source accounts, enrich company data, discover relevant contacts, verify work emails, score ICP fit, and pass only qualified records to a CRM or outbound platform.

> **Project scope:** This is a portfolio-ready reference implementation based on the workflow described in the resume bullet below. It is not Aerchain's internal architecture, a Clay workspace export, or a claim that this exact Python service was deployed at Aerchain. Clay is the enrichment/orchestration layer in the design; the included Python code is a companion implementation for normalization, deduplication, transparent scoring and eligibility checks. Sample records are fictional.

Resume context this project documents:

> Built Clay workflows for B2B prospect sourcing, data enrichment, account scoring and email verification, enabling targeted outbound campaigns and account-based marketing (ABM) with structured prospect data.

---

## 1. What the system does

The workflow turns fragmented company and contact information into a structured, reviewable prospect dataset.

1. **Prospect sourcing:** start from approved company lists, event/partner lists, CRM records, or permitted provider data.
2. **Company enrichment:** resolve company domains and enrich industry, employee range, geography, revenue range, technology indicators and relevant business signals.
3. **Contact discovery:** identify contacts against target departments, job titles and seniority levels.
4. **Email verification:** retain the status returned by the configured verification provider. A syntax check alone is not treated as proof that a mailbox exists or is deliverable.
5. **Account and contact scoring:** apply a configurable Ideal Customer Profile (ICP) score and a separate buyer-role fit score.
6. **Quality and compliance gates:** deduplicate contacts conservatively, hold conflicting account/contact identities for review, respect suppression flags, require approved data sources and hold unverified/risky records.
7. **ABM/outbound handoff:** export scored accounts and eligible contacts to a CRM or sequencing platform for review and campaign execution.

## 2. System architecture

```mermaid
flowchart LR
    A[Approved lists / CRM / partner / event sources] --> B[Clay: source table]
    B --> C[Company resolution and enrichment]
    C --> D[Contact discovery and role filters]
    D --> E[Email waterfall and verification provider]
    E --> F[Normalized Clay output table]
    F -->|CSV export or HTTP request| G[Prospect scoring pipeline]
    G --> H[Deduplication and data-quality checks]
    H --> I[ICP account score + contact-fit score]
    I --> J{Eligibility gates}
    J -->|Pass| K[CRM / outbound sequence handoff]
    J -->|Hold| L[Review / enrich / suppress queue]
    K --> M[Campaign and account engagement outcomes]
    M --> N[CRM / Clay feedback fields]
    N --> C
```

The diagram separates the Clay-operated enrichment workflow from the companion Python scoring service. The Python implementation can run as a CSV batch job or as an optional FastAPI endpoint. It does not call Clay or third-party enrichment providers by itself.

See [System architecture](docs/architecture.md), [End-to-end workflow](docs/workflow.md), and the editable diagram sources in [`diagrams/`](diagrams/).

## 3. Repository contents

```text
clay-b2b-prospecting-abm/
├── .github/workflows/tests.yml     # CI: install, test and run sample pipeline
├── configs/
│   ├── icp.json                    # Target account and buyer profile
│   ├── scoring.json                # Score weights, tiers and eligibility gates
│   └── clay_table_blueprint.csv    # Suggested Clay columns and field definitions
├── data/
│   ├── sample_prospects.csv        # Fictional input records
│   └── README.md                   # Sample-data disclaimer
├── diagrams/
│   ├── system_architecture.mmd
│   ├── end_to_end_workflow.mmd
│   └── data_model.mmd
├── docs/
│   ├── architecture.md
│   ├── workflow.md
│   ├── clay_setup.md
│   ├── scoring_model.md
│   ├── data_dictionary.md
│   ├── privacy_and_controls.md
│   ├── operations_runbook.md
│   ├── interview_walkthrough.md
│   └── github_publish.md
├── examples/
│   ├── clay_score_request.json     # Example Clay-to-API request body
│   └── output/
│       ├── scored_prospects.csv    # All deduplicated and scored rows
│       ├── scored_accounts.csv     # Account-level ABM rollup
│       └── outbound_ready.csv      # Rows that pass all configured gates
├── src/prospecting/
│   ├── accounts.py                 # Contact-to-account ABM rollup
│   ├── api.py                      # Optional FastAPI HTTP endpoint
│   ├── cli.py                      # CSV batch command
│   ├── config.py
│   ├── dedupe.py
│   ├── eligibility.py
│   ├── io_utils.py
│   ├── normalize.py
│   ├── pipeline.py
│   └── scoring.py
├── tests/                          # Automated unit and pipeline tests
├── .env.example
├── Makefile
└── pyproject.toml
```

## 4. Run the demo locally

Requirements: Python 3.10 or newer.

```bash
# Clone your GitHub repository, then enter the project directory
cd clay-b2b-prospecting-abm

# Create and activate a virtual environment
python -m venv .venv
# Windows PowerShell:
.venv\\Scripts\\Activate.ps1
# macOS / Linux:
source .venv/bin/activate

# Install the package and test dependency
python -m pip install -e ".[dev]"

# Run the sample Clay export through the pipeline
prospect-pipeline --input data/sample_prospects.csv --output-dir examples/output

# Run automated tests
pytest -q
```

You can also run the CLI without installing the package:

```bash
PYTHONPATH=src python -m prospecting.cli --input data/sample_prospects.csv --output-dir examples/output
```

### Expected demo summary

The supplied fictional CSV contains 9 rows. The pipeline removes 1 duplicate contact, scores the remaining 8, rolls them into 8 account records, and places 5 into the illustrative `outbound_ready.csv` output using the default demo configuration. The included automated test suite contains 15 passing tests. These are reproducible software test results, **not** business KPIs, deliverability results, or Aerchain metrics.

## 5. Configure your ICP and scoring

Edit [`configs/icp.json`](configs/icp.json) to define target industries, employee range, countries, revenue range, technology indicators, intent signals, departments, seniority and consumer email domains to block.

Edit [`configs/scoring.json`](configs/scoring.json) to adjust component weights, account/contact score blend, tier thresholds and minimum outbound qualification score. The account component weights total 100 points in the supplied example. These are demonstration defaults; replace them with the actual ICP agreed by the business team.

Scoring details and examples are documented in [Scoring model](docs/scoring_model.md).

## 6. Connect the Clay workflow

Use [`configs/clay_table_blueprint.csv`](configs/clay_table_blueprint.csv) as the starting schema for a Clay table. The detailed setup guide explains the source table, company enrichment, contact discovery, email waterfall, verification, deduplication, scoring handoff, and CRM/sequence routing.

**Important:** Clay integrations and provider availability depend on your workspace plan and connected data providers. This repository deliberately describes provider-neutral steps rather than inventing a provider stack or claiming access to a particular Aerchain workspace.

See [Clay workflow setup](docs/clay_setup.md).

## 7. Optional HTTP scoring endpoint

The optional endpoint accepts a batch of Clay-enriched records and returns the normalized/scored records plus a filtered `outbound_ready` array. It sends no emails and does not write to a CRM.

Install the API extra:

```bash
python -m pip install -e ".[api]"
```

Set a long random API key before starting the service:

```bash
# macOS / Linux
export PIPELINE_API_KEY="replace-with-a-long-random-secret"

# Windows PowerShell
$env:PIPELINE_API_KEY = "replace-with-a-long-random-secret"
```

Start the local API:

```bash
uvicorn prospecting.api:app --host 127.0.0.1 --port 8000
```

Health check:

```bash
curl http://127.0.0.1:8000/health
```

Score a record:

```bash
curl -X POST http://127.0.0.1:8000/score \\
  -H "Content-Type: application/json" \\
  -H "X-API-Key: replace-with-a-long-random-secret" \\
  -d '{
    "records": [{
      "company_name": "Northstar Cloud",
      "website": "https://northstarcloud.example",
      "industry": "SaaS",
      "employee_count": 250,
      "country": "United States",
      "annual_revenue_usd": 80000000,
      "technology_keywords": "AWS;Salesforce;Snowflake",
      "intent_signals": "hiring;digital_transformation",
      "first_name": "Maya",
      "last_name": "Shah",
      "job_title": "VP of Marketing",
      "department": "Marketing",
      "seniority": "VP",
      "work_email": "maya@northstarcloud.example",
      "email_verification_status": "verified",
      "source_is_approved": true,
      "do_not_contact": false
    }]
  }'
```

API documentation is available at `http://127.0.0.1:8000/docs` while the local server is running. For a real Clay-to-API connection, deploy the endpoint behind HTTPS, set `PIPELINE_API_KEY`, and configure Clay's HTTP/API action to send the mapped fields and API-key header. Do not expose the local development server directly to the public internet.

## 8. Outputs

| Output | Purpose |
|---|---|
| `scored_prospects.csv` | Every unique input contact with normalized fields, component scores, final score, tier and eligibility reasons. |
| `scored_accounts.csv` | Account-level ABM rollup with account score/tier, number of contacts and outbound-ready contact count. |
| `outbound_ready.csv` | Only contacts that pass the configured score, role-fit, email, source and suppression gates. |
| API `accounts` | JSON account-level ABM rollup. |
| API `records` | JSON representation of all scored unique contacts. |
| API `outbound_ready` | JSON subset that passes every configured gate. |

A record can have a high account score and still be held. For example, an unverified email, unapproved source, consumer email domain or do-not-contact flag blocks outbound eligibility. This prevents scoring from being treated as permission to contact someone.

## 9. What this project demonstrates

- Designing a multi-stage B2B sourcing and enrichment workflow.
- Rolling contact-level outcomes up to account-level ABM prioritization.
- Structuring company and contact data around an explicit field contract.
- Separating account fit from buyer/contact fit.
- Using explainable score components instead of an opaque ranking.
- Applying deduplication and quality/compliance gates before campaign handoff.
- Building a repeatable CSV pipeline, optional API handoff and automated tests.
- Documenting operational failure paths and the data feedback loop for ABM.

## 10. Limitations and responsible use

- The sample dataset is fictional and uses reserved `.example` domains.
- The `verified` statuses in sample data are fixture values. The Python service does not verify mailbox existence, perform SMTP probing, or query an email verification vendor.
- Email format validation catches malformed addresses only; it is not deliverability verification.
- The reference pipeline does not scrape LinkedIn or bypass provider access controls. Use approved sources and provider terms.
- No email is sent and no CRM/sequence system is modified by this repository.
- Scoring criteria are illustrative and must be calibrated using the company's actual ICP and campaign feedback.
- Before production use, add authentication/authorization appropriate to the deployment, HTTPS, secrets management, audit logs, rate limits, data-retention controls, and legal/privacy review for the relevant jurisdictions.

See [Privacy and controls](docs/privacy_and_controls.md), [Operations runbook](docs/operations_runbook.md), and [GitHub publishing steps](docs/github_publish.md).

## 11. License

MIT. See [LICENSE](LICENSE).
