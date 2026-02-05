#!/usr/bin/env python3
"""
Generate a branded PDF proposal from the markdown SOW using Playwright.
Version 2: Uses actual Essential brand assets.
"""

import base64
import markdown
from pathlib import Path
from playwright.sync_api import sync_playwright

SCRIPT_DIR = Path(__file__).parent.parent
SOW_PATH = SCRIPT_DIR / "docs" / "proposals" / "yield-innovations-ai-tool-sow.md"
OUTPUT_PATH = SCRIPT_DIR / "docs" / "proposals" / "Yield-Innovations-AI-Tool-SOW-v2.pdf"
HTML_PATH = SCRIPT_DIR / "docs" / "proposals" / "yield-innovations-ai-tool-sow-v2.html"
LOGO_PATH = SCRIPT_DIR / "assets" / "essential-logo.png"

# Essential Brand Colors
COLORS = {
    'off_black': '#3A2E47',
    'white': '#FFFFFF',
    'electric_lime': '#D0F900',
    'electric_violet': '#9C29FF',
    'picton_blue': '#53D1FF',
}

def get_logo_base64():
    """Read logo and convert to base64 for embedding."""
    with open(LOGO_PATH, 'rb') as f:
        return base64.b64encode(f.read()).decode('utf-8')

# Essential-style CSS with brand colors
CSS_STYLE = f"""
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800;900&family=Source+Serif+4:wght@400;500;600&display=swap');

:root {{
    --off-black: {COLORS['off_black']};
    --white: {COLORS['white']};
    --electric-lime: {COLORS['electric_lime']};
    --electric-violet: {COLORS['electric_violet']};
    --picton-blue: {COLORS['picton_blue']};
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
    padding: 0.6in;
}}

/* Cover page styling */
.cover-page {{
    page-break-after: always;
    height: 92vh;
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    text-align: center;
    padding: 1in;
    background: var(--white);
}}

.cover-page .logo {{
    margin-bottom: 2.5in;
}}

.cover-page .logo img {{
    height: 40px;
    width: auto;
}}

.cover-page h1 {{
    font-family: 'DM Sans', sans-serif;
    font-size: 36pt;
    font-weight: 700;
    color: var(--off-black);
    margin-bottom: 0.2in;
    border-bottom: none;
    padding-bottom: 0;
    letter-spacing: -0.5px;
}}

.cover-page .underline {{
    width: 80px;
    height: 4px;
    background: var(--electric-violet);
    margin: 0 auto 0.5in auto;
}}

.cover-page .client-name {{
    font-family: 'DM Sans', sans-serif;
    font-size: 16pt;
    font-weight: 500;
    color: var(--off-black);
    opacity: 0.8;
    margin-top: 0.3in;
}}

/* Headers */
h1 {{
    font-family: 'DM Sans', sans-serif;
    font-size: 18pt;
    font-weight: 800;
    color: var(--off-black);
    margin-top: 0.4in;
    margin-bottom: 0.15in;
    padding-bottom: 0.1in;
    border-bottom: 3px solid var(--electric-violet);
    page-break-after: avoid;
    letter-spacing: -0.3px;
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

/* Paragraphs */
p {{
    margin-bottom: 0.12in;
}}

/* Lists */
ul, ol {{
    margin-left: 0.25in;
    margin-bottom: 0.12in;
    padding-left: 0;
}}

li {{
    margin-bottom: 0.06in;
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
    color: var(--white);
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

tr:last-child td {{
    border-bottom: 2px solid var(--off-black);
}}

tr:last-child td:first-child {{
    border-radius: 0 0 0 4px;
}}

tr:last-child td:last-child {{
    border-radius: 0 0 4px 0;
}}

/* Alternating rows with subtle background */
tr:nth-child(even) {{
    background-color: #f8f8fa;
}}

/* Bold in tables */
td strong, th strong {{
    font-weight: 700;
}}

/* Horizontal rules */
hr {{
    border: none;
    border-top: 2px solid var(--electric-violet);
    margin: 0.3in 0;
    opacity: 0.3;
}}

/* Strong text */
strong {{
    font-weight: 600;
}}

/* Project metadata box */
.metadata {{
    background: linear-gradient(135deg, #f8f8fa 0%, #f0f0f4 100%);
    border: none;
    border-left: 4px solid var(--electric-violet);
    padding: 0.25in;
    margin: 0.25in 0;
    border-radius: 0 8px 8px 0;
}}

.metadata p {{
    margin: 0.05in 0;
    text-align: left;
    font-family: 'DM Sans', sans-serif;
    font-size: 10pt;
}}

/* Blockquotes/notes */
blockquote, .note {{
    border-left: 3px solid var(--picton-blue);
    margin: 0.15in 0;
    padding-left: 0.15in;
    color: var(--off-black);
    opacity: 0.8;
    font-style: italic;
    font-size: 10pt;
}}

/* Italic text for notes */
p em, li em {{
    font-style: italic;
    opacity: 0.8;
}}

/* Signature section */
.signature-section {{
    margin-top: 0.4in;
    page-break-inside: avoid;
}}

/* Footer note */
.confidentiality {{
    margin-top: 0.6in;
    padding-top: 0.2in;
    border-top: 1px solid #ddd;
    font-size: 8pt;
    color: var(--off-black);
    opacity: 0.6;
    font-style: italic;
    font-family: 'DM Sans', sans-serif;
}}

/* Page number styling handled by print CSS */
@media print {{
    body {{
        padding: 0;
    }}

    .cover-page {{
        height: 100vh;
    }}

    h1, h2, h3 {{
        page-break-after: avoid;
    }}

    table, .signature-section {{
        page-break-inside: avoid;
    }}
}}

/* Accent highlights */
.highlight {{
    background: linear-gradient(120deg, rgba(208,249,0,0.2) 0%, rgba(156,41,255,0.1) 100%);
    padding: 0.02in 0.05in;
    border-radius: 2px;
}}
"""


