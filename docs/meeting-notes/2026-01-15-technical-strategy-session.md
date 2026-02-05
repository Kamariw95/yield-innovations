# Technical Strategy Session

**Meeting Date:** 15th Jan, 2026 - 10:00 AM
**Attendees:** Todd Moore (Triag/Yield Innovations), Kamari Wright

---

## Executive Summary

Discussion focused on building an AI-powered recommendation tool for Yield Innovations consultants. The tool will help consultants make product recommendations for farmers without requiring deep product knowledge (currently held by the sales team).

## Key Business Context

- **Yield Innovations** sells agricultural products through independent consultants
- Consultants have farmer relationships but lack product expertise
- Sales team (3 people) currently accompanies consultants to make recommendations
- This doesn't scale - need AI tool to enable consultants to work independently

## Current Systems

| System | Purpose | Notes |
|--------|---------|-------|
| AgVend | Customer portal / ordering | White-labeled, has API |
| Agvance | ERP (financials, backend) | Not customer-facing |
| Replit App | Consultant quoting tool | Built by McKenna, standalone |
| Website | Product videos, marketing | yielddinnovations.com |

## Desired Solution - Phased Approach

### Phase 1: Recommendation Engine
- Input: Questionnaire answers + soil analysis reports
- Output: PDF recommendation + soil test summary
- Must work on phone/tablet (no laptops in field)
- Target: September 1st, 2026 (kickoff meeting Sept 2-3)

### Phase 2: Quote Generation
- Auto-create quotes from recommendations
- Integrate with Replit consultant app

### Phase 3: Order Integration
- Push orders to AgVend via API
- Data flow: Recommendation → Quote → Order → ERP

## Key Inputs Identified

1. **Soil Analysis Reports** (PDF, every 3 years per farmer)
   - Need automatic parsing and summarization
   - Creates justification for recommendations

2. **Questionnaire Data**
   - Equipment type (in-furrow, 2x2x2, Y-drop)
   - Current products used
   - Soil critical levels
   - Budget for fertilizer
   - Local fertilizer prices
   - Disease pressure

3. **Product Knowledge**
   - YouTube videos on each product
   - Training videos (consultant login required)
   - Product guide documentation

4. **Historical Context**
   - Previous recommendations per customer
   - Equipment changes over time
   - Crop yield results

## Key Outputs

1. **Soil Test Summary** - Justifies recommendations with data
2. **Recommendation Form** (PDF)
   - Number of acres
   - In-furrow products + rates
   - 2x2x2 products + rates
   - Foliar products + timing
   - Nitrogen/side-dress + timing
   - Fungicide pass recommendations

## Technical Constraints

- **Mobile-first** - Most consultants use phones, not laptops
- **Offline consideration** - Poor cell/WiFi in rural areas
- **Paper fallback** - Some meetings still paper-based, need upload capability
- **Instant response** - Goal is real-time recommendations during customer meetings

## Action Items

### Todd to provide:
- [ ] Current recommendation forms
- [ ] Training videos (consultant login)
- [ ] High-level questionnaire draft
- [ ] MS365 account access for file sharing
- [ ] Replit app access

### Kamari to do:
- [ ] Pull YouTube product videos for transcription
- [ ] Draft phased proposal with costs
- [ ] Schedule meeting with Ryan McAllister (next Friday target)
- [ ] First meeting focus: How to read soil analysis reports

## Key Personnel

- **Todd Moore** - CFO/Managing the company
- **Ryan McAllister** - President, primary knowledge holder for recommendations
- **McKenna** - Built the Replit consultant quoting app

## Timeline

- **Next Friday (target)**: Meeting with Ryan McAllister
- **Sept 1, 2026**: Phase 1 must be ready
- **Sept 2-3, 2026**: Yield Innovations kickoff meeting

---

## Raw Transcript

[Full transcript preserved in original file at Downloads]
