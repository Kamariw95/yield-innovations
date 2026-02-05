# Yield Innovations – Technical Notes (v0→v1) + “3‑Model Worst Case” Prep

This captures the system-design direction we discussed: **rules-driven decisioning with LLMs used as components** (extraction, scoring, narrative/PDF). It’s written to be copy-pasteable into your repo as a living architecture note.

---

## 1) North Star: deterministic core, probabilistic helpers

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
