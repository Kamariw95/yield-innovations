#!/usr/bin/env python3
"""Split large PDFs into smaller chunks."""

import os
import re
import sys
from PyPDF2 import PdfReader, PdfWriter


def extract_start_page(filename):
    """Extract the starting page number from filename like 'product-guide-pages-026-050.pdf'."""
    match = re.search(r'pages-(\d+)-(\d+)', filename)
    if match:
        return int(match.group(1))
    return 1  # Default to 1 if pattern not found


def split_pdf(input_path, pages_per_chunk=5):
    """Split a PDF into smaller chunks.

    Args:
        input_path: Path to the input PDF file
        pages_per_chunk: Number of pages per output file (default: 5)
    """
    reader = PdfReader(input_path)
    total_pages = len(reader.pages)

    # Get base name and directory
    dir_path = os.path.dirname(input_path)
    base_name = os.path.basename(input_path)

    # Extract the original starting page number from filename
    original_start = extract_start_page(base_name)

    print(f"Splitting {input_path}")
    print(f"Total pages: {total_pages}")
    print(f"Original page range starts at: {original_start}")
    print(f"Pages per chunk: {pages_per_chunk}")

    chunk_num = 1
    for start_page in range(0, total_pages, pages_per_chunk):
        end_page = min(start_page + pages_per_chunk, total_pages)

        writer = PdfWriter()
        for page_num in range(start_page, end_page):
            writer.add_page(reader.pages[page_num])

        # Calculate actual page numbers based on original document
        actual_start = original_start + start_page
        actual_end = original_start + end_page - 1

        # Create output filename with actual page numbers
        output_name = f"product-guide-pages-{actual_start:03d}-{actual_end:03d}.pdf"
        output_path = os.path.join(dir_path, output_name)

        with open(output_path, 'wb') as output_file:
            writer.write(output_file)

        print(f"  Created: {output_name} (pages {actual_start}-{actual_end})")
        chunk_num += 1

    print(f"Done! Created {chunk_num - 1} chunks.\n")


if __name__ == "__main__":
    # Default PDFs to split
    base_dir = "/Users/kamariw/Documents/projects/triag-products/data/knowledge/product-guide"

    pdfs_to_split = [
        os.path.join(base_dir, "product-guide-pages-026-050.pdf"),
        os.path.join(base_dir, "product-guide-pages-076-092.pdf"),
    ]

    pages_per_chunk = 5  # Adjust as needed

    if len(sys.argv) > 1:
        # If command line args provided, use those as input files
        pdfs_to_split = sys.argv[1:]

    for pdf_path in pdfs_to_split:
        if os.path.exists(pdf_path):
            split_pdf(pdf_path, pages_per_chunk)
        else:
            print(f"File not found: {pdf_path}")
