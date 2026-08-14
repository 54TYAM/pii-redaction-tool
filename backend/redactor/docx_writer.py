"""
DOCX Writer — Generates a redacted .docx output file.

Creates a well-formatted Word document from the redacted text,
preserving section structure and headings.
"""

from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
import re
from typing import List, Dict


def create_redacted_docx(
    redacted_text: str,
    output_path: str,
    detections: List[Dict],
    stats: Dict[str, int],
    original_pdf_name: str = "Red Herring Prospectus",
):
    """
    Create a formatted .docx file from redacted text.

    Args:
        redacted_text: The fully redacted text.
        output_path: Path for the output .docx file.
        detections: List of detection dicts for the summary page.
        stats: Detection counts by entity type.
        original_pdf_name: Name of the original document.
    """
    doc = Document()

    # Set default font
    style = doc.styles["Normal"]
    font = style.font
    font.name = "Calibri"
    font.size = Pt(10)
    font.color.rgb = RGBColor(0x33, 0x33, 0x33)

    # ─── Title Page ───
    title = doc.add_heading("PII-Redacted Document", level=0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER

    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = subtitle.add_run(f"Original: {original_pdf_name}")
    run.font.size = Pt(12)
    run.font.color.rgb = RGBColor(0x66, 0x66, 0x66)

    doc.add_paragraph()  # spacer

    # ─── Redaction Summary ───
    summary_heading = doc.add_heading("Redaction Summary", level=1)

    total = sum(stats.values())
    summary = doc.add_paragraph()
    summary.add_run(f"Total PII instances detected and redacted: ").bold = False
    summary.add_run(f"{total}").bold = True

    # Stats table
    if stats:
        table = doc.add_table(rows=1, cols=2)
        table.style = "Light Shading Accent 1"
        hdr_cells = table.rows[0].cells
        hdr_cells[0].text = "PII Category"
        hdr_cells[1].text = "Count"

        # Entity type display names
        display_names = {
            "PERSON": "Full Names",
            "EMAIL_ADDRESS": "Email Addresses",
            "PHONE_NUMBER": "Phone Numbers",
            "COMPANY_NAME": "Company Names",
            "ADDRESS": "Physical Addresses",
            "US_SSN": "Social Security Numbers",
            "CREDIT_CARD": "Credit Card Numbers",
            "DATE_OF_BIRTH": "Dates of Birth",
            "IP_ADDRESS": "IP Addresses",
            "IN_PAN": "PAN Numbers",
            "IN_AADHAAR": "Aadhaar Numbers",
            "IN_DIN": "Director IDs (DIN)",
        }

        for entity_type, count in sorted(stats.items(), key=lambda x: -x[1]):
            row_cells = table.add_row().cells
            row_cells[0].text = display_names.get(entity_type, entity_type)
            row_cells[1].text = str(count)

    doc.add_paragraph()

    note = doc.add_paragraph()
    note.add_run("Note: ").bold = True
    note.add_run(
        "All personally identifiable information in this document has been replaced "
        "with fake but plausible alternatives. The same real person/entity is "
        "consistently replaced with the same fake identity throughout the document."
    )

    doc.add_page_break()

    # ─── Redacted Content ───
    doc.add_heading("Redacted Document Content", level=1)

    # Split text into pages (separated by double newlines that were page breaks)
    pages = redacted_text.split("\n\n")

    for i, page_text in enumerate(pages):
        if not page_text.strip():
            continue

        # Split into paragraphs
        paragraphs = page_text.split("\n")
        for para_text in paragraphs:
            para_text = para_text.strip()
            if not para_text:
                continue

            # Detect if it looks like a heading (ALL CAPS, or short and starts with caps)
            if (len(para_text) < 100 and para_text.isupper() and
                    not any(c.isdigit() for c in para_text[:3])):
                doc.add_heading(para_text.title(), level=2)
            elif para_text.startswith("SECTION") or para_text.startswith("CHAPTER"):
                doc.add_heading(para_text, level=2)
            else:
                doc.add_paragraph(para_text)

    # Save
    doc.save(output_path)
    print(f"📝 Redacted DOCX saved to: {output_path}")
    return output_path
