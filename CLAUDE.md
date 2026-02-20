# Yield Innovations Recommendation Engine

AI-powered product recommendation system for Yield Innovations consultants.

## Quick Start

```bash
# Start all services (Postgres, Redis, API, Worker)
docker-compose up --build

# In another terminal, run the end-to-end test
python scripts/test_local.py
```

## Architecture

```
INPUT → SPRAYER CHECK → EQUIPMENT CHECK → CROP FILTER
      → SOIL THRESHOLDS → SCORING → RATES → recommendation_json → PDF
```

### Key Components

- **app/engine/** — Decision pipeline (filters, scoring, rates)
- **app/knowledge/** — Product catalog loader (31 products)
- **app/services/llm.py** — LLM service with graceful degradation
- **app/pdf/** — WeasyPrint-based PDF generation
- **app/api/** — FastAPI REST endpoints

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Health check |
| `/api/sessions/` | POST | Create a session |
| `/api/sessions/{id}` | GET | Get session status |
| `/api/sessions/{id}/questionnaire` | POST | Submit questionnaire |
| `/api/sessions/{id}/soil` | POST | Submit soil data |
| `/api/sessions/{id}/run` | POST | Run recommendation pipeline |
| `/api/sessions/{id}/recommendation` | GET | Get recommendation JSON |
| `/api/sessions/{id}/pdf` | GET | Download recommendation PDF |
| `/api/products/` | GET | List all products |
| `/api/products/{slug}` | GET | Get product details |

## Development

### Running Tests

```bash
# Unit tests (no database required)
uv run pytest tests/test_pipeline.py -v

# Integration tests (requires Postgres)
docker-compose up postgres redis -d
uv run pytest tests/test_api.py -v
```

### Project Structure

```
app/
├── api/routes/          # FastAPI endpoints
├── db/                  # SQLAlchemy models, migrations
├── engine/              # Recommendation pipeline
│   ├── filters.py       # Sprayer + equipment filters
│   ├── eligibility.py   # Crop eligibility
│   ├── thresholds.py    # Soil threshold rules
│   ├── scorer.py        # Product scoring
│   ├── rates.py         # Rate lookup
│   └── pipeline.py      # Orchestrator
├── knowledge/           # Product catalog
├── pdf/                 # PDF generation
├── schemas/             # Pydantic models
├── services/            # LLM service
└── workers/             # Celery tasks
```

### Data Sources & Provenance

**Authoritative sources — treat as ground truth, do not question:**

| Data | Source | Location |
|------|--------|----------|
| **Product catalog** (31 products) | Extracted from official YI Product Guide (2026), provided by client | `data/knowledge/products.json` |
| **Product guide PDF** | Official Yield Innovations document | `data/knowledge/product-guide/YI-ProductGuide_2026_07.31_.pdf` |
| **Video transcripts** (25) | Ryan McAllister's YouTube channel, transcribed | `data/transcripts/` |
| **TAPS methodology** | Product guide + video content | `json/yi-educational-content.json` |
| **Website content** | Scraped from yieldinnovations.com | `data/website/` |

**Derived/generated — may need validation:**

| Data | Notes |
|------|-------|
| `data/knowledge/product-lookup.json` | Quick reference index, derived from products.json |
| Soil thresholds in `app/engine/thresholds.py` | Based on discovery sessions, should be validated with Ryan |
| Scoring weights in `app/engine/scorer.py` | Initial implementation, needs tuning |

### Environment Variables

```env
DATABASE_URL=postgresql://yi:yi_dev@localhost:5432/yield_innovations
REDIS_URL=redis://localhost:6379/0
LLM_API_KEY=  # Optional: Anthropic API key for enhanced talking points
```

## Deployment

The system is designed to deploy via:
1. Managed PostgreSQL (via Terraform)
2. Docker containers for API and Worker
3. Redis for Celery task queue

Set `DATABASE_URL` to point at your managed Postgres instance.

## Key Decision Rules

1. **Sprayer Filter**: If third-party retailer → no foliar/adjuvant/nanotech
2. **Equipment Filter**: Products must match available equipment
3. **Crop Filter**: Products must support the farmer's crop
4. **Soil Thresholds**:
   - >30% below critical → Kickstart Plus (high P need)
   - ≤30% → NKreaSe (maintenance)
   - OM <3% → HumiBond consideration
   - CEC ≤5 → Sandy soil flag

## TAPS Methodology

The Agronomic Profit System — 6 steps:
1. Critical Level Dry Fertilizer
2. Spoon Feeding Nutrition
3. Root Rot Protection
4. Crown Health & Disease
5. Late Season Fungicide
6. Nanotechnology
