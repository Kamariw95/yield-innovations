#!/usr/bin/env python3
"""
Generate branded PDFs for Yield Innovations proposal documents.
Uses Playwright for PDF generation with Essential brand styling.
"""

import asyncio
import base64
import markdown
from pathlib import Path
from playwright.async_api import async_playwright

# Paths
PROJECT_ROOT = Path(__file__).parent.parent
PROPOSALS_DIR = PROJECT_ROOT / "docs" / "proposals"
ASSETS_DIR = PROJECT_ROOT / "assets"
OUTPUT_DIR = PROPOSALS_DIR

# Load logo as base64
LOGO_PATH = ASSETS_DIR / "essential-logo.png"
with open(LOGO_PATH, "rb") as f:
    LOGO_BASE64 = base64.b64encode(f.read()).decode()

# Essential Brand Colors
COLORS = {
    "off_black": "#3A2E47",
    "white": "#FFFFFF",
    "electric_lime": "#D0F900",
    "electric_violet": "#9C29FF",
    "picton_blue": "#53D1FF",
    "calm_purple": "#5E4B6B",  # Muted, calming purple for headers
    "neutral_purple": "#7B6B8A",  # Neutral purple for accents
}

# CSS Styling with Essential branding
CSS_STYLES = f"""
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Source+Serif+4:wght@400;500;600&display=swap');

:root {{
    --off-black: {COLORS['off_black']};
    --calm-purple: {COLORS['calm_purple']};
    --neutral-purple: {COLORS['neutral_purple']};
}}

@page {{
    margin: 0.75in 0.65in;
}}

* {{
    box-sizing: border-box;
}}

body {{
    font-family: 'Source Serif 4', Georgia, serif;
    font-size: 11pt;
    line-height: 1.65;
    color: var(--off-black);
    max-width: 100%;
    margin: 0;
    padding: 0;
    background: white;
}}

/* Top logo - centered above title */
.top-logo {{
    text-align: center;
    margin-bottom: 0.3in;
}}

.top-logo img {{
    height: 28px;
    opacity: 0.85;
}}

h1 {{
    font-family: 'DM Sans', sans-serif;
    font-size: 18pt;
    font-weight: 800;
    color: var(--off-black);
    margin-top: 0.4in;
    margin-bottom: 0.15in;
    padding-bottom: 0.1in;
    border-bottom: 3px solid var(--calm-purple);
    letter-spacing: -0.3px;
    page-break-after: avoid;
}}

h2 {{
    font-family: 'DM Sans', sans-serif;
    font-size: 13pt;
    font-weight: 700;
    color: var(--off-black);
    margin-top: 0.25in;
    margin-bottom: 0.1in;
    page-break-after: avoid;
}}

h3 {{
    font-family: 'DM Sans', sans-serif;
    font-size: 11pt;
    font-weight: 600;
    color: var(--off-black);
    margin-top: 0.2in;
    margin-bottom: 0.08in;
    page-break-after: avoid;
}}

h4 {{
    font-family: 'DM Sans', sans-serif;
    font-size: 10pt;
    font-weight: 600;
    color: var(--calm-purple);
    margin-top: 0.15in;
    margin-bottom: 0.06in;
}}

p {{
    margin: 0 0 12px 0;
}}

strong {{
    font-weight: 700;
    color: var(--off-black);
}}

/* Tables */
table {{
    width: 100%;
    border-collapse: collapse;
    margin: 0.15in 0 0.2in 0;
    font-size: 10pt;
    font-family: 'DM Sans', sans-serif;
}}

th {{
    font-weight: 700;
    text-align: left;
    padding: 0.12in 0.15in;
    border: none;
    background-color: var(--off-black);
    color: white;
}}

th:first-child {{
    border-radius: 4px 0 0 0;
}}

th:last-child {{
    border-radius: 0 4px 0 0;
}}

td {{
    padding: 0.1in 0.15in;
    border-bottom: 1px solid #e0e0e0;
    vertical-align: top;
}}

tr:nth-child(even) {{
    background-color: #f8f8fa;
}}

tr:last-child td {{
    border-bottom: 2px solid var(--off-black);
}}

tr:last-child td:first-child {{
    border-radius: 0 0 0 4px;
}}

tr:last-child td:last-child {{
    border-radius: 0 0 4px 0;
}}

/* Lists */
ul, ol {{
    margin: 8px 0;
    padding-left: 24px;
}}

li {{
    margin-bottom: 4px;
}}

/* Code blocks */
code {{
    font-family: 'SF Mono', Consolas, monospace;
    font-size: 9pt;
    background: #f5f5f5;
    padding: 2px 6px;
    border-radius: 3px;
}}

pre {{
    background: var(--off-black);
    color: #e0e0e0;
    padding: 16px;
    border-radius: 6px;
    overflow-x: auto;
    font-size: 8pt;
    line-height: 1.4;
    margin: 16px 0;
}}

pre code {{
    background: none;
    padding: 0;
    color: inherit;
}}

/* Blockquotes */
blockquote {{
    border-left: 4px solid var(--calm-purple);
    margin: 16px 0;
    padding: 12px 20px;
    background: rgba(94, 75, 107, 0.05);
    font-style: italic;
}}

blockquote p {{
    margin: 0;
}}

/* Horizontal rules - subtle */
hr {{
    border: none;
    height: 1px;
    background: #e0e0e0;
    margin: 0.3in 0;
}}

/* Signature lines */
.signature-line {{
    border-bottom: 1px solid var(--off-black);
    min-width: 3in;
    display: inline-block;
    margin-left: 0.1in;
}}

/* Page breaks */
.page-break {{
    page-break-after: always;
}}

/* Footer - only shows on first page due to absolute positioning */
.footer {{
    display: none;
}}

/* Executive Summary specific */
.exec-summary h1 {{
    text-align: center;
    font-size: 24pt;
    border-bottom: none;
    margin-bottom: 0.1in;
}}

.exec-summary h2:first-of-type {{
    text-align: center;
    font-size: 12pt;
    font-weight: 500;
    border-bottom: none;
    color: var(--calm-purple);
    margin-top: 0;
    margin-bottom: 0.3in;
}}

/* Signature lines */
.signature-line {{
    border-bottom: 1px solid var(--off-black);
    min-width: 250px;
    display: inline-block;
}}

/* Checkboxes in lists */
li input[type="checkbox"] {{
    margin-right: 8px;
}}

/* Print optimizations */
@media print {{
    pre {{
        white-space: pre-wrap;
        word-wrap: break-word;
    }}

    table {{
        page-break-inside: avoid;
    }}

    h2, h3 {{
        page-break-after: avoid;
    }}
}}
"""

