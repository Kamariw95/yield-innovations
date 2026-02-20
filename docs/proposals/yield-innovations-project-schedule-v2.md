# Project Schedule (Revised)

## Yield Innovations AI Recommendation System — Phases 0 & 1

**Prepared for:** Yield Innovations / Triag Products

**Prepared by:** Essential

**Date:** February 2026

**Revision Note:** Updated to reflect reduced scope (recommendation engine core complete), streamlined meeting cadence, and consultant testing sessions.

---

## Schedule Overview

| Phase | Timeline | Duration | Status |
|-------|----------|----------|--------|
| **Phase 0** | Feb 9 – Mar 6 | 4 weeks | Foundations & Discovery |
| **Phase 1** | Mar 9 – Apr 15 | 6 weeks | UI, Deployment & Validation |

**Total Duration:** 10 weeks (reduced from 16 weeks)

---

## Key Dates

| Milestone | Date | Attendees |
|-----------|------|-----------|
| **Phase 0 Start** | Monday, Feb 9, 2026 | Kamari (infrastructure setup) |
| **Ryan Sessions Begin** | Week of Feb 16, 2026 | Ryan, Kamari |
| **Phase 0 Review** | Friday, Mar 6, 2026 | Todd, Kamari |
| **Consultant Testing Session 1** | Week of Mar 16, 2026 | Consultant TBD, Kamari |
| **Consultant Testing Session 2** | Week of Mar 30, 2026 | Consultant TBD, Kamari |
| **Consultant Testing Session 3** | Week of Apr 6, 2026 | Consultant TBD, Kamari |
| **Phase 1 Review** | Wednesday, Apr 15, 2026 | Todd, Kamari |
| **Go-Live** | Week of Apr 20, 2026 | — |

---

## Recurring Meetings

| Meeting | Schedule | Duration | Attendees | Purpose |
|---------|----------|----------|-----------|---------|
| **Ryan Working Session** | 2x/week (last 2 weeks of Feb) | 45 min | Ryan, Kamari | Flowchart mapping, question flow, validation |
| **Todd Check-in** | Bi-weekly | 30 min | Todd, Kamari | Progress updates, business alignment |

**Todd Check-in Dates:** Wed Feb 18, Wed Mar 4, Wed Mar 18, Wed Apr 1

---

## Phase 0: Foundations & Discovery

**Timeline:** Feb 9 – Mar 6, 2026 (4 weeks)

### Objectives
- Deploy infrastructure to DigitalOcean
- Map Ryan's customer questioning flowchart
- Finalize recommendation engine rules
- Prepare for UI development

### Weekly Breakdown

| Week | Dates | Focus | Deliverables |
|------|-------|-------|--------------|
| 1 | Feb 9–13 | **Infrastructure Setup** | DigitalOcean provisioned, API deployed to staging |
| 2 | Feb 16–20 | **Ryan Sessions 1 & 2** | Current engine walkthrough, questioning flowchart mapped |
| 3 | Feb 23–27 | **Ryan Sessions 3 & 4** | Product rules validated, edge cases captured |
| 4 | Mar 2–6 | **Integration & Review** | End-to-end pipeline tested, Phase 0 review |

### Ryan Sessions (Phase 0)

*Condensed into last 2 weeks of February (2 sessions per week)*

| Session | Date | Focus |
|---------|------|-------|
| 1 | Week of Feb 16 | Kickoff, walkthrough of current engine, identify gaps |
| 2 | Week of Feb 16 | Customer questioning flowchart — what questions, what order, what triggers follow-ups |
| 3 | Week of Feb 23 | Rule validation — review product rules, correct any misinterpretations |
| 4 | Week of Feb 23 | Edge cases — unusual scenarios, exceptions, override logic |

### Phase 0 Deliverables

- [ ] Infrastructure deployed (DigitalOcean, Postgres, monitoring)
- [ ] Customer questioning flowchart documented
- [ ] Product rules validated with Ryan
- [ ] API endpoints tested end-to-end

