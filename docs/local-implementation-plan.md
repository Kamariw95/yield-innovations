# Yield Innovations — Local System Implementation Plan

**Goal:** `docker-compose up` → submit questionnaire via API → get recommendation JSON + branded PDF back.

---

## Phase 1: Fix Infrastructure & Dependencies

- Add missing deps via `uv add`: `anthropic`, `alembic`, `weasyprint`, `jinja2`, `python-multipart`, `httpx`, `structlog`
- Fix Celery worker: create `app/workers/celery_app.py` with Redis broker config, re-export from `__init__.py`
- Mount `./data`, `./json`, `./assets` volumes in `docker-compose.yml`
- Create `.env` from `.env.example`
- Create `.gitignore` (`.env`, `.venv/`, `venv/`, `__pycache__/`, `.DS_Store`, `generated/`)
- Verify `docker-compose up --build` starts cleanly

## Phase 2: Database Models & Migrations

- Create `app/db/` with SQLAlchemy base, session factory, `get_db` dependency
- Define models (all with UUID PKs, JSONB for flexible data):
  - `users` — email, password_hash, role (nullable user_id on sessions for local dev, no auth yet)
  - `sessions` — farmer_name, farm_name, status
  - `questionnaires` — session_id FK, data (JSONB)
  - `soil_reports` — session_id FK, data (JSONB)
  - `recommendations` — session_id FK, products (JSONB), rule_trace (JSONB), narrative_sections, pdf_path, scoring_confidence
  - `audits` — session_id FK, run_id, step, input/output (JSONB), model_id, tokens, latency
- Set up Alembic, generate initial migration
- Create `scripts/entrypoint.sh` (runs `alembic upgrade head` then starts uvicorn)

## Phase 3: Pydantic Schemas _(parallel with Phase 2)_

- `app/schemas/questionnaire.py` — `QuestionnaireInput` with enums for crop type, equipment, sprayer ownership, nitrogen approach/type, disease pressure, fungicide details, soybean fields
- `app/schemas/soil.py` — `SimpleSoilInput` (OM%, CEC, % fields below critical, P/K ppm, pH)
- `app/schemas/recommendation.py` — `ProductRecommendation` (product, rate, timing, rationale, confidence, talking points) and `RecommendationOutput`
- `app/schemas/session.py` — `SessionCreate`, `SessionResponse`, `RecommendationRunRequest`

## Phase 4: Knowledge Base Loader _(parallel with Phases 2 & 3)_

- `app/knowledge/product_catalog.py` — `ProductCatalog` class that loads at startup:
  - `data/knowledge/products.json` (~40 products with slug, category, crops, application_type, rates, what/why/how)
  - `data/knowledge/product-lookup.json` (quick reference)
  - `json/yi-educational-content.json` (talking points by product family)
- Indexes by slug, category, crop, application_type
- Methods: `get_by_slug()`, `get_by_crop()`, `get_eligible_products()`, `get_talking_points()`
- Singleton instance exported from `app/knowledge/__init__.py`
- Add `knowledge_base_dir` and related paths to `app/config.py`

## Phase 5: Decision Engine _(depends on Phases 3 & 4)_

This is the core. Pipeline: `INPUT → SPRAYER CHECK → ELIGIBILITY → THRESHOLDS → SCORING → RATES → recommendation_json`