HTML_TEMPLATE = """<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>{title}</title>
    <style>{styles}</style>
</head>
<body class="{body_class}">
    <div class="top-logo">
        <img src="data:image/png;base64,{logo}" alt="Essential">
    </div>
    {content}
</body>
</html>
"""


def markdown_to_html(md_content: str, title: str = "", body_class: str = "") -> str:
    """Convert markdown to styled HTML."""
    # Configure markdown extensions
    md = markdown.Markdown(
        extensions=[
            'tables',
            'fenced_code',
            'codehilite',
            'toc',
            'nl2br',
        ]
    )

    html_content = md.convert(md_content)

    # Wrap in template
    return HTML_TEMPLATE.format(
        title=title,
        styles=CSS_STYLES,
        content=html_content,
        logo=LOGO_BASE64,
        body_class=body_class,
    )


async def generate_pdf(html_content: str, output_path: Path, browser):
    """Generate PDF from HTML content."""
    page = await browser.new_page()
    await page.set_content(html_content, wait_until='networkidle')

    # Wait for fonts to load
    await page.wait_for_timeout(1000)

    await page.pdf(
        path=str(output_path),
        format='Letter',
        print_background=True,
        prefer_css_page_size=True,
        display_header_footer=True,
        header_template='<div></div>',
        footer_template=f'''
            <div style="width: 100%; padding: 0 0.65in; display: flex; justify-content: space-between; align-items: center;">
                <img src="data:image/png;base64,{LOGO_BASE64}" style="height: 16px; opacity: 0.6;">
                <span style="font-family: system-ui, sans-serif; font-size: 9px; color: #3A2E47; opacity: 0.5;">
                    <span class="pageNumber"></span>
                </span>
            </div>
        ''',
    )

    await page.close()
    print(f"  Generated: {output_path.name}")


async def main():
    """Generate all PDFs."""
    print("\n=== Generating Essential-Branded PDFs ===\n")

    # Documents to generate
    documents = [
        {
            "input": "yield-innovations-executive-summary.md",
            "output": "Yield-Innovations-Executive-Summary.pdf",
            "title": "Executive Summary - Yield Innovations",
            "body_class": "exec-summary",
        },
        {
            "input": "yield-innovations-ai-tool-sow.md",
            "output": "Yield-Innovations-AI-Tool-SOW.pdf",
            "title": "Statement of Work - Yield Innovations",
            "body_class": "",
        },
        {
            "input": "yield-innovations-ai-tool-sow-phase0-1.md",
            "output": "Yield-Innovations-AI-Tool-SOW-Phase0-1.pdf",
            "title": "Statement of Work (Phases 0-1) - Yield Innovations",
            "body_class": "",
        },
        {
            "input": "yield-innovations-project-schedule.md",
            "output": "Yield-Innovations-Project-Schedule.pdf",
            "title": "Project Schedule - Yield Innovations",
            "body_class": "",
        },
        {
            "input": "yield-innovations-project-schedule-v2.md",
            "output": "Yield-Innovations-Project-Schedule-v2.pdf",
            "title": "Project Schedule (Revised) - Yield Innovations",
            "body_class": "",
        },
    ]

    async with async_playwright() as p:
        # Launch browser
        browser = await p.chromium.launch()

        for doc in documents:
            input_path = PROPOSALS_DIR / doc["input"]
            output_path = OUTPUT_DIR / doc["output"]

            if not input_path.exists():
                print(f"  Skipping {doc['input']} (not found)")
                continue

            print(f"Processing: {doc['input']}")

            # Read markdown
            md_content = input_path.read_text()

            # Convert to HTML
            html_content = markdown_to_html(
                md_content,
                title=doc["title"],
                body_class=doc["body_class"],
            )

            # Save HTML for debugging (optional)
            html_path = OUTPUT_DIR / doc["output"].replace(".pdf", ".html")
            html_path.write_text(html_content)

            # Generate PDF
            await generate_pdf(html_content, output_path, browser)

        await browser.close()

    print("\n=== PDF Generation Complete ===\n")
    print("Generated files:")
    for doc in documents:
        output_path = OUTPUT_DIR / doc["output"]
        if output_path.exists():
            size_kb = output_path.stat().st_size / 1024
            print(f"  - {doc['output']} ({size_kb:.1f} KB)")


if __name__ == "__main__":
    asyncio.run(main())
