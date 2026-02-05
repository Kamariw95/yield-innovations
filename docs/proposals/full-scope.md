# Statement of Work (SOW)

## Yield Innovations AI Recommendation System

**Project Title:** AI-Powered Product Recommendation System for Yield Consultants

**Client:** Yield Innovations / Triag Products

**Service Provider:** Essential

**Project Start Date:** February 2026

**Estimated Completion Date:** September 1, 2026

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

We build a unified AI-powered recommendation and quoting system that replaces the existing Replit app. This gives you a single mobile-first application where consultants can independently generate professional product recommendations during customer meetings—without requiring deep agronomic expertise.

**Leveraging Existing Work:** Replit apps can be exported via Git/GitHub. We will export McKenna's existing quoting app, extract the business logic and UI patterns, and incorporate them into the new unified system. This reduces development time and cost by reusing proven quoting workflows rather than rebuilding from scratch.

**Why a Unified System:**

| Factor | Unified System | Integrate with Replit |
|--------|----------------|----------------------|
| **Long-term maintenance** | Single codebase | Two systems to maintain |
| **Consultant experience** | One app, seamless flow | Switch between apps |
| **Ownership** | Full control, self-hosted | Replit dependency |
| **Future development** | Easy to extend | Integration overhead |
| **Ongoing costs** | Just hosting + AI API | Plus Replit fees |

### What You Get

#### Pre-Launch (September 2026)

| Deliverable | Description |
|-------------|-------------|
| **Knowledge Base System** | AI model trained on product guide, 25 video transcripts, and agronomic decision logic extracted from Ryan McAllister and sales team |
| **Consultant Web Application** | Mobile-first progressive web app for recommendation and quote generation (unified system) |
| **Recommendation Engine** | Core AI logic that matches farmer inputs to appropriate products based on TAPS methodology |
| **Quoting Module** | Integrated quote generation (migrated from Replit app), flows directly from recommendations |
| **PDF Generator** | Professional recommendation and quote documents matching Yield Innovations branding |
| **Admin Dashboard** | View consultant usage, recommendation history, quote tracking, and system analytics |
| **Training Materials** | Documentation and training guide for consultant rollout at September meeting |

#### Post-Launch

| Deliverable | Description |
|-------------|-------------|
| **Soil Report Parser** (Phase 5) | AI-powered PDF/image processing to extract soil nutrient data from multiple lab formats. Field-by-field analysis. Automated soil summary generation. |
| **ERP Integration** (Phase 6) | AgVend API integration for order submission. Complete data flow from recommendation to order. |

### How It Works

**Inputs:**

- **Farmer questionnaire (primary):** Standard questions that capture 95% of what's needed:
  - Acreage by crop (corn, soybeans, wheat, specialty crops)
  - Planter setup (in-furrow, 2x2, 2x2x2, tubular vs in-dirt)
  - Current products and rates
  - Nitrogen approach (up-front vs sidedress, 28%/32%/anhydrous, Y-drops)
  - Fungicide timing and frequency
  - Sprayer ownership (critical: if no sprayer, eliminates YieldBuilder, LeafBond, and most Nanotech products)

- **Soil analysis report (secondary):** Optional PDF/photo upload to extract organic matter %, CEC, and % of fields below critical levels

**Outputs:**

- **Product Recommendation:** Best agronomic product for each application point (in-furrow, 2x2, sidedress, foliar) with recommended rates
- **Talking Points:** Why Yield Innovations products are better than what the farmer currently uses (ingredient comparisons)
- **PDF Summary:** Professional recommendation document matching Yield Innovations branding

*Note: The tool recommends products and rates. Consultants handle price conversations and volume adjustments (e.g., 2.5 gal instead of 3 gal to hit a budget). Future enhancement: consultant-managed pricing within the system.*

**Technical Requirements:**

- Mobile-first responsive design (phone/tablet optimized)
- Works on low-bandwidth connections
- Photo upload capability for paper soil reports
- Consultant authentication (white-labeled for Yield Innovations)

## 3. Scope of Work

### Pre-Launch (Phases 0-4)

| Phase | Description |
|-------|-------------|
| **Phase 0:** Foundations | • Cloud infrastructure and hosting setup<br>• System monitoring and error tracking<br>• Process product guide, videos, and training materials into knowledge base<br>• Export and audit McKenna's Replit app<br>• Decision tree sessions with Ryan |
| **Phase 1:** Recommendation Engine | • Mobile-first web app (works on phones/tablets)<br>• Questionnaire UI with Ryan's standard questions<br>• Decision tree logic mapping farmer inputs to products<br>• Talking points generation (why our products are better)<br>• Branded PDF generation<br>• Simple soil test input (OM%, CEC, critical levels)<br>• Testing against known-good recommendations |
| **Phase 2:** Quoting Integration | • Migrate Replit quoting logic into the app<br>• Add consultant login and authentication<br>• Single unified app: recommendation → quote |
| **Phase 3:** Production Hardening | • Performance optimization and security review<br>• Load testing for consultant rollout<br>• Model refinement based on real feedback |
| **Phase 4:** Launch Preparation | • Training materials and documentation<br>• Consultant onboarding sessions<br>• Go-live support |