---

## Phase 1: UI, Deployment & Validation

**Timeline:** Mar 9 – Apr 15, 2026 (6 weeks)

### Objectives
- Build consultant-facing web application
- Deploy to production
- Validate with real consultant testing
- Prepare for go-live

### Weekly Breakdown

| Week | Dates | Focus | Deliverables |
|------|-------|-------|--------------|
| 1 | Mar 9–13 | **UI Foundation** | Mobile-first web app shell, basic questionnaire |
| 2 | Mar 16–20 | **Consultant Testing 1** | First testing session, initial feedback |
| 3 | Mar 23–27 | **Refinement** | UI adjustments, questionnaire flow improvements |
| 4 | Mar 30 – Apr 3 | **Consultant Testing 2** | Second testing session, deeper validation |
| 5 | Apr 6–10 | **Consultant Testing 3** | Final testing session, full flow validation |
| 6 | Apr 13–15 | **Production Prep** | Production deployment, Phase 1 review |

### Consultant Testing Sessions

| Session | Date | Purpose | Participants |
|---------|------|---------|--------------|
| **Testing 1** | Week of Mar 16 | Early feedback on UI flow, questionnaire usability | 1 consultant + Kamari |
| **Testing 2** | Week of Mar 30 | Validate refinements, test full recommendation flow | 1 consultant + Kamari |
| **Testing 3** | Week of Apr 6 | Final validation, PDF review, edge cases | 1-2 consultants + Kamari |

*Consultants to be identified by Ryan/Todd. Ideally mix of newer consultant (fresh eyes) and experienced consultant (knows edge cases).*

### Phase 1 Deliverables

- [ ] Consultant web application (mobile-first)
- [ ] Questionnaire UI matching Ryan's flowchart
- [ ] Production deployment
- [ ] PDF generation verified
- [ ] Consultant testing completed (3 sessions)

---

## What's Already Complete

The following work has been completed ahead of schedule, reducing Phase 0-1 duration:

| Component | Status | Notes |
|-----------|--------|-------|
| Recommendation engine | ✅ Complete | Scorer, filters, thresholds working |
| Product rules | ✅ Complete | 90+ rules extracted from transcripts |
| Product catalog | ✅ Complete | 31 products loaded |
| Competitor catalog | ✅ Complete | Upgrade path detection working |
| PDF generation | ✅ Complete | WeasyPrint integration done |
| API endpoints | ✅ Complete | Sessions, recommendations, products |
| Database schema | ✅ Complete | Postgres models ready |

### Remaining Work

| Component | Phase | Effort |
|-----------|-------|--------|
| DigitalOcean deployment | Phase 0 | Infrastructure provisioning |
| Ryan's questioning flowchart | Phase 0 | Discovery sessions |
| Rule validation with Ryan | Phase 0 | Review sessions |
| Consultant web UI | Phase 1 | Frontend development |
| Production deployment | Phase 1 | DevOps |
| Consultant testing | Phase 1 | 3 sessions |

---

## What We Need From You

| Item | Needed By | From |
|------|-----------|------|
| Ryan availability (4 sessions) | Feb 16, 2026 | Ryan |
| Domain DNS (subdomain pointing to app) | Before go-live | Todd |
| Consultant(s) for testing (1-2 people) | Mar 9, 2026 | Ryan/Todd |
| Final sign-off on flowchart | Mar 6, 2026 | Ryan |

---

## Risk Mitigation

| Risk | Mitigation |
|------|------------|
| Ryan availability | Sessions condensed to 2 weeks; async review via recorded walkthroughs if needed |
| Consultant testing scheduling | Identify backup consultants; testing can be remote |
| UI scope creep | Fixed questionnaire flow from Ryan's flowchart; cosmetic changes only after Phase 1 |

---

## Contact

**Kamari Wright**
Essential
kamari@buildessential.tech
