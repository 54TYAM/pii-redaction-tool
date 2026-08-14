"""
PII Redaction Pipeline — Orchestrates the full detect → anonymize → output workflow.

Flow:
  1. Extract text from PDF
  2. Run Presidio analysis with all recognizers
  3. Apply CIN/SEBI exclusion filter
  4. Resolve overlapping detections (longest match wins)
  5. Generate consistent fake replacements via persona linking
  6. Return redacted text + statistics
"""

import re
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass, field
from tqdm import tqdm

from presidio_analyzer import RecognizerResult

from .extractor import extract_pdf, ExtractedDocument
from .recognizers.registry import create_analyzer, get_active_entities
from .recognizers.cin_sebi_filter import filter_public_identifiers
from .persona import PersonaLinker


@dataclass
class RedactionResult:
    """Result of the redaction pipeline."""
    original_text: str
    redacted_text: str
    detections: List[Dict] = field(default_factory=list)
    stats: Dict[str, int] = field(default_factory=dict)
    page_count: int = 0
    total_pii_found: int = 0


def resolve_overlaps(results: List[RecognizerResult]) -> List[RecognizerResult]:
    """
    Resolve overlapping detections — longest match wins, higher score breaks ties.

    When two detections overlap, keep the one with the longer span.
    If spans are equal length, keep the one with the higher confidence score.
    """
    if not results:
        return []

    # Sort by start position, then by length (descending), then by score (descending)
    sorted_results = sorted(
        results,
        key=lambda r: (r.start, -(r.end - r.start), -r.score),
    )

    resolved = [sorted_results[0]]
    for current in sorted_results[1:]:
        last = resolved[-1]
        if current.start >= last.end:
            # No overlap
            resolved.append(current)
        elif (current.end - current.start) > (last.end - last.start):
            # Current is longer — replace the last one
            resolved[-1] = current
        # else: current is overlapping and shorter/equal, skip it

    return resolved


def redact_text(text: str, analyzer, persona: PersonaLinker,
                entities: Optional[List[str]] = None,
                score_threshold: float = 0.35) -> Tuple[str, List[Dict]]:
    """
    Detect and redact PII in a text string.

    Args:
        text: Input text to redact.
        analyzer: Configured Presidio AnalyzerEngine.
        persona: PersonaLinker for consistent replacements.
        entities: List of entity types to detect (defaults to all active).
        score_threshold: Minimum confidence score to keep a detection.

    Returns:
        Tuple of (redacted_text, list_of_detection_dicts).
    """
    if not text or not text.strip():
        return text, []

    if entities is None:
        entities = get_active_entities()

    # Run Presidio analysis
    results = analyzer.analyze(
        text=text,
        language="en",
        entities=entities,
        score_threshold=score_threshold,
    )

    # Filter out public identifiers (CIN, SEBI, ISIN)
    results = filter_public_identifiers(text, results)

    # Resolve overlapping detections
    results = resolve_overlaps(results)

    if not results:
        return text, []

    # Sort detections by start position (descending) for safe replacement
    results_sorted = sorted(results, key=lambda r: r.start, reverse=True)

    detections = []
    redacted = text

    for result in results_sorted:
        original = text[result.start:result.end]
        replacement = persona.get_replacement(result.entity_type, original)

        # Apply replacement
        redacted = redacted[:result.start] + replacement + redacted[result.end:]

        detections.append({
            "entity_type": result.entity_type,
            "original": original,
            "replacement": replacement,
            "start": result.start,
            "end": result.end,
            "score": round(result.score, 3),
        })

    # Reverse detections list so they're in document order
    detections.reverse()
    return redacted, detections


def run_pipeline(pdf_path: str, score_threshold: float = 0.35) -> RedactionResult:
    """
    Run the full PII redaction pipeline on a PDF file.

    Args:
        pdf_path: Path to the input PDF file.
        score_threshold: Minimum confidence score for detections.

    Returns:
        RedactionResult with redacted text and statistics.
    """
    print("🔍 Extracting text from PDF...")
    doc = extract_pdf(pdf_path)

    print("🤖 Initializing PII detection engine...")
    analyzer = create_analyzer()
    persona = PersonaLinker()
    entities = get_active_entities()

    all_detections = []
    redacted_pages = []

    print(f"📄 Processing {doc.num_pages} pages...")
    for i, page_text in enumerate(tqdm(doc.page_texts, desc="Redacting pages")):
        if not page_text.strip():
            redacted_pages.append(page_text)
            continue

        redacted_page, page_detections = redact_text(
            page_text, analyzer, persona, entities, score_threshold
        )
        redacted_pages.append(redacted_page)
        all_detections.extend(page_detections)

    redacted_full = "\n\n".join(redacted_pages)
    stats = persona.get_stats()

    # Count total detections by type
    detection_counts = {}
    for d in all_detections:
        et = d["entity_type"]
        detection_counts[et] = detection_counts.get(et, 0) + 1

    result = RedactionResult(
        original_text=doc.full_text,
        redacted_text=redacted_full,
        detections=all_detections,
        stats=detection_counts,
        page_count=doc.num_pages,
        total_pii_found=len(all_detections),
    )

    print(f"\n✅ Redaction complete!")
    print(f"   Pages processed: {doc.num_pages}")
    print(f"   Total PII found: {len(all_detections)}")
    print(f"   Detection breakdown:")
    for entity_type, count in sorted(detection_counts.items()):
        print(f"     {entity_type}: {count}")

    return result
