# Statement of Work (SOW)

## Yield Innovations AI Recommendation System — Phases 0 & 1

**Project Title:** AI-Powered Product Recommendation System for Yield Consultants

**Client:** Yield Innovations / Triag Products

**Service Provider:** Essential

**Project Start Date:** February 2026

**Estimated Completion Date:** May 2026

---

## 1. Essential as IT Solution Partner

Essential specializes in solving complex business problems through AI-enabled software solutions. With experience serving small to mid-size businesses across various industries, we deliver practical, iterative solutions that grow with your business.

### Team Overview

- **Project Lead (Kamari Wright):** Full-stack Engineer with expertise in AI/ML integrations, system architecture, and mobile-first application development.

### Key Differentiators

- AI-first approach with practical business applications
- Iterative development methodology - start small, validate, expand
- Experience with agricultural and field-service applications
- Mobile-first design philosophy for field use cases

## 2. Project Background

### The Challenge

Yield Innovations plans to immediately grow from 3-4 consultants to 26, with a goal of reaching 100 consultants within five years. Currently, the 3-person sales team plus company president must personally support each consultant in making product recommendations to farmers. This model does not scale.

Consultants have strong farmer relationships but lack the agronomic expertise to independently recommend the right Yield Innovations products. Recommendations are based primarily on:

- **What the farmer is doing now (80-85%):** Current equipment, products, and practices
- **Soil test data (15-20%):** Organic matter, CEC, and critical nutrient levels

The challenge: "Every sales call is slightly different... those are the things that take years to teach consultants."

### The Solution

We build an AI-powered recommendation system that enables consultants to independently generate professional product recommendations during customer meetings—without requiring deep agronomic expertise. The system is designed as a foundation that can grow into a unified recommendation and quoting platform over time.

**Leveraging Existing Work:** McKenna's existing Replit quoting app contains proven business logic and UI patterns. In Phase 4, we export and audit this app, then integrate its quoting workflows into the recommendation system. This reduces development cost by reusing proven workflows rather than rebuilding from scratch.

### What You Get

#### Phase 0 & 1 Deliverables

| Deliverable | Description |
|-------------|-------------|
| **Knowledge Base System** | AI model trained on product guide, 25 video transcripts, and agronomic decision logic extracted from Ryan McAllister and sales team |
| **Consultant Web Application** | Mobile-first progressive web app for recommendation generation |
| **Recommendation Engine** | Core AI logic that matches farmer inputs to appropriate products based on TAPS methodology |
| **PDF Generator** | Professional recommendation documents matching Yield Innovations branding |

**Phase 1 delivers a fully functional recommendation system.** Upon completion, consultants can answer questionnaire questions, provide soil test data, and receive product recommendations with a branded PDF—ready for use with customers from day one. No additional phases are required for the system to work.

#### Optional Add-Ons (Future Enhancements)

The following phases are **optional enhancements** that extend the system's capabilities. The Phase 1 system works independently without them.

| Deliverable | Phase |
|-------------|-------|
| **Advanced Capabilities** | Phase 2 — Enhanced analytics, usage reporting, additional automation features |
| **Launch Preparation** | Phase 3 — Training materials, video walkthroughs, consultant onboarding, go-live support |
| **Quoting & Replit Integration** | Phase 4 — Export and audit Replit app, migrate quoting logic, unified recommendation-to-quote flow |
| **Advanced Soil Test Processing** | Phase 5 — AI-powered PDF/image parsing, multi-format support, automated soil summaries |
| **ERP Integration** | Phase 6 — AgVend API integration, order flow automation |
| **Audio-to-Recommendation** | Phase 7 — Record farmer conversations, AI transcription, hands-free operation |

### How It Works

**Inputs:**

- **Farmer questionnaire (primary):** Standard questions that capture 95% of what's needed:
  - Acreage by crop (corn, soybeans, wheat, specialty crops)
  - Planter setup (in-furrow, 2x2, 2x2x2, tubular vs in-dirt)
  - Current products and rates
  - Nitrogen approach (up-front vs sidedress, 28%/32%/anhydrous, Y-drops)
  - Fungicide timing and frequency
  - Sprayer ownership (critical: if no sprayer, eliminates YieldBuilder, LeafBond, and most Nanotech products)

- **Soil analysis report (secondary):** Simple manual input of organic matter %, CEC, and % of fields below critical levels

**Outputs:**

- **Product Recommendation:** Best agronomic product for each application point (in-furrow, 2x2, sidedress, foliar) with recommended rates
- **Talking Points:** Why Yield Innovations products are better than what the farmer currently uses (ingredient comparisons)
- **PDF Summary:** Professional recommendation document matching Yield Innovations branding

*Note: The tool recommends products and rates. Consultants handle price conversations and volume adjustments (e.g., 2.5 gal instead of 3 gal to hit a budget).*

**Technical Requirements:**

- Mobile-first responsive design (phone/tablet optimized)
- Works on low-bandwidth connections

## 3. Scope of Work

### Phase 0: Foundations

