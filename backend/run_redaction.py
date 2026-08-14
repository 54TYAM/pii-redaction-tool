"""
CLI Runner — Command-line interface for the PII redaction pipeline.

Usage:
    python run_redaction.py <input.pdf> [-o output.docx] [--threshold 0.35]
"""

import sys
import os
import argparse
import json

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from redactor.pipeline import run_pipeline
from redactor.docx_writer import create_redacted_docx


def main():
    parser = argparse.ArgumentParser(
        description="PII Redaction Tool — Detect and redact PII from PDF documents.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python run_redaction.py "Red Herring Prospectus.pdf"
  python run_redaction.py input.pdf -o output/redacted.docx --threshold 0.3
        """,
    )
    parser.add_argument(
        "input_pdf",
        help="Path to the input PDF file.",
    )
    parser.add_argument(
        "-o", "--output",
        default=None,
        help="Path for the output DOCX file. Default: <input>_redacted.docx",
    )
    parser.add_argument(
        "--threshold",
        type=float,
        default=0.35,
        help="Minimum confidence score for PII detection (0.0–1.0). Default: 0.35",
    )
    parser.add_argument(
        "--stats-json",
        default=None,
        help="Path to save detection statistics as JSON.",
    )

    args = parser.parse_args()

    # Validate input
    if not os.path.exists(args.input_pdf):
        print(f"❌ Error: File not found: {args.input_pdf}")
        sys.exit(1)

    # Default output path
    if args.output is None:
        base = os.path.splitext(args.input_pdf)[0]
        args.output = f"{base}_redacted.docx"

    # Ensure output directory exists
    output_dir = os.path.dirname(args.output)
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)

    print("=" * 60)
    print("  PII Redaction Tool — Scaler AI Labs Assignment")
    print("=" * 60)
    print(f"  Input:     {args.input_pdf}")
    print(f"  Output:    {args.output}")
    print(f"  Threshold: {args.threshold}")
    print("=" * 60)

    # Run pipeline
    result = run_pipeline(args.input_pdf, score_threshold=args.threshold)

    # Generate DOCX
    create_redacted_docx(
        redacted_text=result.redacted_text,
        output_path=args.output,
        detections=result.detections,
        stats=result.stats,
        original_pdf_name=os.path.basename(args.input_pdf),
    )

    # Save stats JSON if requested
    if args.stats_json:
        stats_data = {
            "page_count": result.page_count,
            "total_pii_found": result.total_pii_found,
            "detection_counts": result.stats,
            "sample_detections": result.detections[:50],
        }
        with open(args.stats_json, "w", encoding="utf-8") as f:
            json.dump(stats_data, f, indent=2, ensure_ascii=False)
        print(f"📊 Stats saved to: {args.stats_json}")

    print(f"\n🎉 Done! Redacted document saved to: {args.output}")


if __name__ == "__main__":
    main()
