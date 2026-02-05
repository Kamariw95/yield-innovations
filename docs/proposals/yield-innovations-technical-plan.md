# Technical Plan — Yield Innovations AI Recommendation System

This document provides a comprehensive technical blueprint for the Yield Innovations AI Recommendation System. It covers system architecture, implementation phases, technology choices, and operational requirements.

**Prepared by:** Essential
**Version:** 2.0
**Date:** January 2026

**v2.0 Changes:**
- Aligned phases with SOW (Pre-Launch 0-4, Post-Launch 5-6, Optional 7)
- Added Input Weighting Strategy (80-85% questionnaire, 15-20% soil test)
- Simplified soil test input for Phase 1 (manual entry of key values)
- Moved AI-powered soil parsing to Phase 5 (post-launch)
- Added Sprayer Ownership as critical first filter
- Added Pricing Approach section
- Updated knowledge base status with completed work
- Added Phase 7: Audio-to-Recommendation (optional)

---

## System Architecture Overview

### High-Level System Diagram

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                           CONSULTANT INTERFACE                               │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐        │
│  │   Mobile    │  │   Tablet    │  │   Desktop   │  │   Offline   │        │
│  │    PWA      │  │    PWA      │  │    PWA      │  │    Mode     │        │
│  └──────┬──────┘  └──────┬──────┘  └──────┬──────┘  └──────┬──────┘        │
└─────────┼────────────────┼────────────────┼────────────────┼────────────────┘
          │                │                │                │
          └────────────────┴────────────────┴────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                              API GATEWAY                                     │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │                    FastAPI Application                               │   │
│  │  ┌───────────┐  ┌───────────┐  ┌───────────┐  ┌───────────┐        │   │
│  │  │   Auth    │  │  Sessions │  │  Uploads  │  │    PDF    │        │   │
│  │  │ Endpoints │  │ Endpoints │  │ Endpoints │  │ Endpoints │        │   │
│  │  └───────────┘  └───────────┘  └───────────┘  └───────────┘        │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────────────┘
                                    │
                    ┌───────────────┼───────────────┐
                    ▼               ▼               ▼
┌─────────────────────┐  ┌─────────────────────┐  ┌─────────────────────┐
│    REDIS QUEUE      │  │     POSTGRES        │  │   OBJECT STORAGE    │
│  ┌───────────────┐  │  │  ┌───────────────┐  │  │  ┌───────────────┐  │
│  │  Job Queue    │  │  │  │    Users      │  │  │  │  Soil PDFs    │  │
│  │  Task Status  │  │  │  │   Sessions    │  │  │  │  Generated    │  │
│  │  Rate Limits  │  │  │  │   Audits      │  │  │  │    PDFs       │  │
│  └───────────────┘  │  │  │   Rules       │  │  │  │  Uploads      │  │
└─────────────────────┘  │  └───────────────┘  │  └───────────────────┘
                         └─────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                           WORKER CLUSTER                                     │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐             │
│  │   EXTRACTION    │  │    DECISION     │  │   NARRATIVE     │             │
│  │     WORKER      │  │     ENGINE      │  │     WORKER      │             │
│  │                 │  │                 │  │                 │             │
│  │  Soil PDF →     │  │  Rules +        │  │  Recommendation │             │
│  │  Structured     │  │  Thresholds +   │  │  → Branded PDF  │             │
│  │  JSON           │  │  LLM Scoring    │  │                 │             │
│  └────────┬────────┘  └────────┬────────┘  └────────┬────────┘             │
│           │                    │                    │                       │
│           └────────────────────┴────────────────────┘                       │
│                                │                                            │
│                                ▼                                            │
│                    ┌─────────────────────┐                                  │
│                    │    LLM PROVIDERS    │                                  │
│                    │  (OpenAI / Claude)  │                                  │
│                    └─────────────────────┘                                  │
└─────────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                          OBSERVABILITY                                       │
│  ┌───────────┐  ┌───────────┐  ┌───────────┐  ┌───────────┐                │
│  │  Grafana  │  │Prometheus │  │   Loki    │  │   Tempo   │                │
│  │(Dashboard)│  │ (Metrics) │  │  (Logs)   │  │ (Traces)  │                │
│  └───────────┘  └───────────┘  └───────────┘  └───────────┘                │
└─────────────────────────────────────────────────────────────────────────────┘
```

### Recommendation Pipeline Flow

**Phase 1 Pipeline (Pre-Launch):**
```
┌──────────────────────────────────────────────────────────────────────────────┐
│                     PHASE 1 RECOMMENDATION PIPELINE                           │
└──────────────────────────────────────────────────────────────────────────────┘

  ┌─────────┐    ┌─────────┐    ┌─────────┐    ┌─────────┐
  │  INPUT  │───▶│ FILTER  │───▶│ DECIDE  │───▶│GENERATE │
  │         │    │         │    │         │    │         │
  │Question-│    │ Sprayer │    │  Rules  │    │  PDF +  │
  │  naire  │    │  Check  │    │  + LLM  │    │Talking  │
  │+ Simple │    │+ Equip. │    │ Scoring │    │ Points  │
  │Soil Form│    │ Filter  │    │         │    │         │
  └─────────┘    └────┬────┘    └────┬────┘    └────┬────┘
                      │              │              │
                      ▼              ▼              ▼
                 ┌─────────┐   ┌─────────┐   ┌─────────┐
                 │eligible │   │rec_json │   │  Final  │
                 │products │   │ + trace │   │   PDF   │
                 └─────────┘   └─────────┘   └─────────┘
```

**Phase 5 Pipeline (Post-Launch - adds AI extraction):**
```
┌──────────────────────────────────────────────────────────────────────────────┐
│                     PHASE 5 SOIL EXTRACTION PIPELINE                          │
└──────────────────────────────────────────────────────────────────────────────┘

  ┌─────────┐    ┌─────────┐    ┌─────────┐
  │ UPLOAD  │───▶│ EXTRACT │───▶│ CONFIRM │───▶ (feeds into Phase 1 pipeline)
  │         │    │         │    │         │
  │Soil PDF │    │  Parse  │    │  User   │
  │ / Photo │    │  + AI   │    │ Review  │
  │         │    │ Vision  │    │(if low  │
  │         │    │         │    │confid.) │
  └─────────┘    └────┬────┘    └────┬────┘
                      │              │
                      ▼              ▼
                 ┌─────────┐   ┌─────────┐
                 │soil_json│   │confirmed│
                 │  + conf │   │  values │
                 └─────────┘   └─────────┘
```

**Confidence Gates:**
- Scoring confidence < 70% → Fall back to rule-based ordering
- Extraction confidence < 80% → Route to user confirmation (Phase 5 only)
- All outputs validated against Pydantic schemas

### Infrastructure Topology (DigitalOcean)

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         DIGITALOCEAN VPC                                     │
│                                                                              │
│  ┌─────────────────────────────────────────────────────────────────────┐    │
│  │                      PUBLIC SUBNET                                   │    │
│  │  ┌─────────────────┐              ┌─────────────────┐               │    │
│  │  │  Load Balancer  │              │   Spaces CDN    │               │    │
│  │  │   (optional)    │              │  (PDF delivery) │               │    │
│  │  └────────┬────────┘              └─────────────────┘               │    │
│  └───────────┼──────────────────────────────────────────────────────────┘    │
│              │                                                               │
│  ┌───────────┼──────────────────────────────────────────────────────────┐    │
│  │           ▼            PRIVATE SUBNET                                │    │
│  │  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐      │    │
│  │  │   API Droplet   │  │ Worker Droplet  │  │  Obs Droplet    │      │    │
│  │  │                 │  │                 │  │                 │      │    │
│  │  │  FastAPI + Auth │  │ Celery Workers  │  │ Grafana + Prom  │      │    │
│  │  │  2 vCPU / 4GB   │  │ 2 vCPU / 4GB    │  │ + Loki + Tempo  │      │    │
│  │  └────────┬────────┘  └────────┬────────┘  └─────────────────┘      │    │
│  │           │                    │                                     │    │
│  │           └──────────┬─────────┘                                     │    │
│  │                      ▼                                               │    │
│  │  ┌─────────────────────────────────────────────────────────────┐    │    │
│  │  │                   DATA LAYER                                 │    │    │
│  │  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐          │    │    │
│  │  │  │  Managed    │  │  Managed    │  │   Spaces    │          │    │    │
│  │  │  │  Postgres   │  │   Redis     │  │   Bucket    │          │    │    │
│  │  │  └─────────────┘  └─────────────┘  └─────────────┘          │    │    │
│  │  └─────────────────────────────────────────────────────────────┘    │    │
│  └──────────────────────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## Technical Philosophy

### Core Principles

**1. Deterministic Core, Probabilistic Helpers**

The recommendation engine prioritizes stability, testability, and auditability. LLMs are powerful but unpredictable—we use them as tools, not as the decision-maker.

| Layer | Role | Technology |
|-------|------|------------|
| **Deterministic** | Final product selection, rates, timing | Rules, thresholds, lookup tables |
| **Probabilistic** | Extraction, ranking assistance, narrative | LLMs with strict schemas |

**2. Schema-First Development**

Every data handoff is defined by a Pydantic schema. If it doesn't validate, it doesn't proceed.

- Extraction output → `SoilAnalysisSchema`
- Questionnaire input → `QuestionnaireSchema`
- Recommendation output → `RecommendationSchema`
- PDF sections → `NarrativeSectionSchema`

**3. Confidence Gates and Fallbacks**

No silent failures. Every probabilistic step has:
- A confidence score
- A threshold for human review
- A deterministic fallback

**4. Audit Everything**

Every recommendation run produces a trace that answers:
- What inputs were received?
- What decisions were made and why?
- Which models were called with what prompts?
- What outputs were generated?

**5. Own the Infrastructure**

No vendor lock-in. No Replit dependency. Full code ownership. Infrastructure defined in Terraform. Deployable anywhere.

### Input Weighting Strategy

Based on discovery sessions with the Yield Innovations sales team (Ryan McAllister, President):

| Input Source | Weight | Description |
|--------------|--------|-------------|
| **Questionnaire / Decision Tree** | 80-85% | What the farmer is doing now—equipment, products, practices |
| **Soil Test Data** | 15-20% | Organic matter, CEC, critical nutrient levels |

**Key Insight:**
> "Every sales call is slightly different... those are the things that take years to teach consultants."

The questionnaire captures 95% of what's needed for a recommendation. Soil test data provides validation and threshold-based product selection (e.g., >30% of fields below critical level → prioritize Kickstart Plus).

**Implementation Implication:**
- **Phase 1:** Focus on questionnaire/decision tree. Simple manual entry for soil test values (OM%, CEC, critical levels).
- **Phase 5 (Post-Launch):** Advanced AI-powered soil test parsing with multi-lab format support.

### Pricing Approach

The tool outputs agronomic recommendations—not pricing. Pricing negotiation remains with the salesperson.

| Component | Responsibility |
|-----------|----------------|
| **Tool outputs** | Best agronomic product + recommended rate |
| **Salesperson handles** | Price negotiation, volume adjustments |

**Key Constraints:**
- **MSRP is fixed:** Consultants can sell at or above MSRP, never below
- **Flexibility:** Adjust volume (2.5 gal instead of 3 gal), not unit price
- **Don't start with pricing:** Get the agronomic recommendation right first

**Example (from Ryan):**
> "Vitalized Gold is $30/acre. Farmer says he's spending $22 now. We could use 2.5 gallons instead of 3, add water, get him to his price point with the right product."

**Future Enhancement (Post-Launch):** Consultant-managed pricing within the system—allow consultants to adjust volumes and see price impact in real-time.

---

## Phase-by-Phase Implementation

### Phase 0: Foundations (Feb - Mar)

**Objective:** Establish infrastructure, ingest knowledge, and understand the existing system.

#### Week 1-2: Infrastructure Setup

| Task | Deliverable |
|------|-------------|
| Provision DigitalOcean resources | VPC, droplets, managed Postgres, Spaces bucket |
| Configure Terraform | `infra/terraform/` with all resources defined |
| Set up CI/CD | GitHub Actions → Docker build → deploy to droplets |
| Configure DNS | `app.yieldinnovations.com` (or similar) |
| Deploy observability stack | Grafana, Prometheus, Loki, Tempo running |

```
infra/
├── terraform/
│   ├── main.tf
│   ├── variables.tf
│   ├── droplets.tf
│   ├── database.tf
│   ├── spaces.tf
│   └── networking.tf
├── docker/
│   ├── docker-compose.yml
│   ├── docker-compose.prod.yml
│   └── Dockerfile
└── scripts/
    ├── deploy.sh
    └── backup.sh
