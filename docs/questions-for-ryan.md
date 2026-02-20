# Questions for Ryan - Recommendation Engine Validation

**Context:** We've built a scoring engine based on the product guide data. The engine now:
- Uses Foundational vs Personalized classification from the product guide
- Applies TAPS step logic (Steps 2, 3, 4, 6)
- Scores adjuvants (LeafBond) separately from agronomic products
- Filters products based on sprayer ownership, equipment, and crop

Before going live, we need to validate our assumptions.

---

## Validating What We Built

### 1. Foundational Products
The product guide lists these as **Foundational** (recommend to nearly everyone):
- **Ethos Elite LFR** (Step 3 - Root Rot Protection)
- **Xyway LFR** (Step 4 - Crown Health)
- **NanoBond 4Z** (Step 6 - Nanotech)

Questions:
- Is NanoBond 4Z really Foundational, or is it more of an enhancer?
- When would you NOT recommend Ethos Elite or Xyway?
- Should Foundational products be recommended even if budget is tight?

### 2. TAPS Step Assignments
We're using TAPS steps to prioritize products:

| Step | Products | Our Logic |
|------|----------|-----------|
| Step 2 (Spoon Feeding) | Vitaliz, Energiz, NKreaSe, Kickstart, etc. | Personalized based on soil/equipment |
| Step 3 (Root Rot) | Ethos Elite LFR | High priority, broadly applicable |
| Step 4 (Crown Health) | Xyway LFR | High priority, broadly applicable |
| Step 6 (Nanotech) | NanoBond Zn/B/Mn/Ka, Nano DryCoat | Enhancers, lower priority |

Is this prioritization correct? Should Steps 3 and 4 always score higher than Step 2?

### 3. Choosing Between YieldStarters (Step 2)
For in-furrow starters, how do you choose:
- **Vitaliz Gold** vs **Vitaliz Silver** vs **Energiz Bolt** vs **Energiz Spark**?

We're guessing it's based on soil health needs and budget. What's the actual decision tree?

### 4. Choosing Between Sidedress Additives (Step 2)
For **NKreaSe** vs **Kickstart Plus** vs **SideMate** vs **SideAgVantage Max**:
- When do you choose each one?
- Is it driven by P need, K need, S need, or something else?

---

## Adjuvants (LeafBond Family)

From our discovery session, you mentioned:
> "If they don't have their own sprayer... it generally eliminates all leaf bond adjuvants"

### 5. Adjuvant Recommendations
We're scoring adjuvants separately and only showing them if the farmer owns their sprayer.

Questions:
- Should we recommend adjuvants at all, or leave that to the salesperson?
- Are there specific situations where you'd proactively recommend an adjuvant?
- Example: "If spraying pre-tassel fungicide on corn, recommend CobSafe 1Q"

---

## Soil Thresholds

### 6. Critical Levels
We're using these thresholds from the product guide:
- **P critical:** <15 ppm (Ohio State) → prioritize Kickstart Plus
- **K critical:** varies by CEC (88 ppm at CEC 5, 100 ppm at CEC 10, 125 ppm at CEC 20)
- **Low OM:** <3% → consider HumiBond
- **Sandy soil:** CEC ≤5 → more frequent applications needed
- **High pH:** >7.0 → Mn deficiency risk, consider NanoBond Mn

Are these thresholds correct? Any adjustments needed?

### 7. The 30% Rule
You mentioned: "If greater than 30% of soil tests are below critical level, prioritize Kickstart Plus. If less than 30%, prioritize NKreaSe."

Is this still the right threshold? Should it apply to other products too?

---

## Scoring Weights

### 8. Priority Order
We're currently boosting scores like this:

| Factor | Boost |
|--------|-------|
| Foundational product | +20 |
| TAPS Step 3 or 4 | +15 |
| TAPS Step 6 | +5 |
| Category match for slot | +15 to +9 |
| "Complete" variant | +10 |
| Soil flag match | +5 to +25 |

Does this priority order feel right? Should Foundational products always rank highest?

---

## Category Mapping

### 9. Application Categories
We mapped product guide categories to our system:

| Product | Guide Category | Our Category |
|---------|---------------|--------------|
| Ethos Elite LFR | Insecticide/Biofungicide | in-furrow-starter |
| Xyway LFR | Fungicide | in-furrow-starter |
| Nano DryCoat | Fertilizer Coating | specialty |
| SugarKick | Stress Mitigation/Biostimulant | specialty |
| HopperStart products | Hopper Box Treatment | starter |
| LeafBond adjuvants | Surfactant/Crop Oil/etc. | adjuvant |

Does this mapping make sense for how you think about products?

---

## Quick Validation

### 10. Walk Through a Recommendation
If a corn farmer has:
- P at 12 ppm, K at 90 ppm
- CEC of 15, OM at 2.5%
- Owns their sprayer
- Has in-furrow + 2x2 equipment

What would you recommend? We can compare our engine's output to your answer.

---

## Already Answered (from Discovery Session - Jan 23, 2026)

### A. Hard-to-Capture Factors
**Q:** What factors are hardest to capture in simple rules? Budget? Risk tolerance?

**Ryan's Answer:**
> "85% is what they're doing now, 15% is what their soil tests say."
> "If we can just give us the recommendation that's 90% of the way there, and then it's just a sales call."

On budget/price:
> "Let's say a guy wants Vitaliz Gold and we tell him it's $30 an acre. And he's like, 'I've been spending $22 now.' Well, we could switch him to another product... or we could use two and a half gallons at a lower rate... The tool just needs to say, this is the best product for that situation. And then let the salesman handle the rest."

### B. Importance of "Why" / Talking Points
**Q:** How important is the explanation to consultants?

**Ryan's Answer:**
> "Those are the things that just take years for us to teach consultants."
> "It's easy to ask all the questions and get what they're doing, but without a couple years of experience, our consultants don't know how to take what they are doing and then make a recommendation that's better."
> "In an ideal world... it could give them some talking points. Remind them, ours includes these ingredients that their product currently doesn't have."

### C. Rules vs Judgment
**Q:** Are recommendations more rule-based or nuanced judgment?

**Ryan's Answer:**
> "The last 5% is reading body language, things that AI tools cannot do."
> "If we can give us the recommendation that's 90% of the way there, and then it's just a sales call, then our consultants are going to have to know how to close the sale. That part they can do. It's the domain knowledge they don't have."

### D. Sprayer Ownership Impact
**Q:** How does sprayer ownership affect recommendations?

**Ryan's Answer:**
> "Generally speaking, if they don't have their own sprayer, it eliminates all products that are in the YieldBuilder family. It generally eliminates all LeafBond adjuvants, and most of the NanoTech family. If you don't have your own sprayer and you're hiring somebody else to do it, they generally are not going to spray our products. They're generally a competitor and they want to sell their own products."

---

## Implications for Our System

Based on these answers:

| Answer | Implication | Status |
|--------|-------------|--------|
| 85% what farmer does now | Don't over-engineer soil logic. Focus on matching their equipment/approach. | Implemented |
| Price is salesperson territory | Don't factor budget into scoring. Recommend best agronomic choice. | Implemented |
| Talking points are critical | Rationale and comparison talking points are the main value-add. | Needs enhancement |
| 90% is the goal | Don't aim for perfection. Get close, let salesperson handle edge cases. | Implemented |
| Sprayer ownership is key filter | Already filtering YieldBuilder, LeafBond, NanoTech for third-party sprayers. | Implemented |

---

## Next Steps

1. 30-min call to walk through these questions?
2. Or written answers work too

**Goal:** Make sure the engine reflects how YI actually makes decisions, not our assumptions.
