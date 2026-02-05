#!/usr/bin/env python3
"""
Parse scraped product pages into structured JSON for AI consumption.
"""

import json
import re
from pathlib import Path

SCRIPT_DIR = Path(__file__).parent.parent
WEBSITE_DIR = SCRIPT_DIR / "data" / "website"
OUTPUT_DIR = SCRIPT_DIR / "data" / "knowledge"


def parse_product_page(filepath: Path) -> dict:
    """Extract structured data from a product markdown file."""
    content = filepath.read_text()

    # Extract product name from the content
    name_match = re.search(r'^([A-Z][A-Za-z™®]+(?:\s+[A-Za-z™®]+)*)\n(?:Our #1|A |The |An )', content, re.MULTILINE)
    if not name_match:
        # Try finding the product name after nav
        name_match = re.search(r'PHONE:.*?\n([A-Z][A-Za-z™®\s]+?)(?:\n|Our|A |The )', content, re.DOTALL)

    product_name = name_match.group(1).strip() if name_match else filepath.stem.replace('product-', '').replace('-', ' ').title()

    # Extract sections
    sections = {}

    # What is it
    what_match = re.search(r'WHAT IS IT\??\n(.+?)(?=WHY USE IT|HOW TO USE|$)', content, re.DOTALL | re.IGNORECASE)
    if what_match:
        sections['what'] = clean_section(what_match.group(1))

    # Why use it
    why_match = re.search(r'WHY USE IT\??\n(.+?)(?=HOW TO USE|ANALYSIS|$)', content, re.DOTALL | re.IGNORECASE)
    if why_match:
        sections['why'] = clean_section(why_match.group(1))

    # How to use it
    how_match = re.search(r'HOW TO USE IT\??\n(.+?)(?=ANALYSIS|DERIVED|TESTIMONIALS|$)', content, re.DOTALL | re.IGNORECASE)
    if how_match:
        sections['how'] = clean_section(how_match.group(1))

    # Analysis (NPK)
    analysis_match = re.search(r'ANALYSIS\n([\d\-\.A-Za-z\s]+?)(?=\n[A-Z]|DERIVED|$)', content)
    if analysis_match:
        sections['analysis'] = analysis_match.group(1).strip()

    # Derived from
    derived_match = re.search(r'DERIVED FROM:?\n(.+?)(?=TESTIMONIALS|FEATURE|INTERESTED|FARM ON|$)', content, re.DOTALL)
    if derived_match:
        sections['derived_from'] = clean_section(derived_match.group(1))

    # Extract application rates from "how" section
    rates = extract_rates(sections.get('how', ''))

    # Determine category based on filename and content
    category = determine_category(filepath.stem, content)

    # Determine crops
    crops = extract_crops(content)

    # Determine equipment/application type
    application_type = extract_application_type(content, category)

    return {
        'name': product_name,
        'slug': filepath.stem.replace('product-', ''),
        'category': category,
        'crops': crops,
        'application_type': application_type,
        'application_rates': rates,
        'analysis': sections.get('analysis', ''),
        'what': sections.get('what', ''),
        'why': sections.get('why', ''),
        'how': sections.get('how', ''),
        'derived_from': sections.get('derived_from', ''),
    }


def clean_section(text: str) -> str:
    """Clean up section text."""
    # Remove arrows and excessive whitespace
    text = re.sub(r'➔\s*', '', text)
    text = re.sub(r'\n{2,}', '\n', text)
    text = text.strip()
    # Truncate at common endings
    for ending in ['TESTIMONIALS', 'FEATURE VIDEOS', 'INTERESTED IN', 'FARM ON PURPOSE', 'NOW OFFERING']:
        if ending in text:
            text = text[:text.index(ending)].strip()
    return text[:1500]  # Limit length


def extract_rates(how_text: str) -> list:
    """Extract application rates from how-to text."""
    rates = []
    # Common patterns: "1 qt./A.", "2-4 gal/A", "16 oz/A"
    rate_patterns = [
        r'(\d+(?:-\d+)?(?:\.\d+)?)\s*(qt|gal|oz|pt|lb)\.?/?[Aa]\.?',
        r'(\d+(?:-\d+)?(?:\.\d+)?)\s*(quart|gallon|ounce|pint|pound)s?\s*per\s*acre',
    ]
    for pattern in rate_patterns:
        matches = re.findall(pattern, how_text, re.IGNORECASE)
        for match in matches:
            rates.append(f"{match[0]} {match[1]}/A")
    return list(set(rates))


def determine_category(slug: str, content: str) -> str:
    """Determine product category."""
    slug_lower = slug.lower()
    content_lower = content.lower()

    if any(x in slug_lower for x in ['vitaliz', 'energiz', 'jumpstart', 'hopperstart']):
        return 'in-furrow-starter'
    elif any(x in slug_lower for x in ['nkrease', 'sidemate', 'sideagvantage', 'znb']):
        return 'sidedress'
    elif any(x in slug_lower for x in ['kickstart']):
        return 'starter'
    elif any(x in slug_lower for x in ['elevate', 'kernelfiller', 'podfiller', 'headfiller', 'grainfiller']):
        return 'foliar'
    elif any(x in slug_lower for x in ['nanobond', 'nanodrycoat']):
        return 'nanotech-additive'
    elif any(x in slug_lower for x in ['driftlock', 'leaflock', 'targetlock', 'triplebond', 'nanophlow', 'watersoft', 'foamaway', 'triplerinse', 'igniter', 'inferno', 'cobsafe']):
        return 'adjuvant'
    elif any(x in slug_lower for x in ['humibond', 'decomp', 'revive', 'sugarkick']):
        return 'specialty'
    else:
        return 'other'


