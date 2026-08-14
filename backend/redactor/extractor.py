"""
PDF Text Extractor — Extracts text from PDF files preserving structure.

Uses PyMuPDF (fitz) to extract text page-by-page, maintaining paragraph
boundaries and table structure for downstream PII detection.
"""

import pymupdf
from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class TextBlock:
    """A block of text extracted from the PDF with position metadata."""
    text: str
    page_number: int
    block_index: int
    is_table: bool = False
    bbox: Optional[tuple] = None  # (x0, y0, x1, y1)


@dataclass
class TableRow:
    """A structured table row — cells are kept as a list for positional detection."""
    cells: List[str]
    page_number: int
    row_index: int


@dataclass
class ExtractedDocument:
    """The full extracted document: text blocks + table rows."""
    blocks: List[TextBlock] = field(default_factory=list)
    table_rows: List[TableRow] = field(default_factory=list)
    full_text: str = ""
    page_texts: List[str] = field(default_factory=list)
    num_pages: int = 0


def extract_pdf(pdf_path: str) -> ExtractedDocument:
    """
    Extract text and tables from a PDF file.

    Args:
        pdf_path: Path to the PDF file.

    Returns:
        ExtractedDocument with blocks, table_rows, full_text, and page_texts.
    """
    doc = pymupdf.open(pdf_path)
    result = ExtractedDocument(num_pages=len(doc))

    for page_idx, page in enumerate(doc):
        page_num = page_idx + 1
        page_text_parts = []

        # Extract text blocks (paragraphs)
        blocks = page.get_text("blocks")
        for block_idx, block in enumerate(blocks):
            x0, y0, x1, y1, text, block_no, block_type = block
            if block_type == 0:  # Text block (not image)
                cleaned = text.strip()
                if cleaned:
                    tb = TextBlock(
                        text=cleaned,
                        page_number=page_num,
                        block_index=block_idx,
                        bbox=(x0, y0, x1, y1),
                    )
                    result.blocks.append(tb)
                    page_text_parts.append(cleaned)

        # Extract tables for structural/positional detection
        tables = page.find_tables()
        if tables and tables.tables:
            for table in tables.tables:
                for row_idx, row in enumerate(table.extract()):
                    cells = [cell.strip() if cell else "" for cell in row]
                    if any(cells):
                        tr = TableRow(
                            cells=cells,
                            page_number=page_num,
                            row_index=row_idx,
                        )
                        result.table_rows.append(tr)

        page_text = "\n".join(page_text_parts)
        result.page_texts.append(page_text)

    result.full_text = "\n\n".join(result.page_texts)
    doc.close()
    return result


def extract_text_simple(pdf_path: str) -> str:
    """Quick extraction — just the full text, no structure."""
    doc = pymupdf.open(pdf_path)
    texts = []
    for page in doc:
        texts.append(page.get_text())
    doc.close()
    return "\n\n".join(texts)