| Item | Description |
|------|-------------|
| Cloud Infrastructure | DigitalOcean hosting, VPC, firewalls, managed Postgres, object storage |
| Observability Stack | System monitoring, error tracking, logging |
| Knowledge Ingestion | Process product guide, videos, and training materials into knowledge base |
| Discovery Sessions | Decision tree sessions with Ryan McAllister to extract recommendation logic |

### Phase 1: Recommendation Engine

| Item | Description |
|------|-------------|
| Web Application | Mobile-first progressive web app (works on phones/tablets) |
| Questionnaire UI | Ryan's standard questions for capturing farmer information |
| Decision Tree Logic | Mapping farmer inputs to appropriate Yield Innovations products |
| Talking Points | Generation of ingredient comparisons (why our products are better) |
| PDF Generation | Branded recommendation documents matching Yield Innovations identity |
| Soil Test Input | Simple manual entry of OM%, CEC, critical nutrient levels |
| Validation | Testing against known-good recommendations from Ryan and sales team |

## 4. Project Timeline

| Feb - Mar | Mar - May |
|:---------:|:---------:|
| Phase 0 | Phase 1 |
| Foundations & Discovery | Recommendation Engine |

### Critical Path Dependencies

- **Ryan McAllister availability:** Decision tree and question flow sessions are the primary bottleneck
- **Sample soil reports:** Need 3-5 diverse examples for testing
- **Historical recommendation data:** If available, improves model accuracy
- **Product guide PDF:** Required for Phase 0 (received)

## 5. Investment

### Value Context

This system enables Yield Innovations to scale from 26 to 100+ consultants without proportionally growing the sales team. Currently, 3-4 sales people are the bottleneck for every consultant recommendation. At $80-100K fully loaded per sales hire, avoiding 2-3 additional hires represents $160-300K/year in savings, meaning this tool pays for itself within 3-6 months of deployment.

Custom AI recommendation systems range from $75,000-$150,000 at mid-tier agencies, and $150,000-$500,000+ at enterprise agencies. The pricing below reflects independent consultant rates while accounting for the AI complexity, knowledge extraction consulting, and iterative delivery.

### Contracted Investment (Phases 0-1)

| Phase | Description | Investment |
|-------|-------------|------------|
| **Phase 0:** Foundations | Infrastructure, knowledge base, Ryan sessions | $10,000 |
| **Phase 1:** Recommendation Engine | PWA, questionnaire, decision tree, talking points, PDF | $15,000 |
| **Total** | | **$25,000** |

### Optional Add-On Phases

The following phases are **optional enhancements** available after Phase 1 is complete. They extend the system's capabilities but are not required for a working recommendation system.

| Phase | Description | Investment |
|-------|-------------|------------|
| **Phase 2:** Advanced Capabilities | Enhanced analytics, usage reporting, additional automation | $10,000 |
| **Phase 3:** Launch Preparation | Training materials, video walkthroughs, onboarding, go-live support | $10,000 |
| **Phase 4:** Quoting & Replit Integration | Export and audit Replit app, migrate quoting, authentication, unified app | $15,000 |
| **Phase 5:** Advanced Soil Test Processing | AI-powered parsing, multi-format support, automated summaries | $12,000 |
| **Phase 6:** ERP Integration | AgVend API, order flow automation | $10,000 |
| **Phase 7:** Audio-to-Recommendation | Record conversations, AI transcription, hands-free operation | TBD |

Add-on phases can be engaged individually or bundled. Pricing is subject to re-scoping at the time of engagement.

### What's Included

**Technical Deliverables:**