### Post-Launch (Phases 5-6)

| Phase | Description |
|-------|-------------|
| **Phase 5:** Advanced Soil Test Processing | • AI-powered PDF/photo parsing of soil test reports<br>• Support for multiple lab formats<br>• Field-by-field analysis and aggregation<br>• Automated soil summary generation (replacing the manual process that takes a full day per customer) |
| **Phase 6:** ERP Integration | • Integrate with AgVend API<br>• Push orders from approved quotes<br>• Complete data flow: Recommendation → Quote → Order → ERP |

### Optional (Phase 7)

| Phase | Description |
|-------|-------------|
| **Phase 7:** Audio-to-Recommendation | • Record farmer conversations in the field<br>• AI-powered transcription<br>• Automatic extraction of questionnaire answers from natural conversation<br>• Hands-free operation during customer meetings |

## 4. Project Timeline

### Pre-Launch

| Feb - Mar | Mar - May | May - Jun | Jun - Jul | Jul - Aug | Sep 2-3 |
|:---------:|:---------:|:---------:|:---------:|:---------:|:-------:|
| Phase 0 | Phase 1 | Phase 2 | Phase 3 | Phase 4 | **Launch** |
| Foundations | Recommendation Engine | Quoting | Hardening | Launch Prep | Rollout Meeting |

### Post-Launch

| Q3 / Q4 2026 | Q4 2026 |
|:------------:|:-------:|
| Phase 5 | Phase 6 |
| Soil Test Processing | ERP Integration |

**Target:** Consultant Rollout Meeting on September 2-3, 2026

### Critical Path Dependencies

- **Ryan McAllister availability:** Decision tree and question flow sessions are the primary bottleneck
- **Sample soil reports:** Need 3-5 diverse examples for testing
- **Historical recommendation data:** If available, improves model accuracy
- **Product guide PDF:** Required for Phase 0 (received)
- **Replit app access:** Required for Phase 0 quoting module review

## 5. Investment

### Value Context

This system enables Yield Innovations to scale from 26 to 100+ consultants without proportionally growing the sales team. Currently, 3-4 sales people are the bottleneck for every consultant recommendation. At $80-100K fully loaded per sales hire, avoiding 2-3 additional hires represents $160-300K/year in savings, meaning this tool pays for itself within 3-6 months of deployment.

Custom AI recommendation systems range from $75,000-$150,000 at mid-tier agencies, and $150,000-$500,000+ at enterprise agencies. The pricing below reflects independent consultant rates while accounting for the AI complexity, knowledge extraction consulting, and the firm September 1 deadline.

### Phase Investment

#### Pre-Launch (Phases 0-4)

| Phase | Description | Investment |
|-------|-------------|------------|
| **Phase 0:** Foundations | Infrastructure, knowledge base, Replit audit, Ryan sessions | $15,000 |
| **Phase 1:** Recommendation Engine | Mobile app, questionnaire, decision tree, talking points, PDFs | $30,000 |
| **Phase 2:** Quoting Integration | Migrate quoting, authentication, beta testing | $12,000 |
| **Phase 3:** Production Hardening | Performance, security, load testing, model refinement | $6,000 |
| **Phase 4:** Launch Preparation | Training materials, onboarding, documentation | $7,000 |
| **Pre-Launch Total** | | **$70,000** |

#### Post-Launch (Phases 5-6)

| Phase | Description | Investment |
|-------|-------------|------------|
| **Phase 5:** Advanced Soil Test Processing | AI-powered parsing, multi-format support, automated summaries | $12,000 |
| **Phase 6:** ERP Integration | AgVend API, order flow automation | $10,000 |
| **Post-Launch Total** | | **$22,000** |

#### Optional (Phase 7)

| Phase | Description | Investment |
|-------|-------------|------------|
| **Phase 7:** Audio-to-Recommendation | Record conversations, AI transcription, hands-free operation | TBD |

| Summary | Investment |
|---------|------------|
| **Pre-Launch (Phases 0-4)** | $70,000 |
| **Post-Launch (Phases 5-6)** | $22,000 |
| **Total** | **$92,000** |

### What's Included