- `app/engine/filters.py` — Sprayer filter (eliminates foliar/adjuvant/nanotech if third-party retailer; neighbor/friend exception) + equipment filter (no in-furrow equip → no in-furrow products, etc.)
- `app/engine/eligibility.py` — Crop filter (product must list the farmer's crop)
- `app/engine/thresholds.py` — Soil threshold rules (>30% below critical → Kickstart Plus; ≤30% → NKreaSe; OM <3% flag; CEC ≤5 sandy flag)
- `app/engine/scorer.py` — Score remaining candidates per application slot (in-furrow, 2x2, foliar, sidedress). Deterministic scoring; if confidence <70% → fallback to rule-based ordering
- `app/engine/rates.py` — Pull rates/timing from product catalog, generate rationale strings
- `app/engine/pipeline.py` — `RecommendationPipeline` orchestrator, returns `(recommendations, rule_trace)`

## Phase 6: LLM Service _(depends on Phase 3, parallel with Phase 5)_

- `app/services/llm.py` — `LLMService` wrapping `anthropic` SDK (direct API calls)
  - `generate_talking_points()` — 3-5 points per product grounded in product data
  - `generate_narrative_sections()` — executive summary, per-category sections, soil summary, TAPS alignment
- `app/services/prompts.py` — Prompt templates referencing YI brand voice, TAPS methodology, what/why/how structure
- **Graceful degradation:** If `LLM_API_KEY` is empty, fall back to static text from product `what`/`why` fields. System works without an API key.

## Phase 7: API Routes _(depends on Phases 2-5)_

- `app/api/routes/sessions.py` — `POST /sessions/`, `GET /sessions/{id}`, `POST /sessions/{id}/questionnaire`, `POST /sessions/{id}/soil`
- `app/api/routes/recommendations.py` — `POST /sessions/{id}/run` (synchronous for local dev), `GET /sessions/{id}/recommendation`, `GET /sessions/{id}/pdf`
- `app/api/routes/products.py` — `GET /products/`, `GET /products/{slug}` (catalog browsing/debug)
- Register routers in `app/main.py`, add CORS middleware, startup event for catalog init

**Key decision:** Run pipeline synchronously in the API process for local dev. No Celery routing needed yet.

## Phase 8: PDF Generation _(depends on Phases 3 & 6, parallel with Phase 7)_

- `app/pdf/templates/recommendation.html` — Jinja2 template with header/logo, farmer info, product table, per-category sections, soil summary, TAPS alignment, footer
- `app/pdf/templates/base.css` — Reuse CSS from `scripts/generate_pdfs.py` (brand colors, typography)
- `app/pdf/generator.py` — `PDFGenerator` using weasyprint (HTML→PDF, no browser binary needed in Docker)
- Generated PDFs saved to `generated/` directory, path stored on recommendation record

## Phase 9: Celery Workers _(enhancement, not blocking local MVP)_

- Wire up `app/workers/tasks/recommendation.py` with the full pipeline as a background task
- Add `?async=true` option to `/run` endpoint for optional Celery dispatch
- Default remains synchronous for local dev

## Phase 10: Integration Testing & Verification

- `tests/fixtures/` — sample questionnaire (500 acre corn farmer, in-furrow + 2x2, owns sprayer, sidedress 28%) and sample soil data
- `tests/test_pipeline.py` — Unit test the engine pipeline directly (sprayer filter, equipment filter, crop filter, scoring)
- `tests/test_api.py` — Full API flow: create session → submit questionnaire → submit soil → run → verify recommendation → download PDF
- `scripts/test_local.py` — Standalone script that hits the API with httpx for quick manual verification
- `docker-compose up --build` → run tests → verify PDF output

---

## Dependency Graph

```
Phase 1 (infra fix)
  ├── Phase 2 (database)      ─┐
  ├── Phase 3 (schemas)        ├── Phase 5 (engine) ──┐
  └── Phase 4 (knowledge)     ─┘                      │
                                   Phase 6 (LLM)  ────┤
                                                       ├── Phase 7 (API routes)
                                                       ├── Phase 8 (PDF gen)
                                                       │
                                                       ├── Phase 9 (Celery, optional)
                                                       └── Phase 10 (testing)
```

Phases 2, 3, 4 can all run in parallel. Phases 5 and 6 can run in parallel. Phases 7 and 8 can run in parallel.

---

## Verification

Once complete, the end-to-end test is:

```bash
docker-compose up --build
# Then from another terminal:
python scripts/test_local.py
```

This should:
1. Create a session
2. Submit a corn farmer questionnaire (owns sprayer, has in-furrow + 2x2, sidedress nitrogen)
3. Submit soil data (OM 3.5%, CEC 12, 25% below critical)
4. Run the recommendation pipeline
5. Print the recommended products with rates and timing
6. Download the branded PDF to `generated/test-recommendation.pdf`

---

## Phase 11: Competitor-Aware Recommendations (Future)

**Goal:** Shift from "recommend from scratch" to "upgrade what they have" — capturing the 85% of Ryan's process.

### 11.1 Questionnaire Enhancement

Add conditional "what are you using?" questions after each capability question:

```
Current flow:
  "Do you sidedress?" → Yes/No

New flow:
  "Do you sidedress?" → Yes
    → "What do you use for sidedress?"
      → [Thio-Sul] [ATS] [Just UAN] [Other: ___]
```

Schema additions:
- `current_in_furrow_product: str | None`
- `current_2x2_product: str | None`
- `current_sidedress_additive: str | None`
- `current_hopper_treatment: str | None`
- `current_foliar_products: str | None`

### 11.2 Competitor Products Data

New table/data structure:

```
competitor_products
├── id
├── name ("Thio-Sul", "10-34-0")
├── slot ("sidedress", "2x2", "in-furrow")
├── aliases ["ATS", "Ammonium Thiosulfate"]
├── yi_replacement_slug ("nkrease", "kickstart")
└── comparison_points ["Adds HumiBond", "Includes NanoBond Ka"]
```

Initial seed data from product guide:
- Thio-Sul → NKreaSe (sidedress)
- ATS → SideMate (sidedress)
- 10-34-0 → Kickstart Plus (2x2)
- Talc/Graphite → HopperStart (hopper)
- Dry AMS → WaterSoft 1Q (tank mix)

### 11.3 Scorer Enhancement

Add upgrade-based scoring:

```python
# If they use a product we directly replace, big boost
if current_sidedress == "thio_sul" and slug == "nkrease":
    score += 30  # Direct upgrade path

# Generate comparison talking point
if competitor_match:
    talking_points.append(f"Replaces your {competitor.name}, adds {competitor.comparison_points}")
```

### 11.4 Admin Portal (v2)

- CRUD for competitor products
- Map competitors to YI replacements
- Manage comparison talking points
- No code changes needed to add new competitors

---

## Dependency Update

```
Phase 10 (testing)
  └── Phase 11 (competitor-aware)
        ├── 11.1 Questionnaire changes
        ├── 11.2 Competitor data model
        ├── 11.3 Scorer enhancement
        └── 11.4 Admin portal (v2)
```