def extract_crops(content: str) -> list:
    """Extract applicable crops from content."""
    crops = []
    content_lower = content.lower()

    crop_keywords = {
        'corn': ['corn', 'maize'],
        'soybeans': ['soybean', 'soybeans', 'beans'],
        'wheat': ['wheat'],
        'alfalfa': ['alfalfa'],
        'cotton': ['cotton'],
    }

    for crop, keywords in crop_keywords.items():
        if any(kw in content_lower for kw in keywords):
            crops.append(crop)

    return crops if crops else ['all']


def extract_application_type(content: str, category: str) -> list:
    """Extract application/equipment types."""
    types = []
    content_lower = content.lower()

    if 'in-furrow' in content_lower or 'in furrow' in content_lower or category == 'in-furrow-starter':
        types.append('in-furrow')
    if '2x2' in content_lower or 'two by two' in content_lower:
        types.append('2x2')
    if 'sidedress' in content_lower or category == 'sidedress':
        types.append('sidedress')
    if 'foliar' in content_lower or category == 'foliar':
        types.append('foliar')
    if 'y-drop' in content_lower:
        types.append('y-drop')
    if 'broadcast' in content_lower:
        types.append('broadcast')
    if 'dry' in content_lower and 'fertilizer' in content_lower:
        types.append('dry-blend')

    return types if types else ['general']


def parse_taps_pages() -> dict:
    """Parse TAPS methodology pages into structured format."""
    taps = {
        'overview': '',
        'steps': []
    }

    # Overview
    overview_file = WEBSITE_DIR / 'taps.md'
    if overview_file.exists():
        content = overview_file.read_text()
        # Extract the key overview text
        overview_match = re.search(r'THE AGRONOMIC PROFIT SYSTEM\n(.+?)(?=STEP 1|Why should)', content, re.DOTALL)
        if overview_match:
            taps['overview'] = clean_section(overview_match.group(1))

    # Steps
    step_files = [
        ('taps-step1-dry-fertilizer.md', 1, 'Critical Level Dry Fertilizer Application'),
        ('taps-step2-spoon-feeding.md', 2, 'Spoon Feeding Nutrition'),
        ('taps-step3-root-rot.md', 3, 'Root Rot Protection'),
        ('taps-step4-crown-health.md', 4, 'Crown Health & Disease Prevention'),
        ('taps-step5-late-fungicide.md', 5, 'Late Season Fungicide Applications'),
        ('taps-step6-nanotech.md', 6, 'Nanotechnology for Maximum Performance'),
    ]

    for filename, step_num, title in step_files:
        filepath = WEBSITE_DIR / filename
        if filepath.exists():
            content = filepath.read_text()
            # Extract main content
            main_match = re.search(r'STEP \d+[:\s]+[A-Z\s&]+\n(.+?)(?=YIELD INNOVATIONS|NOW OFFERING|LET\'S CHAT)', content, re.DOTALL)
            step_content = clean_section(main_match.group(1)) if main_match else ''

            taps['steps'].append({
                'step': step_num,
                'title': title,
                'content': step_content[:2000]
            })

    return taps


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # Parse all product pages
    products = []
    product_files = sorted(WEBSITE_DIR.glob('product-*.md'))

    print(f"Parsing {len(product_files)} product pages...")
    for filepath in product_files:
        print(f"  {filepath.name}")
        product = parse_product_page(filepath)
        products.append(product)

    # Parse TAPS methodology
    print("\nParsing TAPS methodology...")
    taps = parse_taps_pages()

    # Create combined knowledge base
    knowledge_base = {
        'taps': taps,
        'products': products,
        'categories': {
            'in-furrow-starter': 'Products applied in-furrow at planting time',
            'sidedress': 'Products applied as sidedress during growing season',
            'starter': 'Starter fertilizers and alternatives',
            'foliar': 'Foliar nutritional products applied to leaves',
            'nanotech-additive': 'Nanotechnology additives to enhance other products',
            'adjuvant': 'Tank mix adjuvants for spray applications',
            'specialty': 'Specialty products for specific needs',
        }
    }

    # Save full knowledge base
    output_path = OUTPUT_DIR / 'products.json'
    with open(output_path, 'w') as f:
        json.dump(knowledge_base, f, indent=2)
    print(f"\nSaved: {output_path}")

    # Create a simplified product lookup
    product_lookup = {p['slug']: {
        'name': p['name'],
        'category': p['category'],
        'crops': p['crops'],
        'application_type': p['application_type'],
        'rates': p['application_rates'],
        'analysis': p['analysis'],
    } for p in products}

    lookup_path = OUTPUT_DIR / 'product-lookup.json'
    with open(lookup_path, 'w') as f:
        json.dump(product_lookup, f, indent=2)
    print(f"Saved: {lookup_path}")

    # Summary
    print(f"\n{'='*60}")
    print(f"Products parsed: {len(products)}")
    print(f"TAPS steps: {len(taps['steps'])}")
    print(f"\nCategories:")
    from collections import Counter
    cats = Counter(p['category'] for p in products)
    for cat, count in cats.most_common():
        print(f"  {cat}: {count}")
    print('='*60)


if __name__ == '__main__':
    main()