def process_markdown(md_content: str) -> str:
    """Convert markdown to HTML and add styling."""
    lines = md_content.split('\n')

    # Find where the metadata starts
    start_idx = 0
    for i, line in enumerate(lines):
        if line.startswith('**Project Title:**'):
            start_idx = i
            break

    # Extract metadata section (until first ---)
    metadata_lines = []
    content_start = start_idx
    for i, line in enumerate(lines[start_idx:], start_idx):
        if line.startswith('---'):
            content_start = i + 1
            break
        if line.strip():
            metadata_lines.append(line)

    # Build metadata HTML
    metadata_html = '<div class="metadata">\n'
    for line in metadata_lines:
        # Convert **text:** format to bold
        line = line.replace('**', '<strong>').replace('</strong>:', ':</strong>')
        if '<strong>' in line and '</strong>' not in line:
            line = line.replace('<strong>', '<strong>') + '</strong>'
        metadata_html += f'<p>{line}</p>\n'
    metadata_html += '</div>\n'

    # Process the rest
    remaining_content = '\n'.join(lines[content_start:])

    # Convert markdown to HTML
    md = markdown.Markdown(extensions=['tables', 'fenced_code'])
    content_html = md.convert(remaining_content)

    return metadata_html + content_html


def create_cover_page(logo_base64: str):
    """Generate HTML for the cover page."""
    return f"""
    <div class="cover-page">
        <div class="logo">
            <img src="data:image/png;base64,{logo_base64}" alt="Essential">
        </div>
        <h1>Statement of Work</h1>
        <div class="underline"></div>
        <div class="client-name">Yield Innovations / Triag Products</div>
    </div>
    """


def create_confidentiality_footer():
    """Generate the confidentiality notice."""
    return """
    <div class="confidentiality">
        <strong>Confidentiality Notice:</strong> This Statement of Work (SOW) and its attachments are confidential
        and intended solely for the use of the individual or entity to whom it is addressed.
        If you are not the intended recipient, you are hereby notified that any dissemination,
        distribution, or copying of this document is strictly prohibited.
    </div>
    """


def generate_pdf():
    """Generate the PDF from the markdown SOW."""
    print(f"Reading: {SOW_PATH}")
    md_content = SOW_PATH.read_text()

    print("Loading logo...")
    logo_base64 = get_logo_base64()

    print("Converting to HTML...")
    cover_html = create_cover_page(logo_base64)
    content_html = process_markdown(md_content)
    footer_html = create_confidentiality_footer()

    full_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <title>Statement of Work - Yield Innovations</title>
        <style>
        {CSS_STYLE}
        </style>
    </head>
    <body>
        {cover_html}
        {content_html}
        {footer_html}
    </body>
    </html>
    """

    # Save HTML for debugging
    HTML_PATH.write_text(full_html)
    print(f"HTML saved: {HTML_PATH}")

    print("Generating PDF with Playwright...")
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        # Load the HTML
        page.set_content(full_html, wait_until='networkidle')

        # Wait for fonts to load
        page.wait_for_timeout(1000)

        # Generate PDF
        page.pdf(
            path=str(OUTPUT_PATH),
            format='Letter',
            margin={
                'top': '0.6in',
                'right': '0.65in',
                'bottom': '0.85in',
                'left': '0.65in'
            },
            print_background=True,
            display_header_footer=True,
            header_template='<div></div>',
            footer_template=f'''
                <div style="font-family: 'DM Sans', sans-serif; font-size: 9px; color: {COLORS['off_black']}; opacity: 0.5; width: 100%; text-align: center; padding: 0 0.5in;">
                    <span class="pageNumber"></span> of <span class="totalPages"></span>
                </div>
            '''
        )

        browser.close()

    print(f"\nSaved: {OUTPUT_PATH}")
    print(f"Size: {OUTPUT_PATH.stat().st_size / 1024:.1f} KB")


if __name__ == '__main__':
    generate_pdf()