**Pre-Launch Technical Deliverables:**

- Mobile-first progressive web app (works on phones/tablets in the field)
- Dynamic questionnaire system (Ryan's standard questions)
- Decision tree logic mapping farmer inputs to product recommendations
- Talking points generation (ingredient comparisons vs competitor products)
- Simple soil test input (manual entry of OM%, CEC, critical levels)
- Professional PDF generation (branded recommendation documents)
- Integrated quoting module (replaces Replit app)
- Admin dashboard (usage analytics, recommendation history)

**Post-Launch Technical Deliverables:**

- AI-powered soil report parsing (PDF upload, image capture) - Phase 5
- Automated soil summary document generation - Phase 5
- AgVend API integration for order submission - Phase 6

**Consulting & Knowledge Work:**

- Structured sessions with Ryan McAllister to extract decision logic
- Documentation of recommendation rules and edge cases
- Validation against historical recommendations
- Consultant training and rollout support for September meeting

### Payment Schedule

#### Pre-Launch

| Milestone | Amount | Trigger |
|-----------|--------|---------|
| **Project Kickoff** | $10,500 (15%) | Contract signed, work begins |
| **Phase 0 Complete** | $10,500 (15%) | Infrastructure, knowledge ingestion, and Replit audit complete |
| **Phase 1 Complete** | $17,500 (25%) | Recommendation engine delivered and tested |
| **Phase 2 Complete** | $10,500 (15%) | Quoting integrated, authentication working |
| **Phase 3 Complete** | $7,000 (10%) | Production hardening complete |
| **Phase 4 Complete** | $14,000 (20%) | Training delivered, consultants onboarded |
| **Pre-Launch Total** | **$70,000** | |

#### Post-Launch

| Milestone | Amount | Trigger |
|-----------|--------|---------|
| **Phase 5 Complete** | $12,000 | Soil test processing live, automated summaries operational |
| **Phase 6 Complete** | $10,000 | AgVend integration live, order flow operational |
| **Post-Launch Total** | **$22,000** | |

Payments due within 30 days of milestone completion.

### Assumptions

- Client provides timely access to subject matter experts (Ryan McAllister, sales team)
- Product guide and training materials provided in digital format
- 3-5 sample soil reports with known-good recommendations for validation
- Access to McKenna's Replit app for review and logic extraction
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

After the 30-day post-launch support period, we recommend a monthly retainer for continued platform support and enhancements:

| Retainer Level | Hours/Month | Monthly Cost | Best For |
|----------------|-------------|--------------|----------|
| **Maintenance** | 5 hours | $750 | Bug fixes, minor updates, monitoring |
| **Growth** | 10 hours | $1,400 | Regular enhancements, new features, priority support |
| **Partnership** | 20 hours | $2,600 | Ongoing development, strategic improvements, dedicated availability |

Unused hours do not roll over. Additional hours billed at $175/hour. Retainer can be adjusted quarterly based on needs.

### Future Development

The platform is designed to grow with Yield Innovations. Beyond the post-launch phases, potential future enhancements include:

- **Consultant Platform:** Consultant-managed pricing and quoting, custom branding for dealer groups, farmer management and CRM features, enhanced offline mode, native mobile apps
- **Integrations:** Additional ERP systems, precision ag platform connections, direct soil lab integrations

These enhancements can be scoped as feature sprints, retainer engagements, or discovery projects.

## 6. Terms and Conditions

**Project Scope:** The scope of work as defined in this proposal includes AI model development, web application development, and integration work. Any additional services or changes to the scope will be documented and may be subject to additional charges.

**Payment Terms:** Payments are aligned to project phases, with a reduced upfront commitment. See Payment Schedule above for details. Payment is due within 30 days of milestone completion and invoice issuance.

**Project Timeline:** The project is to be completed within the agreed-upon timeframe, subject to delays caused by unforeseen circumstances or late delivery of required materials (sample data, SME availability, feedback). Timely feedback and approvals from the client are essential to maintain the September 1 deadline.

**Intellectual Property Rights:** Upon full payment, the client will own the application, trained models, and all project deliverables. Essential retains the right to use general methodologies and non-proprietary techniques in future projects.

**Confidentiality:** Both parties agree to keep any shared proprietary information confidential, including the TAPS methodology, product formulations, customer data, and recommendation logic.

**Data Security:** All customer and farmer data will be stored securely with encryption at rest and in transit. Access limited to authorized consultants only.

**Warranty and Support:** Essential provides a 30-day post-launch support period to address technical issues and minor adjustments. Extended support and maintenance agreements available upon request.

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
3. **Provide sample materials:** 3-5 soil report examples, Replit app access, MS365 account for file sharing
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
