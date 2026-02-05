# Revised Phase Plan — Yield Innovations AI Recommendation System

This document revises the original phase ordering to better reflect **how the system will actually be used**, reduce delivery risk, and prepare the consultant-facing application for production earlier in the lifecycle.

It intentionally separates:
- core recommendation intelligence
- consultant UI productization
- downstream ERP integration
- optional IT / identity expansion

---

## Phase 0 — Foundations, Discovery, and UI Assessment

**Objective:** Establish technical foundations and eliminate unknowns before core feature build.

### Scope
- DigitalOcean infrastructure (Terraform)
  - Droplets, VPC, firewalls
  - Managed Postgres
  - Spaces (uploads, PDFs, Terraform state)
- Backend application skeleton
  - FastAPI service
  - Worker framework (queues, background jobs)
- Observability stack
  - Grafana, Prometheus, Loki, Tempo
  - OpenTelemetry instrumentation
- Knowledge ingestion
  - Product guides
  - Training materials
  - Historical recommendation artifacts
- **Replit application investigation**
  - Export existing Replit app to GitHub
  - Codebase audit (structure, tech stack, assumptions)
  - Identify reusable components vs. rewrite areas
  - Document UI flows, data models, and gaps

### Outcomes
- Stable infrastructure baseline
- Clear understanding of the existing UI surface
- Reduced risk before core logic implementation
- API design informed by real UI needs

---

## Phase 1 — Recommendation Engine & Core API

**Objective:** Build the deterministic + AI-assisted engine that produces reliable recommendations and PDFs.

### Scope
- Soil report ingestion
  - Structured extraction (AI-assisted where formats vary)
  - Confidence scoring + user confirmation hooks
- Questionnaire ingestion
  - Structured inputs aligned with consultant workflows
- Recommendation engine v0
  - Rules, thresholds, lookup tables
  - Candidate product selection + traceability
- LLM usage (bounded)
  - Explanation generation
  - Narrative / PDF text generation
- PDF generation
  - Branded, consistent, auditable outputs
- Core API endpoints
  - Session creation
  - Run execution
  - Recommendation retrieval

### Outcomes
- Recommendations generated programmatically
- PDFs suitable for real customer delivery
- Full audit trail per recommendation run
- No dependency on UI or ERP to validate correctness

---

## Phase 2 — Consultant Application (Replit → Production)

**Objective:** Turn the existing Replit application into a production-grade consultant portal.

### Scope
- Export Replit app into GitHub monorepo
- Refactor and harden application
  - Remove Replit-specific assumptions
  - Environment-based configuration
  - Error handling and validation
- Integrate with backend API
  - Create recommendation sessions
  - Upload soil reports
  - Complete questionnaires
  - Confirm extracted values
  - Generate and view PDFs
- Authentication
  - Email-based login or lightweight auth initially
  - Designed to support future SSO
- Deployment
  - Containerized build
  - Hosted on DigitalOcean
  - Integrated with existing observability stack
- Production readiness
  - Logging and metrics
  - Backup strategy
  - Basic security posture

### Outcomes
- Consultants use a real, deployable application
- Feedback loop established early
- System is usable independent of ERP integration

---

## Phase 3 — ERP Integration (AgVend)

**Objective:** Integrate recommendations into downstream business systems without coupling core logic to ERP availability.

### Scope
- AgVend API investigation
- Define ERP export contract
  - Order / quote payload schema
  - Product and customer mapping
- Integration worker
  - Asynchronous export jobs
  - Retries and failure handling
- Approval → export workflow
- ERP export audit tracking

### Outcomes
- Recommendations flow into AgVend after approval
- ERP downtime does not block consultants
- Integration isolated behind a clear boundary

---

## Optional Phase — Identity & IT Platform Expansion (Strategic)

**Objective:** Enable deeper integration with Yield Innovations’ Microsoft 365 environment and lay groundwork for broader IT management.

### Context
Consultants may use:
- personal email addresses
- company-managed email systems
- mixed identity environments

Therefore, identity integration must be **flexible**, not prescriptive.

### Potential Scope (Optional / Strategic)
- Microsoft Entra ID integration
  - SSO for internal Yield users
  - Conditional access for admins
- Role-based access control
- Secure service accounts for automation
- Centralized audit and access visibility

### Strategic Note
If this system becomes mission-critical and long-lived, expanding into:
- identity management
- device management
- security posture
- application governance

creates a natural bridge into broader **IT management services**, without forcing those decisions prematurely.

---

## Why This Phase Ordering Works

- Reduces risk by surfacing UI constraints early
- Avoids building a backend without a production UI
- Keeps ERP integration decoupled and non-blocking
- Leaves identity and IT expansion optional and strategic
- Aligns technical effort with real-world usage patterns

---

## Summary

This revised phase plan reflects a **product-first, system-minded approach**:
- build the intelligence
- ship a usable application
- integrate business systems afterward
- expand into identity/IT only when it creates leverage

It is intentionally modular and can adapt as organizational needs evolve.
