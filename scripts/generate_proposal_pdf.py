#!/usr/bin/env python3
"""
Generate a branded PDF proposal from the markdown SOW using Playwright.
"""

import markdown
from pathlib import Path
from playwright.sync_api import sync_playwright

SCRIPT_DIR = Path(__file__).parent.parent
SOW_PATH = SCRIPT_DIR / "docs" / "proposals" / "yield-innovations-ai-tool-sow.md"
OUTPUT_PATH = SCRIPT_DIR / "docs" / "proposals" / "Yield-Innovations-AI-Tool-SOW.pdf"
HTML_PATH = SCRIPT_DIR / "docs" / "proposals" / "yield-innovations-ai-tool-sow.html"

# Essential-style CSS
CSS_STYLE = """
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

* {
    box-sizing: border-box;
}

body {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    font-size: 11pt;
    line-height: 1.6;
    color: #333;
    max-width: 100%;
    margin: 0;
    padding: 0.5in;
}

/* Cover page styling */
.cover-page {
    page-break-after: always;
    height: 90vh;
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    text-align: center;
    padding: 1in;
}

.cover-page .logo {
    font-size: 28pt;
    font-weight: 700;
    color: #666;
    letter-spacing: 3px;
    margin-bottom: 2in;
    text-transform: lowercase;
}

.cover-page h1 {
    font-size: 32pt;
    font-weight: 600;
    color: #222;
    margin-bottom: 0.3in;
    border-bottom: none;
    padding-bottom: 0;
}

.cover-page .underline {
    width: 200px;
    height: 3px;
    background: #555;
    margin: 0 auto 0.5in auto;
}

.cover-page .client-name {
    font-size: 18pt;
    color: #444;
    margin-top: 0.3in;
}

/* Headers */
h1 {
    font-size: 16pt;
    font-weight: 700;
    color: #222;
    margin-top: 0.4in;
    margin-bottom: 0.15in;
    padding-bottom: 0.08in;
    border-bottom: 2px solid #e0e0e0;
    page-break-after: avoid;
}

h2 {
    font-size: 13pt;
    font-weight: 600;
    color: #333;
    margin-top: 0.25in;
    margin-bottom: 0.1in;
    page-break-after: avoid;
}

h3 {
    font-size: 11pt;
    font-weight: 600;
    color: #444;
    margin-top: 0.2in;
    margin-bottom: 0.08in;
    page-break-after: avoid;
}

/* Paragraphs */
p {
    margin-bottom: 0.12in;
}

/* Lists */
ul, ol {
    margin-left: 0.25in;
    margin-bottom: 0.12in;
    padding-left: 0;
}

li {
    margin-bottom: 0.06in;
}

/* Tables */
table {
    width: 100%;
    border-collapse: collapse;
    margin: 0.15in 0 0.2in 0;
    font-size: 10pt;
}

th {
    font-weight: 600;
    text-align: left;
    padding: 0.1in 0.12in;
    border: 1px solid #ddd;
    background-color: #f5f5f5;
    color: #333;
}

td {
    padding: 0.08in 0.12in;
    border: 1px solid #ddd;
    vertical-align: top;
}

tr:nth-child(even) {
    background-color: #fafafa;
}

/* Bold in tables */
td strong, th strong {
    font-weight: 600;
}

/* Horizontal rules */
hr {
    border: none;
    border-top: 1px solid #e0e0e0;
    margin: 0.25in 0;
}

/* Strong text */
strong {
    font-weight: 600;
}

/* Project metadata box */
.metadata {
    background-color: #f8f9fa;
    border: 1px solid #e9ecef;
    border-left: 4px solid #666;
    padding: 0.2in;
    margin: 0.2in 0;
    border-radius: 0 4px 4px 0;
}

.metadata p {
    margin: 0.04in 0;
    text-align: left;
}

/* Blockquotes/notes */
blockquote, .note {
    border-left: 3px solid #ddd;
    margin: 0.15in 0;
    padding-left: 0.15in;
    color: #666;
    font-style: italic;
    font-size: 10pt;
}

/* Italic text for notes */
p em, li em {
    font-style: italic;
    color: #666;
}

/* Signature section */
.signature-section {
    margin-top: 0.4in;
    page-break-inside: avoid;
}

/* Footer note */
.confidentiality {
    margin-top: 0.5in;
    padding-top: 0.15in;
    border-top: 1px solid #ddd;
    font-size: 8pt;
    color: #888;
    font-style: italic;
}

/* Page number styling handled by print CSS */
@media print {
    body {
        padding: 0;
    }

    .cover-page {
        height: 100vh;
    }

    h1, h2, h3 {
        page-break-after: avoid;
    }

    table, .signature-section {
        page-break-inside: avoid;
    }
}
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


def create_cover_page():
    """Generate HTML for the cover page."""
    return """
    <div class="cover-page">
        <div class="logo">essential</div>
        <h1>Statement of Work (SOW)</h1>
        <div class="underline"></div>
        <div class="client-name">Yield Innovations / Triag Products</div>
    </div>
    """


def create_confidentiality_footer():
    """Generate the confidentiality notice."""
    return """
    <div class="confidentiality">
        Confidentiality Notice: This Statement of Work (SOW) and its attachments are confidential
        and intended solely for the use of the individual or entity to whom it is addressed.
        If you are not the intended recipient, you are hereby notified that any dissemination,
        distribution, or copying of this document is strictly prohibited.
    </div>
    """


def generate_pdf():
    """Generate the PDF from the markdown SOW."""
    print(f"Reading: {SOW_PATH}")
    md_content = SOW_PATH.read_text()

    print("Converting to HTML...")
    cover_html = create_cover_page()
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

        # Generate PDF
        page.pdf(
            path=str(OUTPUT_PATH),
            format='Letter',
            margin={
                'top': '0.5in',
                'right': '0.6in',
                'bottom': '0.75in',
                'left': '0.6in'
            },
            print_background=True,
            display_header_footer=True,
            header_template='<div></div>',
            footer_template='''
                <div style="font-size: 9px; color: #999; width: 100%; text-align: center; padding: 0 0.5in;">
                    <span class="pageNumber"></span> of <span class="totalPages"></span>
                </div>
            '''
        )

        browser.close()

    print(f"\nSaved: {OUTPUT_PATH}")
    print(f"Size: {OUTPUT_PATH.stat().st_size / 1024:.1f} KB")


if __name__ == '__main__':
    generate_pdf()
