# Triag Products - AI Recommendation Engine

An AI-powered agricultural product recommendation system for Yield Innovations consultants.

## Project Overview

This system enables independent agricultural consultants to make confident product recommendations to farmers without requiring deep product expertise. The goal is to democratize the knowledge currently held by the Yield Innovations sales team (3 people) so the consultant network can scale.

**Client:** Triag / Yield Innovations
**Target Launch:** September 1, 2026 (Kickoff meeting Sept 2-3)

## Business Context

```
Farmer (end customer)
    ↓ has relationship with
Consultant (independent dealer)
    ↓ needs recommendations from
AI Tool (this project)
    ↓ informed by
Sales Team Knowledge + Product Data + Soil Analysis
```

**Current Pain Point:** Consultants have farmer relationships but lack product knowledge. Sales team has knowledge but can't scale. Every consultant meeting requires a salesperson present.

**Solution:** AI tool that takes structured inputs and generates professional PDF recommendations, enabling consultants to operate independently.

## Phased Approach

### Phase 1: Recommendation Engine (Target: Sept 1, 2026)
- Parse soil analysis reports (PDF) → generate soil test summary
- Accept questionnaire inputs about farm context
- Output: PDF recommendation + soil summary justification
- Must work on mobile (phone/tablet) - consultants don't carry laptops

### Phase 2: Quote Generation
- Auto-create quotes from recommendations
- Integrate with Replit consultant quoting app
- Eliminate double-entry of product data

### Phase 3: Order Integration
- Push orders to AgVend portal via API
- Data flow: Recommendation → Quote → Order → Agvance ERP

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     CONSULTANT LAYER                         │
│  Mobile App / Web Interface (phone/tablet optimized)        │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                    AI RECOMMENDATION ENGINE                  │
│  - Soil report parser (PDF → structured data)               │
│  - Decision rules engine (TAPS methodology)                 │
│  - Product knowledge base (RAG)                             │
│  - Recommendation generator                                  │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                     OUTPUT LAYER                             │
│  - Soil test summary PDF                                    │
│  - Product recommendation PDF                               │
│  - Quote generation (Phase 2)                               │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼ (Phase 2+)
┌─────────────────────────────────────────────────────────────┐
│                   EXTERNAL SYSTEMS                           │
│  - Replit App (consultant quoting)                          │
│  - AgVend Portal (ordering) - has API                       │
│  - Agvance ERP (financials)                                 │
└─────────────────────────────────────────────────────────────┘
```

## Key Inputs

### 1. Soil Analysis Reports
- PDF format from various labs
- Updated every 3 years per farmer
- Contains: nutrient levels (P, K, pH, CEC, micronutrients)
- Must auto-parse and summarize for recommendation justification

### 2. Questionnaire Data (to be finalized with Ryan McAllister)
- Equipment type: in-furrow, 2x2x2, Y-drop
- Current products used (especially ATS replacement opportunities)
- Soil critical levels (if no report available)
- Budget for fertilizer
- Local fertilizer prices
- Disease pressure history
- Crop type and target yield

### 3. Product Knowledge Base
- Product guide (see `/json/yi-product-guide.json`)
- YouTube product videos (to be transcribed)
- Training videos (consultant portal)
- TAPS methodology (6-step system)

## Key Outputs

### Soil Test Summary
Justifies recommendations with data. Shows:
- Nutrient levels vs critical thresholds
- Color-coded deficiency indicators
- Recommended actions based on levels

### Recommendation Form (PDF)
Standard format across all consultants:
- Number of acres
- In-furrow products + rates
- 2x2x2 products + rates
- Foliar products + timing
- Nitrogen/side-dress + timing
- Fungicide pass recommendations
- Notes per application timing

## Technical Requirements

- **Mobile-first**: Most consultants use phones, not laptops
- **Offline consideration**: Poor cell/WiFi in rural farm areas
- **Paper fallback**: Some meetings still paper-based, need upload capability
- **Instant response**: Goal is real-time recommendations during meetings
- **Customer history**: Track previous recommendations per farmer for context

## Data Sources

| Source | Type | Status |
|--------|------|--------|
| Product Guide | JSON/Markdown | Available |
| AgVend API | REST API | Documentation available |
| YouTube Videos | Video/Audio | To be transcribed |
| Training Videos | Video | Need access (consultant login) |
| Soil Test Spreadsheet | Excel | Sample received |
| Recommendation Forms | PDF | Template received |

## Decision Logic (TAPS Methodology)

The AI follows the TAPS (The Agronomic Profit System) 6-step approach:

1. **Critical Level Dry Fertilizer** - Only apply if below thresholds (P < 15ppm, K < 100ppm)
2. **Spoon Feeding Nutrition** - Precision liquid placement at key growth stages
3. **Root Rot Protection** - Ethos Elite in-furrow + high potassium levels
4. **Crown Health & Disease Prevention** - Xyway LFR for proactive protection
5. **Late Season Fungicide** - Protect last 30-40 days of grain fill
6. **Nanotechnology** - Maximum plant cell uptake through nano particles

## Project Structure

```
triag-products/
├── README.md                          # This file
├── AgVend API Documentation.pdf       # External API docs
├── docs/
│   └── meeting-notes/
│       └── 2026-01-15-technical-strategy-session.md
├── json/
│   └── yi-product-guide.json          # Structured product data
└── markdown/
    └── yi-product-guide.md            # Human-readable product guide
```

## External Systems

### AgVend (Ordering Portal)
- White-labeled as "Triag and Yield Innovations Customer Portal"
- Has REST API for order submission
- Documentation: `AgVend API Documentation.pdf`
- Reference: https://agvendhelp.zendesk.com/hc/en-us/articles/16434028871693-Using-AgVend-APIs

### Replit Consultant App
- Built by McKenna
- Standalone quoting tool for consultants
- Mimics ERP functionality for independent dealers
- Not yet connected to main systems

### Agvance ERP
- Backend financials system
- Receives data from AgVend via API
- Not customer-facing

## Key Contacts

| Person | Role | Expertise |
|--------|------|-----------|
| Todd Moore | CFO | Business requirements, budget |
| Ryan McAllister | President | Product knowledge, recommendation logic |
| McKenna | Developer | Replit app, technical integration |

## Next Steps

1. [ ] Meeting with Ryan McAllister - soil report interpretation
2. [ ] Finalize questionnaire flowchart
3. [ ] Transcribe YouTube product videos
4. [ ] Get access to training videos
5. [ ] Get access to Replit app (read-only)
6. [ ] Design mobile-first input interface
7. [ ] Build soil report PDF parser
8. [ ] Implement TAPS decision rules
9. [ ] Generate sample recommendations for validation

## Hardware Considerations

For potential edge deployment (offline scenarios):

| Device | Compute | Notes |
|--------|---------|-------|
| Jetson Orin Nano | 40 TOPS GPU | Recommended - better for LLM inference + PDF parsing |
| RPi5 + AI HAT | 26 TOPS (Hailo) | Viable but tight for combined workloads |

Cloud deployment is primary path; edge is for offline field scenarios.

---

*Last updated: January 15, 2026*
