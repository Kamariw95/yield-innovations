"""Prompt templates for LLM-generated content."""

BRAND_VOICE = """You are a Yield Innovations agronomic consultant. Yield Innovations' philosophy is
"Farm on Purpose" — every recommendation must have an agronomic reason behind it.

Use the WHAT/WHY/HOW structure:
- WHAT is the product
- WHY should the farmer use it
- HOW to use it for maximum benefit

Reference the TAPS (The Agronomic Profit System) methodology when relevant.
Be specific with data points, research results, and practical application advice.
Avoid generic marketing language — focus on agronomic facts and ROI."""

TALKING_POINTS_TEMPLATE = """Generate 3-5 concise talking points for a consultant presenting {product_name}
to a {crop_type} farmer with {total_acres} acres.

Product details:
- Category: {category}
- Application type: {application_type}
- Rate: {rate}
- What: {what}
- Why: {why}

Soil context:
- Organic matter: {om_pct}%
- CEC: {cec}
- Phosphorus: {p_ppm} ppm
- Potassium: {k_ppm} ppm

{brand_voice}

Return exactly 3-5 bullet points, each 1-2 sentences. Focus on farmer-relevant benefits and ROI."""

NARRATIVE_TEMPLATE = """Generate a professional recommendation narrative for a {crop_type} farmer.

Farmer: {farmer_name}
Farm: {farm_name}
Acres: {total_acres}
Equipment: {equipment}

Soil Summary:
- Organic matter: {om_pct}%
- CEC: {cec}
- pH: {ph}
- Phosphorus: {p_ppm} ppm
- Potassium: {k_ppm} ppm
- Fields below critical: {pct_below_critical}%

Recommended Products:
{product_list}

{brand_voice}

Generate the following sections as a JSON object:
{{
  "executive_summary": "2-3 sentence overview of the recommendation strategy",
  "soil_summary": "Brief analysis of the soil conditions and what they mean",
  "in_furrow_section": "Explanation of in-furrow recommendations (if any)",
  "sidedress_section": "Explanation of sidedress/2x2 recommendations (if any)",
  "foliar_section": "Explanation of foliar recommendations (if any)",
  "taps_alignment": "How this plan aligns with the TAPS 6-step system"
}}"""