```

#### Week 3-4: Knowledge Ingestion

| Task | Deliverable | Status |
|------|-------------|--------|
| Process video transcripts (25) | Searchable knowledge base | ✅ Complete |
| Scrape website product pages | Product details, TAPS methodology | ✅ Complete |
| Ingest product guide PDF | Structured product data | Pending (need access) |
| Document decision rules | `docs/RULES.md` with Ryan McAllister | Week 3-4 |
| Build product lookup tables | Equipment compatibility, crop constraints | Week 3-4 |

**Completed Knowledge Assets:**

| Source | Count | Location |
|--------|-------|----------|
| Product video transcripts | 25 | `data/transcripts/*.json` |
| Website product pages | 35+ | `data/website/*.md` |
| TAPS methodology (6 steps) | 6 | `data/website/taps-*.md` |
| Sample soil reports | 3 | `data/samples/` |

**Pending (Need Client Access):**
- Product guide PDF (full structured ingestion)
- Historical recommendation data
- Excel spreadsheet with calculations

#### Week 5-6: Replit Audit

| Task | Deliverable |
|------|-------------|
| Export Replit app to GitHub | Full codebase in monorepo |
| Document existing flows | User journeys, data models, API calls |
| Identify reusable components | UI components, business logic |
| Document gaps and tech debt | What needs rewriting vs. migration |

**Phase 0 Exit Criteria:**
- [ ] Infrastructure provisioned and accessible
- [ ] Observability dashboards showing system health
- [ ] Knowledge base populated and queryable
- [ ] Replit codebase documented with migration plan

---

### Phase 1: Recommendation Engine (Mar - May)

**Objective:** Build the core intelligence and production frontend.

#### Week 1-2: Application Foundation

| Task | Deliverable |
|------|-------------|
| FastAPI application skeleton | `apps/api/` with health checks, auth middleware |
| Database schema | Alembic migrations for users, sessions, audits |
| Worker framework | Celery + Redis for background jobs |
| Frontend scaffold | React/Next.js PWA shell |

```
apps/
├── api/
│   ├── main.py
│   ├── routers/
│   │   ├── auth.py
│   │   ├── sessions.py
│   │   ├── uploads.py
│   │   └── recommendations.py
│   ├── services/
│   │   ├── extraction.py
│   │   ├── decision_engine.py
│   │   └── pdf_generator.py
│   ├── models/
│   │   ├── user.py
│   │   ├── session.py
│   │   └── recommendation.py
│   └── schemas/
│       ├── soil.py
│       ├── questionnaire.py
│       └── recommendation.py
├── worker/
│   ├── tasks/
│   │   ├── extraction.py
│   │   ├── scoring.py
│   │   └── pdf.py
│   └── celery_app.py
└── web/
    ├── pages/
    ├── components/
    └── hooks/
```

#### Week 3-4: Questionnaire System

| Task | Deliverable |
|------|-------------|
| Dynamic form builder | Questionnaire UI with conditional logic |
| Equipment type selection | Dropdown with compatibility rules |
| Crop and field inputs | Acreage, crop type, soil conditions |
| Local context inputs | Disease pressure, fertilizer prices |

#### Week 5-6: Soil Test Input (Simplified)

| Task | Deliverable |
|------|-------------|
| Simple soil form | Manual entry for key values (no AI extraction) |
| Threshold logic | Product selection based on critical levels |
| Optional detail entry | Additional nutrient values if consultant has them |
| Validation rules | Sanity checks for entered values |

**Note:** Full AI-powered soil test parsing (PDF/photo upload) is deferred to **Phase 5** (post-launch). For Phase 1, consultants manually enter the key values they reference most often.

**Simplified Schema (Phase 1):**
```python
class SimpleSoilInput(BaseModel):
    """Key values that drive 15-20% of recommendation decisions."""

    # Primary decision drivers
    organic_matter_percent: Optional[float]  # >3% = medium-high productivity
    cec: Optional[float]                     # ≤5 = sandy, 15-20 = clay

    # Critical level assessment
    percent_fields_below_critical: Optional[float]  # >30% → Kickstart Plus

    # Optional: individual nutrients if available
    phosphorus_ppm: Optional[float]
    potassium_ppm: Optional[float]
    ph: Optional[float]

    # Context
    yield_goal: Optional[Literal["low", "medium", "high"]]
    notes: Optional[str]
```

**Threshold-Based Product Selection:**
| Metric | Threshold | Product Implication |
|--------|-----------|---------------------|
| % fields below critical | >30% | Prioritize **Kickstart Plus** |
| % fields below critical | <30% | Prioritize **Increase** |
| Organic Matter | <3% | Lower productivity expectations |
| CEC | ≤5 | Sandy soil, frequent application needed |

#### Week 7-8: Recommendation Engine

| Task | Deliverable |
|------|-------------|
| Rules engine | Product eligibility based on constraints |
| Threshold logic | Nutrient deficiency → product mapping |
| Scoring model (if needed) | LLM ranking of eligible candidates |
| Rate/timing calculator | Product-specific application guidance |

**Decision Flow:**
```
soil_json + questionnaire_json
        │
        ▼
┌───────────────────┐
│  SPRAYER CHECK    │  Critical filter: Do they spray themselves?
│  (First Filter)   │  If NO → eliminate YieldBuilder, LeafBond, Nanotech
└────────┬──────────┘
         │
         ▼
┌───────────────────┐
│  ELIGIBILITY      │  Filter by: equipment, crop, label restrictions
│  RULES            │
└────────┬──────────┘
         │
         ▼
┌───────────────────┐
│  THRESHOLD        │  Match nutrient levels to product needs
│  MATCHING         │
└────────┬──────────┘
         │
         ▼
┌───────────────────┐
│  CANDIDATE        │  If multiple options, score by fit
│  SCORING          │  (deterministic first, LLM if needed)
└────────┬──────────┘
         │
         ▼
┌───────────────────┐
│  RATE/TIMING      │  Calculate application rates and timing
│  CALCULATION      │
└────────┬──────────┘
         │
         ▼
    recommendation_json + rule_trace
```

**Critical Filters (Applied First):**

| Filter | Question | If NO | Exception |
|--------|----------|-------|-----------|
| **Sprayer Ownership** | "Do you do your own spraying?" | Eliminate: YieldBuilder family, LeafBond adjuvants, most Nanotech products | If neighbor/friend sprays (not competitor retailer) → can still sell |

This filter significantly narrows the product selection before any other logic runs. If the farmer uses a third-party retailer for spraying, they cannot purchase products that require spray application.

#### Week 9-10: PDF Generation & Testing

| Task | Deliverable |
|------|-------------|
| Narrative generation | LLM → section text (grounded in recommendation) |
| PDF renderer | HTML → PDF with Yield Innovations branding |
| Legacy customer testing | Validate against known-good recommendations |
| Accuracy tuning | Adjust rules and prompts based on feedback |

**Phase 1 Exit Criteria:**
- [ ] Consultant can complete questionnaire and enter soil test values
- [ ] Decision tree logic correctly filters products (including sprayer check)
- [ ] System generates accurate recommendations with talking points
- [ ] PDF output matches Yield Innovations branding
- [ ] 90%+ accuracy against legacy customer test set

---

### Phase 2: Quoting Integration (May - Jun)

**Objective:** Migrate Replit quoting logic and add authentication.

#### Week 1-2: Quoting Migration

| Task | Deliverable |
|------|-------------|
| Extract quoting logic from Replit | Documented business rules |
| Implement quoting module | `services/quoting.py` |
| Quote data model | Postgres tables for quotes |
| Quote → Recommendation flow | Seamless transition in UI |

#### Week 3-4: Authentication & Beta

| Task | Deliverable |
|------|-------------|
| Consultant authentication | Email/password or magic link |
| Session management | JWT tokens, refresh flow |
| Role-based access | Consultant vs. admin views |
| Beta testing | 3-5 consultants using real workflows |

**Phase 2 Exit Criteria:**
- [ ] Quoting functionality matches Replit app
- [ ] Consultants can log in and maintain sessions
- [ ] Beta feedback collected and prioritized

---

### Phase 3: Production Hardening (Jun - Jul)

**Objective:** Ensure system is stable, secure, and performant.

#### Week 1-2: Performance & Security

| Task | Deliverable |
|------|-------------|
| Performance profiling | Identify and fix bottlenecks |
| Caching strategy | Redis caching for repeated lookups |
| Security audit | OWASP top 10 review |
| Input validation hardening | All endpoints validated |

#### Week 3-4: Load Testing & Polish

| Task | Deliverable |
|------|-------------|
| Load testing | Simulate 50+ concurrent users |
| Error handling | Graceful failures, user-friendly messages |
| Edge case fixes | Handle malformed PDFs, unusual inputs |
| UI polish | Responsive design, accessibility |

**Phase 3 Exit Criteria:**
- [ ] System handles expected load without degradation
- [ ] No critical security vulnerabilities
- [ ] Error rates < 1% under normal operation

---

### Phase 4: Launch Preparation (Jul - Aug)

**Objective:** Prepare consultants and organization for go-live.

#### Week 1-2: Training Materials

| Task | Deliverable |
|------|-------------|
| User guide | Step-by-step documentation |
| Video walkthrough | Screen recording of key flows |
| FAQ document | Common questions and answers |
| Admin guide | System administration documentation |

#### Week 3-4: Consultant Onboarding

| Task | Deliverable |
|------|-------------|
| Onboarding sessions | Live training with consultants |
| Account provisioning | All 26 consultants with access |
| Support channel | Slack/email for questions |
| Feedback collection | Structured feedback mechanism |

#### Week 5-6: Final Preparations

| Task | Deliverable |
|------|-------------|
| Dress rehearsal | Full workflow with real data |
| Backup verification | Restore process tested |
| Runbook creation | Incident response procedures |
| Go-live checklist | Final verification before launch |

**Phase 4 Exit Criteria:**
- [ ] All consultants trained and have access
- [ ] Training materials complete and distributed
- [ ] Support processes in place
- [ ] Go/no-go decision made

---

### Phase 5: Advanced Soil Test Processing (Post-Launch, Q3/Q4 2026)

**Objective:** AI-powered parsing of soil test reports from multiple labs, replacing manual Excel-based processing.

**Key Pain Point:**
> Currently takes "an entire day" for one customer to manually process soil tests.
> Goal: Upload soil test photos → tool does all the math automatically.

| Week | Milestone | Deliverable |
|------|-----------|-------------|
| 1-2 | Document Understanding | Vision model pipeline for PDF/photo extraction |
| 3-4 | Multi-Format Support | Lab format detection, field normalization |
| 5-6 | Field Aggregation | Per-field analysis, averages, % below critical levels |
| 7-8 | Soil Summary Generation | Automated summary document (replaces Excel spreadsheet) |

#### Technical Components

| Component | Description |
|-----------|-------------|
| **Vision Model** | Claude/GPT-4 Vision for multimodal extraction |
| **Schema Validation** | Strict Pydantic schemas for extracted values |
| **Confidence Scoring** | Per-field confidence with user confirmation flow |
| **Lab Detection** | Identify lab format and apply appropriate parsing rules |

**Phase 5 Exit Criteria:**
- [ ] Soil reports from 3+ common lab formats successfully parsed
- [ ] Extraction accuracy > 90% on validated test set
- [ ] Automated soil summary matches manual calculation
- [ ] User confirmation flow for low-confidence extractions

---

### Phase 6: ERP Integration (Post-Launch, Q4 2026)

**Objective:** Connect approved quotes to AgVend for seamless order flow.

| Task | Deliverable |
|------|-------------|
| AgVend API investigation | Document available endpoints, auth, rate limits |
| Integration design | Order payload schema, product/customer mapping |
| Integration worker | Async export jobs with retry logic |
| Error handling | Failure notifications, manual retry UI |
| Approval → Order workflow | Quote approval triggers automatic export |

**Phase 6 Exit Criteria:**
- [ ] Approved quotes automatically sync to AgVend
- [ ] Order status visible in recommendation app
- [ ] Error rates < 0.1% for sync operations
- [ ] Manual retry available for failed syncs

---

### Phase 7: Audio-to-Recommendation (Optional, Future)

**Objective:** Enable hands-free recommendation capture during field visits.

| Capability | Description |
|------------|-------------|
| **Recording** | Voice memo capture during customer meetings |
| **Transcription** | Speech-to-text (Whisper or similar) |
| **Extraction** | Parse questionnaire answers from natural conversation |
| **Auto-populate** | Fill recommendation form without manual entry |

**Use Case:**
Consultant records conversation with farmer → system extracts acreage, equipment type, nitrogen approach, sprayer ownership, etc. → generates draft recommendation for review.

**Technical Considerations:**
- Requires robust speech recognition for agricultural terminology
- Privacy considerations for recorded conversations
- Review/edit step before finalizing recommendation

**Phase 7 Exit Criteria:**
- [ ] Accurate transcription of field conversations
- [ ] 80%+ of questionnaire fields auto-populated from audio
- [ ] Consultant review and correction workflow

---

## Technology Stack

### Backend

| Component | Technology | Rationale |
|-----------|------------|-----------|
| **API Framework** | FastAPI | Async, type-safe, excellent OpenAPI support |
| **Task Queue** | Celery + Redis | Reliable background job processing |
| **Database** | PostgreSQL | Robust, supports pgvector for future RAG |
| **ORM** | SQLAlchemy 2.0 | Type-safe, async support |
| **Migrations** | Alembic | Version-controlled schema changes |
| **Validation** | Pydantic v2 | Schema enforcement, serialization |

### Frontend

| Component | Technology | Rationale |
|-----------|------------|-----------|
| **Framework** | Next.js 14 | React with SSR, excellent DX |
| **Styling** | Tailwind CSS | Utility-first, consistent design |
| **State** | React Query | Server state management |
| **Forms** | React Hook Form | Performance, validation |
| **PWA** | next-pwa | Offline support, installable |

### Infrastructure

| Component | Technology | Rationale |
|-----------|------------|-----------|
| **Cloud** | DigitalOcean | Simple, cost-effective, predictable |
| **IaC** | Terraform | Reproducible infrastructure |
| **Containers** | Docker | Consistent deployments |
| **CI/CD** | GitHub Actions | Integrated with repo |
| **Secrets** | DO environment vars | Simple, secure for scale |

### AI/ML

**Key Principle:** LLMs are components, not decision-makers. The decision engine uses deterministic rules + thresholds. LLMs assist with extraction, ranking, and explanation—always bounded by strict schemas.

| Role | Use Case | Phase | Model Type | Notes |
|------|----------|-------|------------|-------|
| **Extraction** | Soil report parsing (PDF/photo) | Phase 5 | Multimodal (Claude/GPT-4 Vision) | Deferred to post-launch |
| **Scoring** | Rank candidates when rules tie | Phase 1 | Text reasoning (Claude/GPT-4) | Optional, deterministic fallback |
| **Narrative** | PDF text generation, talking points | Phase 1 | Long-form (Claude preferred) | Grounded in recommendation output |
| **Transcription** | Audio-to-text for field recording | Phase 7 | Speech (Whisper) | Optional phase |
| **Embeddings** | Future RAG implementation | TBD | OpenAI / Voyage | For knowledge base search |

**Model Selection Criteria:**
- **Claude:** Preferred for narrative generation (natural tone, follows brand guidelines)
- **GPT-4 Vision:** Strong alternative for multimodal extraction
- **Managed APIs:** Phase 1-4 uses managed APIs (no GPU infrastructure)
- **Self-hosting:** Evaluated post-launch if usage justifies cost

### Observability

| Component | Technology | Rationale |
|-----------|------------|-----------|
| **Dashboards** | Grafana | Industry standard, flexible |
| **Metrics** | Prometheus | Time-series, alerting |
| **Logs** | Loki | Log aggregation, Grafana native |
| **Traces** | Tempo | Distributed tracing |
| **Instrumentation** | OpenTelemetry | Vendor-neutral |

### External Services

| Component | Technology | Rationale |
|-----------|------------|-----------|
| **Email** | Resend | Simple API, great deliverability, generous free tier |
| **Error Tracking** | Sentry | Real-time error monitoring, stack traces |

---

## Email & Authentication Flows

### Email Service (Resend)

Resend handles all transactional email:
- Password reset
- Welcome emails
- Quote notifications
- System alerts

**Pricing:**
- Free tier: 3,000 emails/month (covers early usage)
- Pro: $20/month for 50,000 emails

### Password Reset Flow

```
┌──────────────────────────────────────────────────────────────────────────────┐
│                         PASSWORD RESET FLOW                                   │
└──────────────────────────────────────────────────────────────────────────────┘

  User                    API                     Database                Resend
   │                       │                         │                       │
   │  POST /auth/forgot    │                         │                       │
   │  {email}              │                         │                       │
   │──────────────────────▶│                         │                       │
   │                       │  Find user by email     │                       │
   │                       │────────────────────────▶│                       │
   │                       │                         │                       │
   │                       │  Generate reset token   │                       │
   │                       │  (expires in 1 hour)    │                       │
   │                       │────────────────────────▶│                       │
   │                       │                         │                       │
   │                       │  Send reset email       │                       │
   │                       │────────────────────────────────────────────────▶│
   │                       │                         │                       │
   │  200 OK               │                         │                       │
   │  "Check your email"   │                         │                       │
   │◀──────────────────────│                         │                       │
   │                       │                         │                       │
   │  Click link in email  │                         │                       │
   │  /reset?token=abc123  │                         │                       │
   │                       │                         │                       │
   │  POST /auth/reset     │                         │                       │
   │  {token, new_pass}    │                         │                       │
   │──────────────────────▶│                         │                       │
   │                       │  Verify token           │                       │
   │                       │  (not expired, unused)  │                       │
   │                       │────────────────────────▶│                       │
   │                       │                         │                       │
   │                       │  Update password        │                       │
   │                       │  Invalidate token       │                       │
   │                       │────────────────────────▶│                       │
   │                       │                         │                       │
   │  200 OK               │                         │                       │
   │  "Password updated"   │                         │                       │
   │◀──────────────────────│                         │                       │
```

### Implementation

#### Database Schema Addition

```python
class PasswordResetToken(Base):
    __tablename__ = "password_reset_tokens"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id"))
    token_hash: Mapped[str]  # Store hashed, not plain
    expires_at: Mapped[datetime]
    used_at: Mapped[Optional[datetime]] = mapped_column(default=None)
    created_at: Mapped[datetime] = mapped_column(default=func.now())
```

#### API Endpoints

```python
# POST /auth/forgot-password
class ForgotPasswordRequest(BaseModel):
    email: EmailStr

@router.post("/forgot-password")
async def forgot_password(request: ForgotPasswordRequest):
    user = await get_user_by_email(request.email)
    if user:
        token = secrets.token_urlsafe(32)
        token_hash = hashlib.sha256(token.encode()).hexdigest()

        await create_reset_token(
            user_id=user.id,
            token_hash=token_hash,
            expires_at=datetime.utcnow() + timedelta(hours=1)
        )

        await send_password_reset_email(
            to=user.email,
            reset_url=f"{settings.FRONTEND_URL}/reset-password?token={token}"
        )

    # Always return success (don't reveal if email exists)
    return {"message": "If an account exists, a reset link has been sent."}


# POST /auth/reset-password
class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str

@router.post("/reset-password")
async def reset_password(request: ResetPasswordRequest):
    token_hash = hashlib.sha256(request.token.encode()).hexdigest()

    reset_token = await get_valid_reset_token(token_hash)
    if not reset_token:
        raise HTTPException(400, "Invalid or expired reset token")

    await update_user_password(reset_token.user_id, request.new_password)
    await mark_token_used(reset_token.id)

    return {"message": "Password updated successfully"}
```

#### Resend Email Service

```python
# apps/api/services/email.py
import resend
from apps.api.config import settings

resend.api_key = settings.RESEND_API_KEY

async def send_password_reset_email(to: str, reset_url: str):
    await resend.Emails.send({
        "from": "Yield Innovations <noreply@yieldinnovations.com>",
        "to": to,
        "subject": "Reset your password",
        "html": f"""
            <h2>Password Reset Request</h2>
            <p>Click the link below to reset your password. This link expires in 1 hour.</p>
            <p><a href="{reset_url}">Reset Password</a></p>
            <p>If you didn't request this, you can safely ignore this email.</p>
        """
    })

async def send_welcome_email(to: str, name: str):
    await resend.Emails.send({
        "from": "Yield Innovations <noreply@yieldinnovations.com>",
        "to": to,
        "subject": "Welcome to Yield Innovations",
        "html": f"""
            <h2>Welcome, {name}!</h2>
            <p>Your account has been created. You can now log in and start generating recommendations.</p>
            <p><a href="{settings.FRONTEND_URL}/login">Log In</a></p>
        """
    })

async def send_quote_notification(to: str, quote_id: str, farmer_name: str):
    await resend.Emails.send({
        "from": "Yield Innovations <noreply@yieldinnovations.com>",
        "to": to,
        "subject": f"Quote ready for {farmer_name}",
        "html": f"""
            <h2>Quote Generated</h2>
            <p>A new quote has been generated for {farmer_name}.</p>
            <p><a href="{settings.FRONTEND_URL}/quotes/{quote_id}">View Quote</a></p>
        """
    })
```

### Email Templates

For production, use Resend's template system or a templating engine like Jinja2:

```
emails/
├── templates/
│   ├── base.html           # Common header/footer
│   ├── password_reset.html
│   ├── welcome.html
│   ├── quote_ready.html
│   └── recommendation_complete.html
└── service.py
```

### Configuration

```python
# Add to apps/api/config.py
class Settings(BaseSettings):
    # ... existing settings ...

    # Email (Resend)
    RESEND_API_KEY: str
    EMAIL_FROM: str = "Yield Innovations <noreply@yieldinnovations.com>"

    # Frontend URL (for email links)
    FRONTEND_URL: str = "https://app.yieldinnovations.com"
```

---

## Environment Strategy

### Overview

We use a progressive environment strategy that minimizes infrastructure costs during development while ensuring production readiness when needed.

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                        ENVIRONMENT PROGRESSION                               │
└─────────────────────────────────────────────────────────────────────────────┘

  ┌─────────────┐         ┌─────────────┐         ┌─────────────┐
  │     DEV     │────────▶│   STAGING   │────────▶│    PROD     │
  │   (Remote)  │         │  (Phase 3)  │         │  (Launch)   │
  └─────────────┘         └─────────────┘         └─────────────┘
        │                       │                       │
        ▼                       ▼                       ▼
  ┌─────────────┐         ┌─────────────┐         ┌─────────────┐
  │ Single      │         │ Production  │         │ Full HA     │
  │ droplet     │         │ mirror      │         │ setup       │
  │ All-in-one  │         │ Smaller SKU │         │ Load balanced│
  └─────────────┘         └─────────────┘         └─────────────┘
```

### Environment Details

| Environment | Purpose | When Created | Infrastructure |
|-------------|---------|--------------|----------------|
| **Development** | Active development, testing, iteration | Phase 0 (Feb) | Single droplet, all services co-located |
| **Staging** | Production mirror, final testing, consultant beta | Phase 3 (Jun) | Production topology, smaller SKUs |
| **Production** | Live system for all consultants | Phase 4 (Aug) | Full HA setup, load balanced |

### Development Environment (Phase 0-2)

Single remote droplet running all services:

```
┌─────────────────────────────────────────────────────────────────┐
│                    DEV DROPLET (4 vCPU / 8GB)                   │
│                                                                  │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │   FastAPI    │  │    Redis     │  │   Postgres   │          │
│  │   + Workers  │  │   (local)    │  │   (local)    │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
│                                                                  │
│  ┌──────────────┐  ┌──────────────┐                             │
│  │   Grafana    │  │    Nginx     │                             │
│  │   + Prom     │  │   (proxy)    │                             │
│  └──────────────┘  └──────────────┘                             │
│                                                                  │
│  DNS: dev.yieldinnovations.app                                   │
│  Access: Team only (IP allowlist or VPN)                        │
└─────────────────────────────────────────────────────────────────┘
```

**Why remote dev (not local):**
- Consistent environment across team
- No "works on my machine" issues
- Easier to share with stakeholders for feedback
- Closer to production from day 1
- LLM API keys stay server-side

### Staging Environment (Phase 3+)

Mirrors production topology with smaller resources:

```
┌─────────────────────────────────────────────────────────────────┐
│                      STAGING ENVIRONMENT                         │
│                                                                  │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │  API Droplet │  │   Worker     │  │     Obs      │          │
│  │  (2vCPU/4GB) │  │  (2vCPU/4GB) │  │  (2vCPU/4GB) │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
│                                                                  │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │   Managed    │  │   Managed    │  │    Spaces    │          │
│  │   Postgres   │  │    Redis     │  │    Bucket    │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
│                                                                  │
│  DNS: staging.yieldinnovations.app                              │
│  Access: Team + beta consultants                                │
└─────────────────────────────────────────────────────────────────┘
```

### Production Environment (Launch)

Full high-availability setup:

```
┌─────────────────────────────────────────────────────────────────┐
│                     PRODUCTION ENVIRONMENT                       │
│                                                                  │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │                    Load Balancer                         │   │
│  └───────────────────────────┬─────────────────────────────┘   │
│                              │                                   │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │  API Droplet │  │  API Droplet │  │   Worker x2  │          │
│  │      #1      │  │      #2      │  │              │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
│                                                                  │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │   Managed    │  │   Managed    │  │    Spaces    │          │
│  │   Postgres   │  │    Redis     │  │   + CDN      │          │
│  │  (HA tier)   │  │  (HA tier)   │  │              │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
│                                                                  │
│  DNS: app.yieldinnovations.com                                  │
│  Access: All consultants                                        │
└─────────────────────────────────────────────────────────────────┘
```

### Environment Configuration

Each environment uses the same codebase with environment-specific configuration:

```
.env.development     # Dev environment variables
.env.staging         # Staging environment variables
.env.production      # Production environment variables
```

| Variable | Dev | Staging | Prod |
|----------|-----|---------|------|
| `DATABASE_URL` | Local Postgres | Managed Postgres (small) | Managed Postgres (HA) |
| `REDIS_URL` | Local Redis | Managed Redis | Managed Redis (HA) |
| `LOG_LEVEL` | DEBUG | INFO | WARNING |
| `SENTRY_ENABLED` | false | true | true |
| `LLM_RATE_LIMIT` | Low | Medium | Full |

---

## Data Models & Schemas

### Database Schema (PostgreSQL)

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                           DATABASE SCHEMA                                    │
└─────────────────────────────────────────────────────────────────────────────┘

  ┌─────────────┐       ┌─────────────┐       ┌─────────────┐
  │    users    │       │  sessions   │       │   audits    │
  ├─────────────┤       ├─────────────┤       ├─────────────┤
  │ id (PK)     │──┐    │ id (PK)     │──┐    │ id (PK)     │
  │ email       │  │    │ user_id(FK) │◀─┘    │ session_id  │◀─┐
  │ password    │  │    │ status      │       │ step        │  │
  │ role        │  │    │ created_at  │       │ input       │  │
  │ created_at  │  │    │ updated_at  │       │ output      │  │
  └─────────────┘  │    └─────────────┘       │ model_id    │  │
                   │           │              │ tokens      │  │
                   │           │              │ latency_ms  │  │
                   │           ▼              │ created_at  │  │
                   │    ┌─────────────┐       └─────────────┘  │
                   │    │soil_reports │              ▲         │
                   │    ├─────────────┤              │         │
                   │    │ id (PK)     │              │         │
                   │    │ session_id  │──────────────┴─────────┘
                   │    │ file_path   │
                   │    │ extracted   │
                   │    │ confidence  │
                   │    │ confirmed   │
                   │    └─────────────┘
                   │           │
                   │           ▼
                   │    ┌─────────────┐       ┌─────────────┐
                   │    │questionnaire│       │recommendations│
                   │    ├─────────────┤       ├─────────────┤
                   │    │ id (PK)     │       │ id (PK)     │
                   │    │ session_id  │       │ session_id  │
                   │    │ equipment   │       │ products    │
                   │    │ crop_type   │       │ rates       │
                   │    │ acreage     │       │ timing      │
                   │    │ conditions  │       │ rule_trace  │
                   │    │ ...         │       │ pdf_path    │
                   │    └─────────────┘       └─────────────┘
                   │                                 │
                   │                                 ▼
                   │                          ┌─────────────┐
                   │                          │   quotes    │
                   │                          ├─────────────┤
                   │                          │ id (PK)     │
                   │                          │ rec_id (FK) │
                   │                          │ line_items  │
                   │                          │ total       │
                   │                          │ status      │
                   │                          │ approved_at │
                   └─────────────────────────▶│ approved_by │
                                              └─────────────┘
```

### Pydantic Schemas

#### User & Authentication

```python
class UserBase(BaseModel):
    email: EmailStr
    role: Literal["consultant", "admin"] = "consultant"

class UserCreate(UserBase):
    password: str

class User(UserBase):
    id: UUID
    created_at: datetime

    class Config:
        from_attributes = True

class TokenPair(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
```

#### Soil Analysis

```python
class ConfidenceValue(BaseModel, Generic[T]):
    value: T
    confidence: float  # 0.0 - 1.0
    source: Optional[str] = None  # "extracted" | "confirmed" | "default"

class SoilAnalysis(BaseModel):
    lab_name: Optional[str] = None
    sample_date: Optional[date] = None
    sample_id: Optional[str] = None

    # Primary nutrients
    ph: ConfidenceValue[float]
    organic_matter: ConfidenceValue[float]  # percentage
    phosphorus: ConfidenceValue[float]      # ppm
    potassium: ConfidenceValue[float]       # ppm

    # Secondary nutrients
    calcium: ConfidenceValue[float]         # ppm
    magnesium: ConfidenceValue[float]       # ppm
    sulfur: ConfidenceValue[float]          # ppm

    # Micronutrients
    zinc: ConfidenceValue[float]            # ppm
    manganese: ConfidenceValue[float]       # ppm
    iron: ConfidenceValue[float]            # ppm
    copper: ConfidenceValue[float]          # ppm
    boron: ConfidenceValue[float]           # ppm

    # Soil properties
    cec: ConfidenceValue[float]             # meq/100g
    base_saturation: dict[str, ConfidenceValue[float]]

    # Metadata
    requires_confirmation: bool = False
    extraction_model: Optional[str] = None
    extracted_at: Optional[datetime] = None

class SoilReportUpload(BaseModel):
    session_id: UUID
    file_type: Literal["pdf", "image"]

class SoilReportResponse(BaseModel):
    id: UUID
    session_id: UUID
    analysis: SoilAnalysis
    requires_confirmation: bool
    confidence_summary: dict[str, float]
```

#### Questionnaire

```python
class EquipmentType(str, Enum):
    IN_FURROW = "in_furrow"
    TWO_BY_TWO = "2x2"
    Y_DROP = "y_drop"
    FOLIAR = "foliar"
    BROADCAST = "broadcast"

class CropType(str, Enum):
    CORN = "corn"
    SOYBEANS = "soybeans"
    WHEAT = "wheat"
    # ... additional crops

class Questionnaire(BaseModel):
    session_id: UUID

    # Equipment
    equipment_types: list[EquipmentType]

    # Crop info
    crop_type: CropType
    acreage: float
    previous_crop: Optional[CropType] = None

    # Conditions
    disease_pressure: Literal["low", "medium", "high"]
    soil_conditions: Optional[str] = None

    # Economics
    budget_per_acre: Optional[float] = None
    local_fertilizer_prices: Optional[dict[str, float]] = None

    # Current products
    current_products: Optional[list[str]] = None

    # Notes
    additional_notes: Optional[str] = None
```

#### Recommendation

```python
class ProductRecommendation(BaseModel):
    product_id: str
    product_name: str
    category: str  # "in_furrow", "2x2", "foliar", etc.
    rate: float
    rate_unit: str
    timing: str
    rationale: str
    confidence: float

class RecommendationResult(BaseModel):
    id: UUID
    session_id: UUID

    # Products
    products: list[ProductRecommendation]

    # Summary
    total_cost_per_acre: float

    # Traceability
    rule_trace: dict  # Which rules fired
    scoring_model: Optional[str] = None
    scoring_confidence: Optional[float] = None

    # Output
    pdf_path: Optional[str] = None
    narrative_sections: dict[str, str]

    # Metadata
    created_at: datetime
    processing_time_ms: int

class RecommendationRunRequest(BaseModel):
    session_id: UUID
    force_rerun: bool = False

class RecommendationStatus(BaseModel):
    session_id: UUID
    status: Literal["pending", "extracting", "deciding", "generating", "complete", "failed"]
    current_step: Optional[str] = None
    progress_percent: int
    error_message: Optional[str] = None
```

#### Quote

```python
class QuoteLineItem(BaseModel):
    product_id: str
    product_name: str
    quantity: float
    unit: str
    unit_price: float
    total_price: float

class Quote(BaseModel):
    id: UUID
    recommendation_id: UUID
    session_id: UUID

    line_items: list[QuoteLineItem]
    subtotal: float
    tax: Optional[float] = None
    total: float

    status: Literal["draft", "sent", "approved", "rejected", "expired"]
    approved_at: Optional[datetime] = None
    approved_by: Optional[UUID] = None

    valid_until: date
    notes: Optional[str] = None

    created_at: datetime
    updated_at: datetime
```

---

## API Endpoint Specification (Full Contracts)

### Authentication

#### POST `/auth/login`

Authenticate a consultant and receive tokens.

**Request:**
```json
{
  "email": "consultant@example.com",
  "password": "secure_password"
}
```

**Response (200):**
```json
{
  "access_token": "eyJ...",
  "refresh_token": "eyJ...",
  "token_type": "bearer",
  "expires_in": 3600
}
```

**Errors:**
- `401`: Invalid credentials
- `403`: Account disabled

---

#### POST `/auth/refresh`

Refresh an expired access token.

**Request:**
```json
{
  "refresh_token": "eyJ..."
}
```

**Response (200):**
```json
{
  "access_token": "eyJ...",
  "token_type": "bearer",
  "expires_in": 3600
}
```

---

#### GET `/auth/me`

Get current authenticated user.

**Response (200):**
```json
{
  "id": "uuid",
  "email": "consultant@example.com",
  "role": "consultant",
  "created_at": "2026-02-01T00:00:00Z"
}
```

---

### Sessions

#### POST `/sessions`

Create a new recommendation session.

**Request:**
```json
{
  "farmer_name": "John Smith",
  "farm_name": "Smith Family Farms",
  "notes": "Optional notes"
}
```

**Response (201):**
```json
{
  "id": "uuid",
  "user_id": "uuid",
  "farmer_name": "John Smith",
  "farm_name": "Smith Family Farms",
  "status": "created",
  "created_at": "2026-02-15T10:30:00Z"
}
```

---

#### POST `/sessions/{id}/soil`

Upload a soil report for extraction.

**Request:** `multipart/form-data`
- `file`: PDF or image file

**Response (202):**
```json
{
  "id": "uuid",
  "session_id": "uuid",
  "status": "processing",
  "message": "Soil report uploaded, extraction started"
}
```

---

#### GET `/sessions/{id}/soil`

Get extracted soil analysis.

**Response (200):**
```json
{
  "id": "uuid",
  "session_id": "uuid",
  "analysis": {
    "ph": {"value": 6.5, "confidence": 0.95},
    "organic_matter": {"value": 3.2, "confidence": 0.88},
    "phosphorus": {"value": 45, "confidence": 0.92},
    ...
  },
  "requires_confirmation": true,
  "low_confidence_fields": ["organic_matter"]
}
```

---

#### POST `/sessions/{id}/soil/confirm`

Confirm or correct extracted values.

**Request:**
```json
{
  "confirmed_values": {
    "organic_matter": 3.4
  },
  "confirmation_notes": "Corrected OM from lab report"
}
```

**Response (200):**
```json
{
  "id": "uuid",
  "status": "confirmed",
  "analysis": { ... }
}
```

---

#### POST `/sessions/{id}/questionnaire`

Submit questionnaire answers.

**Request:**
```json
{
  "equipment_types": ["in_furrow", "2x2"],
  "crop_type": "corn",
  "acreage": 500,
  "disease_pressure": "medium",
  "budget_per_acre": 50.00
}
```

**Response (200):**
```json
{
  "id": "uuid",
  "session_id": "uuid",
  "status": "complete",
  "validated": true
}
```

---

#### POST `/sessions/{id}/run`

Execute the recommendation pipeline.

**Request:**
```json
{
  "force_rerun": false
}
```

**Response (202):**
```json
{
  "session_id": "uuid",
  "job_id": "uuid",
  "status": "queued",
  "message": "Recommendation pipeline started"
}
```

---

#### GET `/sessions/{id}/status`

Get pipeline execution status.

**Response (200):**
```json
{
  "session_id": "uuid",
  "status": "generating",
  "current_step": "narrative_generation",
  "progress_percent": 75,
  "steps_completed": ["extraction", "decision", "scoring"],
  "estimated_remaining_seconds": 30
}
```

---

#### GET `/sessions/{id}/recommendation`

Get the recommendation result.

**Response (200):**
```json
{
  "id": "uuid",
  "session_id": "uuid",
  "products": [
    {
      "product_id": "yi-001",
      "product_name": "Yield Plus Starter",
      "category": "in_furrow",
      "rate": 3.0,
      "rate_unit": "gal/acre",
      "timing": "At planting",
      "rationale": "Recommended based on low phosphorus levels..."
    }
  ],
  "total_cost_per_acre": 42.50,
  "pdf_url": "/sessions/{id}/pdf",
  "created_at": "2026-02-15T11:00:00Z"
}
```

---

#### GET `/sessions/{id}/pdf`

Download the generated PDF recommendation.

**Response (200):** `application/pdf`

---

### Quotes

#### POST `/sessions/{id}/quote`

Generate a quote from a recommendation.

**Request:**
```json
{
  "valid_days": 30,
  "notes": "Discount applied for early order"
}
```

**Response (201):**
```json
{
  "id": "uuid",
  "recommendation_id": "uuid",
  "line_items": [...],
  "total": 21250.00,
  "status": "draft",
  "valid_until": "2026-03-15"
}
```

---

#### POST `/sessions/{id}/quote/approve`

Approve a quote (triggers order if Phase 5 active).

**Request:**
```json
{
  "approved": true,
  "signature": "base64_signature_image",
  "notes": "Approved by farm manager"
}
```

**Response (200):**
```json
{
  "id": "uuid",
  "status": "approved",
  "approved_at": "2026-02-20T14:30:00Z",
  "order_submitted": true,  // Only if ERP integration active
  "order_id": "agvend-order-123"
}
```

---

## Infrastructure as Code

### Terraform Structure

```
infra/
└── terraform/
    ├── main.tf              # Provider config, backend
    ├── variables.tf         # Input variables
    ├── outputs.tf           # Output values
    ├── environments/
    │   ├── dev.tfvars
    │   ├── staging.tfvars
    │   └── prod.tfvars
    ├── modules/
    │   ├── networking/
    │   │   ├── main.tf      # VPC, firewalls
    │   │   ├── variables.tf
    │   │   └── outputs.tf
    │   ├── compute/
    │   │   ├── main.tf      # Droplets
    │   │   ├── variables.tf
    │   │   └── outputs.tf
    │   ├── database/
    │   │   ├── main.tf      # Managed Postgres
    │   │   ├── variables.tf
    │   │   └── outputs.tf
    │   ├── storage/
    │   │   ├── main.tf      # Spaces buckets
    │   │   ├── variables.tf
    │   │   └── outputs.tf
    │   └── dns/
    │       ├── main.tf      # DNS records
    │       ├── variables.tf
    │       └── outputs.tf
    └── scripts/
        ├── init.sh          # Initialize backend
        └── apply.sh         # Apply with correct vars
```

### Example: Main Configuration

```hcl
# main.tf
terraform {
  required_version = ">= 1.5.0"

  required_providers {
    digitalocean = {
      source  = "digitalocean/digitalocean"
      version = "~> 2.0"
    }
  }

  backend "s3" {
    endpoint                    = "nyc3.digitaloceanspaces.com"
    bucket                      = "yield-terraform-state"
    key                         = "terraform.tfstate"
    region                      = "us-east-1"  # Required but ignored
    skip_credentials_validation = true
    skip_metadata_api_check     = true
  }
}

provider "digitalocean" {
  token = var.do_token
}

# Networking
module "networking" {
  source      = "./modules/networking"
  environment = var.environment
  region      = var.region
}

# Compute
module "compute" {
  source      = "./modules/compute"
  environment = var.environment
  region      = var.region
  vpc_id      = module.networking.vpc_id
  ssh_keys    = var.ssh_keys

  api_size    = var.api_droplet_size
  worker_size = var.worker_droplet_size
}

# Database
module "database" {
  source      = "./modules/database"
  environment = var.environment
  region      = var.region
  vpc_id      = module.networking.vpc_id

  db_size     = var.db_size
}

# Storage
module "storage" {
  source      = "./modules/storage"
  environment = var.environment
  region      = var.region
}
```

### Example: Compute Module

```hcl
# modules/compute/main.tf
resource "digitalocean_droplet" "api" {
  count    = var.api_count
  name     = "yield-${var.environment}-api-${count.index + 1}"
  size     = var.api_size
  image    = "docker-20-04"
  region   = var.region
  vpc_uuid = var.vpc_id
  ssh_keys = var.ssh_keys

  tags = ["yield", var.environment, "api"]

  user_data = templatefile("${path.module}/cloud-init.yaml", {
    environment = var.environment
  })
}

resource "digitalocean_droplet" "worker" {
  count    = var.worker_count
  name     = "yield-${var.environment}-worker-${count.index + 1}"
  size     = var.worker_size
  image    = "docker-20-04"
  region   = var.region
  vpc_uuid = var.vpc_id
  ssh_keys = var.ssh_keys

  tags = ["yield", var.environment, "worker"]
}

resource "digitalocean_loadbalancer" "api" {
  count  = var.environment == "production" ? 1 : 0
  name   = "yield-${var.environment}-lb"
  region = var.region

  forwarding_rule {
    entry_port     = 443
    entry_protocol = "https"
    target_port    = 8000
    target_protocol = "http"
    certificate_name = var.cert_name
  }

  healthcheck {
    port     = 8000
    protocol = "http"
    path     = "/health"
  }

  droplet_ids = digitalocean_droplet.api[*].id
}
```

### Environment Variables

```hcl
# environments/dev.tfvars
environment = "development"
region      = "nyc3"

api_count       = 1
api_droplet_size = "s-2vcpu-4gb"

worker_count       = 0  # Co-located with API in dev
worker_droplet_size = "s-2vcpu-4gb"

db_size = "db-s-1vcpu-1gb"

# environments/prod.tfvars
environment = "production"
region      = "nyc3"

api_count       = 2
api_droplet_size = "s-2vcpu-4gb"

worker_count       = 2
worker_droplet_size = "s-2vcpu-4gb"

db_size = "db-s-2vcpu-4gb"
```

---

## Application Configuration

### Docker Compose (Development)

```yaml
# docker-compose.yml
version: "3.8"

services:
  api:
    build:
      context: .
      dockerfile: Dockerfile
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://yield:yield@db:5432/yield
      - REDIS_URL=redis://redis:6379/0
      - SPACES_ENDPOINT=${SPACES_ENDPOINT}
      - SPACES_KEY=${SPACES_KEY}
      - SPACES_SECRET=${SPACES_SECRET}
      - OPENAI_API_KEY=${OPENAI_API_KEY}
      - ANTHROPIC_API_KEY=${ANTHROPIC_API_KEY}
      - JWT_SECRET=${JWT_SECRET}
      - ENVIRONMENT=development
    volumes:
      - ./apps:/app/apps
      - ./packages:/app/packages
    depends_on:
      - db
      - redis
    command: uvicorn apps.api.main:app --host 0.0.0.0 --port 8000 --reload

  worker:
    build:
      context: .
      dockerfile: Dockerfile
    environment:
      - DATABASE_URL=postgresql://yield:yield@db:5432/yield
      - REDIS_URL=redis://redis:6379/0
      - SPACES_ENDPOINT=${SPACES_ENDPOINT}
      - SPACES_KEY=${SPACES_KEY}
      - SPACES_SECRET=${SPACES_SECRET}
      - OPENAI_API_KEY=${OPENAI_API_KEY}
      - ANTHROPIC_API_KEY=${ANTHROPIC_API_KEY}
      - ENVIRONMENT=development
    volumes:
      - ./apps:/app/apps
      - ./packages:/app/packages
    depends_on:
      - db
      - redis
    command: celery -A apps.worker.celery_app worker --loglevel=info

  db:
    image: postgres:15
    environment:
      - POSTGRES_USER=yield
      - POSTGRES_PASSWORD=yield
      - POSTGRES_DB=yield
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"

  # Observability (optional in dev)
  grafana:
    image: grafana/grafana:latest
    ports:
      - "3001:3000"
    volumes:
      - grafana_data:/var/lib/grafana
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=admin

volumes:
  postgres_data:
  grafana_data:
```

### Docker Compose (Production)

```yaml
# docker-compose.prod.yml
version: "3.8"

services:
  api:
    image: ${REGISTRY}/yield-api:${VERSION}
    restart: always
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=${DATABASE_URL}
      - REDIS_URL=${REDIS_URL}
      - SPACES_ENDPOINT=${SPACES_ENDPOINT}
      - SPACES_KEY=${SPACES_KEY}
      - SPACES_SECRET=${SPACES_SECRET}
      - OPENAI_API_KEY=${OPENAI_API_KEY}
      - ANTHROPIC_API_KEY=${ANTHROPIC_API_KEY}
      - JWT_SECRET=${JWT_SECRET}
      - SENTRY_DSN=${SENTRY_DSN}
      - ENVIRONMENT=production
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3
    deploy:
      resources:
        limits:
          memory: 2G
        reservations:
          memory: 1G
    logging:
      driver: "json-file"
      options:
        max-size: "10m"
        max-file: "3"

  worker:
    image: ${REGISTRY}/yield-api:${VERSION}
    restart: always
    environment:
      - DATABASE_URL=${DATABASE_URL}
      - REDIS_URL=${REDIS_URL}
      - SPACES_ENDPOINT=${SPACES_ENDPOINT}
      - SPACES_KEY=${SPACES_KEY}
      - SPACES_SECRET=${SPACES_SECRET}
      - OPENAI_API_KEY=${OPENAI_API_KEY}
      - ANTHROPIC_API_KEY=${ANTHROPIC_API_KEY}
      - SENTRY_DSN=${SENTRY_DSN}
      - ENVIRONMENT=production
    command: celery -A apps.worker.celery_app worker --loglevel=warning --concurrency=4
    deploy:
      resources:
        limits:
          memory: 4G
        reservations:
          memory: 2G
    logging:
      driver: "json-file"
      options:
        max-size: "10m"
        max-file: "3"
```

### Dockerfile

```dockerfile
# Dockerfile
FROM python:3.11-slim as base

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY apps/ ./apps/
COPY packages/ ./packages/

# Production stage
FROM base as production

ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

# Run as non-root user
RUN useradd -m -u 1000 appuser
USER appuser

EXPOSE 8000

CMD ["uvicorn", "apps.api.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### FastAPI Application Structure

```python
# apps/api/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from apps.api.routers import auth, sessions, admin
from apps.api.middleware import RequestIDMiddleware, TimingMiddleware
from apps.api.config import settings
from apps.api.db import init_db

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await init_db()
    yield
    # Shutdown

app = FastAPI(
    title="Yield Innovations Recommendation API",
    version="1.0.0",
    lifespan=lifespan,
)

# Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(RequestIDMiddleware)
app.add_middleware(TimingMiddleware)

# Routers
app.include_router(auth.router, prefix="/auth", tags=["auth"])
app.include_router(sessions.router, prefix="/sessions", tags=["sessions"])
app.include_router(admin.router, prefix="/admin", tags=["admin"])

@app.get("/health")
async def health_check():
    return {"status": "healthy", "version": "1.0.0"}
```

### Configuration Management

```python
# apps/api/config.py
from pydantic_settings import BaseSettings
from functools import lru_cache

class Settings(BaseSettings):
    # Environment
    ENVIRONMENT: str = "development"
    DEBUG: bool = False

    # Database
    DATABASE_URL: str

    # Redis
    REDIS_URL: str

    # Storage
    SPACES_ENDPOINT: str
    SPACES_KEY: str
    SPACES_SECRET: str
    SPACES_BUCKET: str = "yield-uploads"

    # Auth
    JWT_SECRET: str
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # LLM Providers
    OPENAI_API_KEY: str = ""
    ANTHROPIC_API_KEY: str = ""

    # Extraction
    EXTRACTION_MODEL: str = "gpt-4-vision-preview"
    EXTRACTION_CONFIDENCE_THRESHOLD: float = 0.8

    # Scoring
    SCORING_MODEL: str = "claude-3-sonnet"
    SCORING_CONFIDENCE_THRESHOLD: float = 0.7

    # Narrative
    NARRATIVE_MODEL: str = "claude-3-sonnet"

    # Observability
    SENTRY_DSN: str = ""
    LOG_LEVEL: str = "INFO"

    # CORS
    CORS_ORIGINS: list[str] = ["http://localhost:3000"]

    class Config:
        env_file = ".env"
        case_sensitive = True

@lru_cache()
def get_settings() -> Settings:
    return Settings()

settings = get_settings()
```

---

## Reference Sections

The following sections provide detailed technical specifications referenced throughout this plan.

---

## Section A — Core System Architecture Details

### North Star: deterministic core, probabilistic helpers

**Goal:** keep the **final recommendation choices** as stable, testable, and auditable as possible.

- **Deterministic**: rules/thresholds + product constraints (equipment compatibility, label restrictions, crop constraints, etc.)
- **Probabilistic** (LLMs): extract facts from messy docs, help rank options when rules aren’t sufficient, and generate readable explanations/PDF text.

Even in the “worst case” (LLMs needed for extraction + scoring + PDF), you still keep:
- strict schemas for inputs/outputs  
- confidence gates and fallbacks  
- audit logs (why the system did what it did)

---

## 2) Service layout (FastAPI + workers)

You can start as a **single FastAPI service** with background workers and later split into services.

### Core components
1. **API / Backend (FastAPI)**
   - Auth (consultants)
   - Uploads: soil PDF/photo, questionnaire answers, optional audio
   - Orchestrates pipeline steps
   - Returns: recommendation JSON + generated PDF

2. **Extraction Worker**
   - Soil report PDF/photo → structured JSON (nutrients, units, flags)
   - Emits confidence per field

3. **Decision Engine**
   - Rules + lookup tables + thresholds
   - Produces: eligible products + rates/timing ranges + rule trace
   - (If needed) calls scoring LLM to rank among eligible candidates

4. **Narrative/PDF Worker**
   - Takes the structured recommendation output
   - Generates narrative sections
   - Renders a branded PDF (HTML→PDF or similar)

5. **Storage**
   - Postgres: users, sessions, questionnaires, rec history, rule versions, audit trails
   - Object store: uploads + generated PDFs (S3-compatible works great)
   - Optional: Vector store (if/when you add RAG)

### Pipeline (high level)
1) Upload soil + questionnaire  
2) Extract soil_json (with confidence)  
3) If low confidence → “confirm/correct” UI step  
4) Decision engine → recommendation_json + trace  
5) LLM → narrative sections (bounded to the chosen products)  
6) PDF render → final PDF + archive

---

## 3) “3 models” worst-case world (what they do)

If you need LLMs for:
- **Document extraction**
- **Probabilistic scoring**
- **PDF narrative generation**

…then you can treat them as three *roles* (they can be 3 distinct models, or 1–2 models used in different modes).

### Model A — Document extraction (multimodal / vision-capable)
**Input:** soil report PDFs/photos  
**Output:** strict JSON schema (soil metrics + units + lab/provider if possible)  
**Key needs:** multimodal (vision + text), strong structured output reliability.

**Why separate:** extraction is a precision task; you want strict JSON, field-level confidence, and retry logic.

### Model B — Scoring / ranking (text reasoning, constrained)
**Input:** soil_json + questionnaire_json + candidate_products (from rules)  
**Output:** ranked list + short justification + uncertainty/confidence  
**Key needs:** consistent reasoning, ability to follow constraints (“choose only from candidates”), stable outputs.

**Important:** This model should **not invent products**. It ranks among allowed candidates.

### Model C — Narrative/PDF generation (long-form writing, grounded)
**Input:** recommendation_json + soil summary + optional retrieved citations  
**Output:** sections: summary, justification, product breakdown, rates/timing, cost estimate notes, disclaimers  
**Key needs:** coherent long-form writing; brand tone; safe compliance; formatting.

**Important:** It should only narrate what was already decided. No new products.

---

## 4) Infra: what “ideal” looks like (vendor-agnostic)

### A. Compute
- **Web/API**: 1–2 app servers (autoscale)
- **Workers**: background queue consumers (extraction + pdf gen can be heavy)
- **GPU**: only if you self-host models. If you use managed LLM APIs, you don’t need GPUs.

### B. Queue (strongly recommended)
Use a queue to avoid blocking the app:
- Redis + RQ/Celery
- Or RabbitMQ
- Or DO Managed Kafka (overkill early)

### C. Storage
- Postgres (managed)
- S3-compatible object storage for PDFs/images + generated PDFs
- Optional vector DB (pgvector in Postgres is often enough)

### D. Observability / auditing
- Store **inputs, outputs, and traces** (rule_trace + LLM prompts/versions + model IDs)
- Add per-field extraction confidence
- Add redaction for PII if needed

---

## 5) DigitalOcean vs “because they’re on O365”

Being on Microsoft 365 **does not force Azure**. The real decision points are:

### DigitalOcean is fine when:
- You want speed, simplicity, cost control
- You’re okay with standard SaaS auth (or you can still do Entra ID auth from DO)
- You’re using managed LLM APIs (OpenAI/others) so GPU isn’t required

### Azure becomes attractive when:
- You want **Entra ID / SSO** to be first-class and easy
- You want **Azure OpenAI** for enterprise/security posture and “Microsoft ecosystem” alignment
- You want easier compliance narratives (some orgs just prefer Azure if they’re already Microsoft-heavy)

**Note:** You can still do Entra ID (Azure AD) SSO while hosting the app on DO. Auth and hosting don’t have to be the same cloud.

---

## 6) Two implementation modes (choose early)

### Mode 1 — Managed LLM APIs (fastest to ship)
- Model A/B/C are API calls
- No GPUs to manage
- Best for Sept deadline and iteration

### Mode 2 — Self-host open-source models (more ops)
- You’ll need GPU instances (and redundancy)
- Model serving layer (vLLM, TGI, Triton, etc.)
- Better cost control at scale **if** usage is high and stable
- More work + risk for Sept

---

## 7) Practical “Sept-safe” guardrails (even in the 3-model world)

- **Schema-first**: every model output must validate (Pydantic). Retry if invalid.
- **Confidence gates**:
  - extraction confidence below threshold → user confirm step
  - scoring confidence below threshold → default rule-based ordering
- **Product allowlist**: scoring and narrative can only reference product IDs provided by the decision engine.
- **Audit log**: store model version + prompts + outputs + rule_trace.

---

## 8) What we’d add next in the repo
Suggested files:
- `docs/ARCHITECTURE.md` (this document)
- `docs/DATA-CONTRACTS.md` (schemas for soil/questionnaire/recommendation)
- `docs/PIPELINE.md` (step-by-step job flow + queue design)
- `docs/EVAL.md` (standardized test set + eval harness)

---

## 9) Open questions for Friday (to determine extraction complexity)
- How many labs/providers produce soil reports?
- Are there 2–3 common formats, or is it highly variable?
- PDFs vs photos/scans frequency?
- Which fields are “must-have” vs “nice-to-have”?
- Can we get 20–50 sample reports ASAP?

---

## 10) Quick summary
Worst case: **3 model roles** (extraction, scoring, narrative) + strong orchestration + validation + fallbacks.  
Infra: FastAPI + queue + workers + Postgres + object storage + audit trail.  
Cloud choice: DO is fine; Azure is attractive for Entra/Azure OpenAI alignment, but not required.


---

## Section 2 — Worst-Case “3-Model” Architecture (Extraction + Scoring + Narrative)

# Yield Innovations — “Worst Case 3‑Model” Architecture + Deployment Checklist + Cost Drivers (DigitalOcean)

This note assumes the **highest-complexity** scenario:
- You need an LLM/VLM for **soil document extraction**
- You need a (constrained) LLM for **probabilistic ranking/scoring**
- You need an LLM for **narrative/PDF generation**
- (Optional later) audio → text adds a 4th model role (STT), but not required to ship Sept v1.

The goal is still **minimum variability**:
- strict schemas everywhere
- candidate allowlists
- confidence gates + fallback paths
- full audit traces

---

## 0) Topology at a glance

**Client (PWA/Web)**  
→ **FastAPI API** (auth + orchestration)  
→ **Queue** (Redis)  
→ **Workers** (Extraction / Scoring / PDF)  
→ **Postgres** (data + audit)  
→ **Spaces** (uploads + generated PDFs)  
→ **LLM Providers** (Model A/B/C via API)  
→ (Optional) **Vector store** (pgvector in Postgres)

---

## 1) The 3 model roles (worst-case)

### Model A — Extraction (Vision-capable)
**Input:** soil report PDF/photo  
**Output:** `soil_json` (strict schema) + `field_confidence` + `units_normalized`

**Contract requirements**
- Output must validate against schema (Pydantic)
- Include per-field confidence
- Include “unknown/missing” explicitly
- Return “requires_user_confirmation: true” when confidence is low

**Failure behavior**
- If schema invalid → retry with stricter instruction
- If still invalid → route to “Confirm extracted values” UI

---

### Model B — Scoring/Ranking (Constrained reasoning)
**Input:** `soil_json` + `questionnaire_json` + `eligible_candidates` (from rules)  
**Output:** ranked candidates + explanation + confidence

**Guardrails**
- May only choose from `eligible_candidates` product IDs
- Must output JSON with `ranked_product_ids` + `confidence` + `top_reasons`
- Must cite which inputs triggered which reasons (at least loosely)

**Failure behavior**
- If confidence < threshold → default to deterministic ordering rules

---

### Model C — Narrative/PDF generation (Grounded writing)
**Input:** `recommendation_json` (final) + `soil_summary` + (optional) retrieved product snippets  
**Output:** doc sections (markdown/html) ready for PDF renderer

**Guardrails**
- Must not introduce new product IDs
- Must not change rates/timing
- Must include required disclaimers/standard language blocks
- Output sections in a stable order for the renderer

**Failure behavior**
- If model output invalid → regenerate section-by-section

---

## 2) Suggested implementation pattern (FastAPI + jobs)

### API endpoints (minimal set)
- `POST /sessions` → create recommendation session
- `POST /sessions/{id}/soil` → upload soil report (PDF/photo)
- `POST /sessions/{id}/questionnaire` → submit questionnaire JSON
- `POST /sessions/{id}/run` → enqueue pipeline jobs
- `GET  /sessions/{id}/status` → job progress
- `GET  /sessions/{id}/pdf` → final PDF download

### Job graph (recommended)
1. `extract_soil(session_id)`  
2. `validate_or_confirm(session_id)` (UI step only if needed)  
3. `run_rules(session_id)` → eligible candidates + trace  
4. `score_candidates(session_id)` (optional, only when needed)  
5. `compose_recommendation(session_id)` → final recommendation_json  
6. `generate_narrative(session_id)`  
7. `render_pdf(session_id)`  

**Tip:** keep steps separate so you can rerun only what changed.

---

## 3) DigitalOcean reference architecture

### A) Compute
**Option 1 (fastest): App Platform**
- 1 web service (FastAPI)
- 1 worker service (same codebase, different process type)

Pros: simple deploys + autoscaling knobs  
Cons: less control; can be pricier at scale; background worker patterns require care

**Option 2 (more control): Droplets**
- 1–2 droplets for API (behind a load balancer)
- 1 droplet for workers (can scale horizontally later)

Pros: predictable; easy to tune; cheaper at low scale  
Cons: more ops (deploys, monitoring)

### B) Queue
- **Managed Redis** (preferred) or self-host Redis on droplet

### C) DB
- **Managed PostgreSQL**
- Enable **pgvector** extension if doing RAG later (or now)

### D) Object storage
- **Spaces** for:
  - uploaded soil PDFs/photos
  - generated recommendation PDFs
  - (optional) extracted JSON snapshots for audit

### E) Networking/Security
- DO VPC
- App → DB/Redis private network
- Spaces via signed URLs
- Secrets via DO App Platform env vars or a secrets manager (Vault later)

---

## 4) “Up-front” DigitalOcean cost planning (known line items)

> NOTE: DO pricing changes over time. Treat these as planning placeholders and verify in DO console before finalizing.

### Baseline (MVP / Pilot)
Assume: 26 consultants, low concurrent usage, managed LLM APIs.

**Compute**
- API: 1 small droplet (2 vCPU / 2GB) or App Platform equivalent  
- Workers: 1 small droplet (2 vCPU / 2GB) — may need more CPU if PDF gen is heavy

**Data**
- Managed Postgres: small tier
- Redis: small tier (or self-host)

**Storage**
- Spaces: minimal (uploads + PDFs)

**Ballpark monthly DO-only (excluding LLM API usage)**
- Compute: $24–$48
- Managed Postgres: $15–$30
- Redis: $15–$30 (or $0 if self-host)
- Spaces: ~$5–$10 (depends on storage + egress)
- Load balancer: ~$12 (optional early)

**Planning range:** **~$60–$140/mo** (DO infra only)

---

### Growth (100 consultants, higher concurrency)
Main infra changes:
- scale workers horizontally
- bump DB tier
- add load balancer + second API instance
- consider separate “pdf worker” pool

**Planning range:** **~$150–$400/mo** (DO infra only)

---

## 5) The hidden cost drivers (what actually moves the bill)

### DO-side drivers
- **PDF generation** CPU time (wkhtmltopdf/playwright printing can be spiky)
- **Upload size** (soil reports + images) + egress for PDF downloads
- DB growth (sessions, audits, transcripts, rule versions)

### LLM-side drivers (usually biggest)
- Extraction model calls (especially multimodal)
- Re-tries for invalid JSON
- Narrative generation token volume (PDFs are long)
- Scoring calls per session

---

## 6) Guardrails to control LLM costs
- Do not call scoring model when rules have a clear winner
- Cache extraction results per upload hash
- Use section-by-section generation for PDF narrative (avoid regenerating everything)
- Use smaller/cheaper model for scoring, larger only for narrative if needed
- Enforce max tokens and consistent section templates

---

## 7) Azure vs DO (in this exact “3-model” setup)

### Choose DO when:
- speed and cost matter most
- you’re comfortable with managed LLM APIs outside of Azure
- you can still use Entra ID for seesion auth (SSO) even if hosted on DO

### Choose Azure when:
- procurement/compliance needs “Microsoft story”
- you want **Azure OpenAI** specifically
- you want deeper integration with Entra policies/conditional access
- you expect enterprise governance requirements

**Key point:** O365 does **not** require Azure hosting. Identity can be Entra either way.

---

## 8) Deployment checklist (Sept-safe)

### Repo structure
- `apps/api` (FastAPI)
- `apps/worker` (Celery/RQ workers, or same codebase with different entrypoint)
- `packages/schemas` (Pydantic models)
- `packages/rules` (rule engine)
- `docs/` (architecture + runbooks)

### Environment variables (minimum)
- DB URL
- Redis URL
- Spaces keys + bucket names
- LLM provider keys
- Model IDs for A/B/C
- Auth config (Entra app IDs, redirect URLs)
- Feature flags (enable_scoring_model, enable_rag)

### Operational needs
- migrations (Alembic)
- structured logging (request id + session id)
- tracing job status and failures
- per-session audit log table
- retries with backoff for all model calls

---

## 9) Next steps for pricing (what to do before Friday)
1) Decide “Droplets vs App Platform” preference
2) Decide “Managed Redis vs self-host”
3) Estimate:
   - avg soil report size (MB)
   - avg sessions/day
   - concurrency during peak
4) Pick default DO SKU set for MVP and write it into the SOW appendix

---

## 10) Quick DO “starter bill of materials” (recommended)
**MVP**
- 1× API droplet: 2 vCPU / 2GB
- 1× Worker droplet: 2 vCPU / 2GB
- Managed Postgres: small
- Managed Redis: small (or self-host)
- Spaces: 1 bucket
- Optional: load balancer (add once you have >1 API instance)

**Scale**
- Add 1–3 worker droplets
- Add second API instance + load balancer
- Increase DB tier
- Add separate PDF worker pool if needed

---

## 11) What I’d validate in Friday’s meeting (to reduce risk)
- Soil report variability (formats/providers)
- “must-have” soil fields for recommendations
- Whether they can articulate hard constraints vs “gut feel”
- Whether “flow chart” can be made deterministic
- How often consultants need offline/low-bandwidth operation



---

## Section 3 — Observability Architecture (Grafana / Prometheus / Loki / Tempo)

# Yield Innovations — Observability Architecture (Grafana / Prometheus / Loki / Tempo)

This document describes the **self-hosted observability stack** used to eliminate manual log inspection and provide end-to-end visibility for recommendation runs.

Stack:
- Grafana (dashboards, alerts, trace/log UI)
- Prometheus (metrics)
- Loki (logs)
- Promtail (log shipping)
- Tempo (distributed tracing)
- OpenTelemetry (instrumentation)

All components are **open source** and self-hosted.

---

## 1) Observability goals

For any recommendation run, the system must answer:
- Did the run succeed or fail?
- Which step failed (extraction / scoring / PDF)?
- How long did each step take?
- Which model calls were made and retried?
- What confidence was produced?
- What PDF was generated?

This is achieved via **correlated logs, metrics, and traces**.

---

## 2) Deployment topology

Recommended:
- **Separate observability droplet** (`yield-obs-01`)
- API + workers run on application droplet(s)

Why separate:
- Prevent PDF rendering or extraction from starving observability
- Stable log ingestion and dashboards
- Easier capacity planning

---

## 3) Components and responsibilities

### Grafana
- Central UI
- Dashboards for API, workers, queue depth
- Log search (via Loki)
- Trace inspection (via Tempo)
- Alerting (Slack/email)

### Prometheus
- Scrapes metrics from:
  - FastAPI (`/metrics`)
  - Workers
  - Redis (optional)
  - Node exporter
- Stores time-series metrics

### Loki
- Stores structured application logs
- Indexed by labels:
  - `service`
  - `environment`
  - `session_id`
  - `run_id`
  - `step`

### Promtail
- Runs on each droplet
- Tails Docker logs
- Ships logs to Loki

### Tempo
- Stores traces
- Receives spans from OpenTelemetry SDKs
- Enables trace → log correlation in Grafana

---

## 4) Correlation strategy (critical)

Standard fields across system:
- `session_id` — business session
- `run_id` — pipeline execution
- `trace_id` — observability trace
- `job_id` — queue job

These must appear in:
- logs
- trace attributes
- database tables

This enables:
- DB → Grafana trace lookup
- trace → logs → metrics navigation

---

## 5) OpenTelemetry instrumentation

### FastAPI
- Middleware creates root span per request
- Adds attributes:
  - `session_id`
  - `consultant_id`
- Exports spans to Tempo

### Workers
- Each job = span
- Each pipeline step = child span
- Each model call = nested span

### Model calls
Capture:
- model name
- provider
- latency
- token counts (if available)
- retries

---

## 6) Metrics to track

### API
- request count
- p50 / p95 latency
- error rate

### Workers
- jobs processed
- job failure rate
- step duration (extract / score / pdf)

### Queue
- queue depth
- job wait time

### System
- CPU
- memory
- disk usage

---

## 7) Log structure (JSON)

Every log line should include:
```json
{
  "level": "info",
  "service": "worker",
  "session_id": "...",
  "run_id": "...",
  "step": "extract_soil",
  "message": "Extraction completed",
  "duration_ms": 1832
}
```

---

## 8) Retention policy (initial)

- Logs: 7–14 days
- Traces: 7–14 days
- Metrics: 30 days

Retention enforced via Loki and Tempo config.

---

## 9) Security considerations

- Grafana not publicly exposed
- Access via VPN or IP allowlist
- Basic auth or SSO
- Secrets via env vars

---

## 10) Operational checklist

- [ ] OpenTelemetry SDK configured
- [ ] Prometheus scraping verified
- [ ] Loki receiving logs
- [ ] Tempo receiving traces
- [ ] Grafana dashboards imported
- [ ] Alerts configured


---

## Section 4 — Infrastructure & Observability Cost Breakdown (DigitalOcean)

# Yield Innovations — Observability Cost Breakdown (DigitalOcean)

This document estimates the **monthly cost** of the observability stack and related infrastructure.

All costs exclude LLM API usage.

---

## 1) Observability infrastructure

### Observability droplet
- 2 vCPU / 4GB RAM
- Runs: Grafana, Prometheus, Loki, Tempo, Promtail

Estimated cost:
- **$24–$48 / month**

---

## 2) Storage costs

### Logs + traces
- 7–14 day retention
- Stored on droplet disk or attached volume

Estimated:
- 50–100GB disk
- **$5–$10 / month** (if using volume)

---

## 3) Application infrastructure (context)

### App + worker droplet
- 2 vCPU / 4GB RAM
- API + workers + Redis (local)

Estimated:
- **$24 / month**

### Managed Postgres
- Basic tier

Estimated:
- **$15–$30 / month**

### Spaces (uploads + PDFs)
- Low storage + egress

Estimated:
- **$5–$10 / month**

---

## 4) Total monthly infrastructure estimate

### MVP (low usage)

| Component | Monthly Cost |
|---------|---------------|
| App + worker droplet | $24 |
| Observability droplet | $24–$48 |
| Managed Postgres | $15–$30 |
| Spaces | $5–$10 |
| Backups / volumes | $5–$15 |
| **Total** | **~$75–$125** |

---

### Growth (higher usage)

| Component | Monthly Cost |
|---------|---------------|
| 2 API droplets | $48 |
| 2–3 worker droplets | $48–$72 |
| Observability droplet | $48 |
| Managed Postgres (mid tier) | $30–$60 |
| Managed Redis | $30–$60 |
| Spaces | $10–$20 |
| Load balancer | $12 |
| **Total** | **~$175–$300+** |

---

## 5) Cost control levers

- Reduce log verbosity
- Shorten retention window
- Archive old logs to Spaces
- Disable tracing for non-critical endpoints
- Sample traces (not 100%)

---

## 6) Proposal-ready summary

**Observability (self-hosted):**
- Open-source stack (Grafana, Prometheus, Loki, Tempo)
- 1 small droplet
- Expected cost: **$25–$50 / month**
- Eliminates manual log inspection
- Provides auditable recommendation traces

This cost scales slowly and predictably.


---

## Section 5 — Application Stack Cost Summary (DigitalOcean)

This section summarizes **expected monthly DigitalOcean infrastructure costs** for the application stack itself, excluding LLM API usage.

### MVP / September Launch (Low Concurrency)

| Component | Estimated Monthly Cost |
|---------|-------------------------|
| API + Worker Droplet (2 vCPU / 4GB) | $24 |
| Managed PostgreSQL (Basic Tier) | $15–$30 |
| Redis (local initially) | $0 |
| Spaces (uploads + PDFs) | $5–$10 |
| Backups / Volumes | $5–$15 |
| Observability Droplet | $24–$48 |
| **Total Estimated Monthly Cost** | **$75–$125** |

---

### Growth / Scale (Higher Concurrency, 50–100+ Consultants)

| Component | Estimated Monthly Cost |
|---------|-------------------------|
| 2× API Droplets | $48 |
| 2–3× Worker Droplets | $48–$72 |
| Managed PostgreSQL (Mid Tier) | $30–$60 |
| Managed Redis | $30–$60 |
| Spaces (increased usage) | $10–$20 |
| Load Balancer | $12 |
| Observability Droplet | $48 |
| Backups / Volumes | $10–$25 |
| **Total Estimated Monthly Cost** | **$175–$300+** |

---

### Notes
- All infrastructure costs are **predictable and fixed** month-to-month.
- LLM API usage is billed separately and scales with usage.
- Observability tooling is fully open-source and self-hosted.
- Costs can be reduced by lowering retention, consolidating workers, or deferring managed Redis.

---

## Section 6 — Key Technical Guarantees

- Deterministic recommendation logic with auditable rule traces
- Probabilistic models constrained by schemas and allowlists
- End-to-end observability for every recommendation run
- No hard dependency on a single cloud vendor
- Infrastructure fully defined via Terraform and Docker Compose

---

## Section 7 — Future Expansion Opportunities

The platform is designed to grow with Yield Innovations. The following enhancements can be added incrementally as the business scales and new needs emerge.

### Recommendation System Enhancements

| Enhancement | Description | When to Consider |
|-------------|-------------|------------------|
| **Self-hosted models** | Migrate from managed LLM APIs to self-hosted open-source models for cost control at scale | When monthly LLM API costs exceed infrastructure savings threshold |
| **RAG for product knowledge** | Add retrieval-augmented generation to pull from product guides, research papers, and training materials dynamically | When product catalog grows or recommendations need deeper context |
| **Feedback learning loop** | Capture consultant corrections and use them to improve extraction accuracy and recommendation quality over time | After 3-6 months of production usage |
| **Audio intake** | Allow consultants to speak farmer requirements instead of filling questionnaires; speech-to-text + structured extraction | When field usability feedback indicates demand |
| **Advanced scoring models** | Fine-tune scoring models on historical recommendation data to improve ranking accuracy | When sufficient labeled data is available |
| **Multi-crop / multi-field support** | Extend recommendations to handle multiple fields or crop rotations in a single session | When consultants request batch workflows |

### Consultant Platform Enhancements

| Enhancement | Description | When to Consider |
|-------------|-------------|------------------|
| **Custom branding** | Allow consultants or dealer groups to white-label PDFs and the app with their own logos and colors | When consultants request co-branded materials |
| **Farmer management** | Add CRM-like features: farmer profiles, recommendation history, contact info, notes | When consultants want to track relationships over time |
| **Offline mode** | Full offline support with sync when connectivity returns (PWA with local storage) | When low-bandwidth field use becomes a pain point |
| **Consultant analytics** | Dashboard showing each consultant's usage, recommendation volume, conversion rates | When management wants visibility into consultant activity |
| **Native mobile app** | iOS/Android apps for deeper device integration (camera, notifications, offline) | When PWA limitations become a blocker |
| **Dealer portal** | Separate view for dealer managers to see aggregate activity across their consultants | When dealer network structure requires it |

### Integration Enhancements

| Enhancement | Description | When to Consider |
|-------------|-------------|------------------|
| **Additional ERP systems** | Integrate with other ERPs beyond AgVend | When Yield Innovations acquires or partners with companies on different systems |
| **Precision ag platforms** | Push recommendations to platforms like Climate FieldView, John Deere Operations Center | When consultants request seamless data flow to equipment |
| **Soil lab integrations** | Direct API connections to soil labs for automatic report ingestion | When lab partnerships are established |

### Identity & IT Platform Expansion

| Enhancement | Description | When to Consider |
|-------------|-------------|------------------|
| **Microsoft Entra ID SSO** | Single sign-on for internal Yield Innovations staff | When consultant base grows and identity management becomes overhead |
| **Role-based access control** | Granular permissions (admin, manager, consultant, read-only) | When organizational hierarchy requires it |
| **Audit and compliance reporting** | Exportable logs for compliance, data retention policies | When enterprise customers or regulations require it |

---

### Engagement Model for Future Work

Future enhancements can be scoped and priced as:
- **Feature sprints** (2-4 week focused efforts)
- **Retainer engagements** (ongoing development hours per month)
- **Discovery projects** (research and planning for larger initiatives)

Essential is positioned to support Yield Innovations as the platform evolves, with full context on the architecture, codebase, and business requirements.

---

## Section 8 — Summary for Stakeholders

This architecture:
- Supports rapid consultant scaling without proportional headcount growth
- Keeps infrastructure costs low and predictable
- Enables future automation (audio intake, learning from feedback, ranking models)
- Provides enterprise-grade auditability and debugging without enterprise overhead
- Is designed to expand incrementally as business needs evolve

This appendix should be reviewed alongside the Statement of Work and may be updated iteratively as the system evolves.
