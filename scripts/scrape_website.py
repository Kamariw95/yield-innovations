#!/usr/bin/env python3
"""
Scrape Yield Innovations website for knowledge base content.

Usage:
    python3 scrape_website.py
"""

import re
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

SCRIPT_DIR = Path(__file__).parent.parent
OUTPUT_DIR = SCRIPT_DIR / "data" / "website"

# Key pages to scrape
PAGES = [
    # TAPS methodology
    ("taps", "/taps"),
    ("taps-step1-dry-fertilizer", "/dry"),
    ("taps-step2-spoon-feeding", "/spoon-feeding"),
    ("taps-step3-root-rot", "/root-rot"),
    ("taps-step4-crown-health", "/crown-health"),
    ("taps-step5-late-fungicide", "/late-fungicide"),
    ("taps-step6-nanotech", "/nanotech"),

    # Core pages
    ("about", "/about"),
    ("products", "/products"),
    ("innovations", "/innovations"),
    ("nanotechnology", "/nanotechnology"),

    # Products - In-Furrow Starters
    ("product-vitaliz-gold", "/product/vitaliz-gold"),
    ("product-vitaliz-silver", "/product/vitaliz-silver"),
    ("product-energiz-bolt", "/product/energiz-bolt"),
    ("product-energiz-spark", "/product/energiz-spark"),
    ("product-jumpstart-sb", "/product/jumpstart-sb"),

    # Products - Sidedress
    ("product-nkrease", "/product/nkrease"),
    ("product-sidemate", "/product/sidemate"),
    ("product-sideagvantagemax", "/product/sideagvantagemax"),
    ("product-znb", "/product/znb"),
    ("product-kickstart", "/product/kickstart"),

    # Products - Foliar
    ("product-elevate", "/product/elevate"),
    ("product-elevate-complete", "/product/elevate-complete"),
    ("product-kernelfiller", "/product/kernelfiller"),
    ("product-kernelfiller-complete", "/product/kernelfiller-complete"),
    ("product-podfiller", "/product/podfiller"),
    ("product-podfiller-complete", "/product/podfiller-complete"),
    ("product-headfiller", "/product/headfiller"),
    ("product-grainfiller", "/product/grainfiller"),

    # Products - Adjuvants
    ("product-nanophlow", "/product/nanophlow"),
    ("product-driftlock", "/product/driftlock"),
    ("product-leaflock", "/product/leaflock"),
    ("product-targetlock", "/product/targetlock"),
    ("product-triplebond", "/product/triplebond"),

    # Products - NanoBond line
    ("product-nanobond-ka", "/product/nanobond-ka"),
    ("product-nanobond-4z", "/product/nanobond-4z"),
    ("product-nanobond-zn", "/product/nanobond-zn"),
    ("product-nanobond-b", "/product/nanobond-b"),
    ("product-nanobond-mn", "/product/nanobond-mn"),

    # Products - Other
    ("product-humibond", "/product/humibond"),
    ("product-decomp", "/product/decomp"),
    ("product-revive", "/product/revive"),
]

BASE_URL = "https://www.yieldinnovations.com"


def clean_text(text: str) -> str:
    """Clean up scraped text."""
    # Remove excessive whitespace
    text = re.sub(r'\n{3,}', '\n\n', text)
    text = re.sub(r' {2,}', ' ', text)
    return text.strip()


def scrape_page(page, url: str) -> dict:
    """Scrape a single page and return structured content."""
    full_url = BASE_URL + url
    print(f"  Fetching: {full_url}")

    try:
        page.goto(full_url, wait_until='domcontentloaded', timeout=30000)
        page.wait_for_timeout(2000)  # Wait for JS

        # Get title
        title = page.title() or url

        # Get main content text
        body_text = page.inner_text('body')

        # Try to get just main content area if it exists
        try:
            main_content = page.inner_text('main') or page.inner_text('.content') or page.inner_text('#content')
        except:
            main_content = None

        content = main_content if main_content and len(main_content) > 200 else body_text

        return {
            'url': full_url,
            'title': title,
            'content': clean_text(content)
        }
    except Exception as e:
        print(f"  Error: {e}")
        return None


def save_markdown(name: str, data: dict, output_dir: Path):
    """Save scraped content as markdown."""
    output_dir.mkdir(parents=True, exist_ok=True)

    md_content = f"""# {data['title']}

**Source:** {data['url']}

---

{data['content']}
"""

    filepath = output_dir / f"{name}.md"
    with open(filepath, 'w') as f:
        f.write(md_content)
    print(f"  Saved: {filepath.name}")


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    print(f"Scraping {len(PAGES)} pages from yieldinnovations.com")
    print(f"Output: {OUTPUT_DIR}\n")

    with sync_playwright() as p:
        browser = p.webkit.launch(headless=True)
        page = browser.new_page()

        results = []
        for name, url in PAGES:
            print(f"\n[{len(results)+1}/{len(PAGES)}] {name}")
            data = scrape_page(page, url)
            if data:
                save_markdown(name, data, OUTPUT_DIR)
                results.append((name, data))
            time.sleep(1)  # Be polite

        browser.close()

    print(f"\n{'='*60}")
    print(f"Scraped {len(results)}/{len(PAGES)} pages")
    print(f"Output: {OUTPUT_DIR}")
    print('='*60)


if __name__ == '__main__':
    main()