- Mobile-first progressive web app (works on phones/tablets in the field)
- Dynamic questionnaire system (Ryan's standard questions)
- Decision tree logic mapping farmer inputs to product recommendations
- Talking points generation (ingredient comparisons vs competitor products)
- Simple soil test input (manual entry of OM%, CEC, critical levels)
- Professional PDF generation (branded recommendation documents)

**Consulting & Knowledge Work:**

- Structured sessions with Ryan McAllister to extract decision logic
- Documentation of recommendation rules and edge cases
- Validation against historical recommendations

### Payment Schedule

| Milestone | Amount | Trigger |
|-----------|--------|---------|
| **Project Kickoff** | $5,000 | Contract signed, work begins |
| **Phase 0 Complete** | $5,000 | Infrastructure, knowledge ingestion, and discovery sessions complete |
| **Phase 1 Complete** | $15,000 | Recommendation engine delivered and tested |
| **Total** | **$25,000** | |

Payments due within 30 days of milestone completion.

### Assumptions

- Client provides timely access to subject matter experts (Ryan McAllister, sales team)
- Product guide and training materials provided in digital format
- 3-5 sample soil reports with known-good recommendations for validation
- Cloud hosting and AI API costs billed separately (see below)
- Consultants sell at MSRP; tool recommends products and rates, price flexibility handled through volume adjustments by salesperson

### Managed Platform Services (Monthly)

| Item | 26 Consultants | 100 Consultants |
|------|----------------|-----------------|
| **Cloud Hosting** | $65-195 | $195-520 |
| **AI API Usage** | $195-520 | $650-1,560 |
| **Database** | $25-65 | $65-195 |
| **Email & Backups** | $15-35 | $25-55 |
| **Total Monthly** | **$300-815** | **$935-2,330** |

*Includes infrastructure monitoring, security updates, backup management, incident response, and platform optimization.*

Costs scale with usage. First 3 months included in project scope for baseline monitoring and optimization.

### Ongoing Support Retainer (Optional)

After Phase 1 delivery, we recommend a monthly retainer for continued platform support and enhancements:

| Retainer Level | Hours/Month | Monthly Cost | Best For |
|----------------|-------------|--------------|----------|
| **Maintenance** | 5 hours | $750 | Bug fixes, minor updates, monitoring |
| **Growth** | 10 hours | $1,400 | Regular enhancements, new features, priority support |
| **Partnership** | 20 hours | $2,600 | Ongoing development, strategic improvements, dedicated availability |

Unused hours do not roll over. Additional hours billed at $175/hour. Retainer can be adjusted quarterly based on needs.

## 6. Terms and Conditions

**Project Scope:** This SOW covers Phase 0 and Phase 1 only. Additional phases may be engaged under separate agreements or amendments to this SOW. Any changes to the scope within Phases 0-1 will be documented and may be subject to additional charges.

**Payment Terms:** Payments are aligned to project milestones. See Payment Schedule above for details. Payment is due within 30 days of milestone completion and invoice issuance.

**Project Timeline:** The project is to be completed within the agreed-upon timeframe, subject to delays caused by unforeseen circumstances or late delivery of required materials (sample data, SME availability, feedback). Timely feedback and approvals from the client are essential to maintain the project schedule.

**Intellectual Property Rights:** Upon full payment, the client will own the application, trained models, and all project deliverables. Essential retains the right to use general methodologies and non-proprietary techniques in future projects.

**Confidentiality:** Both parties agree to keep any shared proprietary information confidential, including the TAPS methodology, product formulations, customer data, and recommendation logic.

**Data Security:** All customer and farmer data will be stored securely with encryption at rest and in transit. Access limited to authorized consultants only.

**Warranty and Support:** Essential provides a 30-day post-delivery support period to address technical issues and minor adjustments. Extended support and maintenance agreements available upon request.

**Termination:** Either party may terminate the agreement with written notice if the other party breaches any terms and fails to correct the breach within 30 days of notice.

## 7. Phase Acceptance & Change Management

### Phase Acceptance

Upon completion of each phase, Essential will provide a demonstration of deliverables. Client has five (5) business days to review and provide written acceptance or document specific deficiencies. If no response is received within the review period, the phase is deemed accepted. Acceptance triggers the associated payment milestone. Deficiencies will be addressed before re-submission; cosmetic preferences or new requirements do not constitute deficiencies.

### Change Requests

Changes to the agreed scope require written documentation. Essential will provide an estimate (hours and cost) within seven (7) business days. Work begins only upon written client approval. Additional work is billed at $175/hour or at a mutually agreed fixed price. Changes may impact project timeline; revised dates will be communicated with the estimate.

### Service Level Agreement (Managed Platform Services)

Essential commits to the following service levels for clients on an ongoing support retainer:

| Metric | Target |
|--------|--------|
| **Uptime** | 99% monthly (excludes scheduled maintenance) |
| **Critical Issues** (system down) | Response within 4 hours, resolution target 24 hours |
| **High Issues** (major feature broken) | Response within 8 hours, resolution target 48 hours |
| **Medium Issues** (minor bugs) | Response within 48 hours, resolution target 5 business days |
| **Low Issues** (questions, enhancements) | Response within 3 business days |

Monitoring is automated 24/7; human response is available Monday-Friday, 9am-5pm Central Time. Scheduled maintenance will be announced at least 48 hours in advance. SLA excludes third-party service outages (cloud providers, LLM APIs) and issues caused by client actions.

## 8. Technical Documentation

A detailed Technical Plan document has been prepared covering system design, infrastructure specifications, observability requirements, and deployment strategy. This document will be shared upon project kickoff and serves as the engineering blueprint for the platform.

## 9. Next Steps

1. **Review proposal:** Discuss scope, timeline, and investment
2. **Confirm schedule:** See attached Project Schedule for meeting cadence and milestones
3. **Provide sample materials:** 3-5 soil report examples, MS365 account for file sharing
4. **Sign SOW:** Upon agreement, initiate Phase 0 on February 10, 2026

## 10. Signatures

**Client: Yield Innovations**

Name: <span class="signature-line"></span>

Title: <span class="signature-line"></span>

Signature: <span class="signature-line"></span>

Date: <span class="signature-line"></span>


**Service Provider: Essential**

Name: Kamari Wright

Title: Principal Consultant

Signature: <span class="signature-line"></span>

Date: <span class="signature-line"></span>

*Confidentiality Notice: This Statement of Work (SOW) and its attachments are confidential and intended solely for the use of the individual or entity to whom it is addressed.*
