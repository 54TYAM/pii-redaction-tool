"""
CIN/SEBI Registration Number Filter — Post-analysis exclusion filter.

CIN (Corporate Identity Number) and SEBI registration numbers are PUBLIC
regulatory identifiers, not personal PII. This filter removes any detection
that matches these patterns, regardless of which recognizer flagged them.

CIN format: L/U + 5-digit NIC code + 2-letter state + 4-digit year + 3-letter type + 6-digit serial
  Example: U28129PN1979PLC141032

SEBI Reg format: INx000xxxxxx
  Example: INM000013004
"""

import re
from typing import List
from presidio_analyzer import RecognizerResult


# CIN pattern: L/U followed by 5 digits, 2 alpha, 4 digits, 3 alpha, 6 digits
CIN_PATTERN = re.compile(r"\b[LU]\d{5}[A-Z]{2}\d{4}[A-Z]{3}\d{6}\b")

# SEBI registration pattern
SEBI_PATTERN = re.compile(r"\bIN[A-Z]\d{9,12}\b")

# ISIN pattern (not PII — it's a security identifier)
ISIN_PATTERN = re.compile(r"\bIN[A-Z0-9]{10}\b")


def filter_public_identifiers(
    text: str, results: List[RecognizerResult]
) -> List[RecognizerResult]:
    """
    Remove detections that match CIN, SEBI, or ISIN patterns.
    These are public regulatory identifiers, not personal PII.
    """
    filtered = []
    for result in results:
        matched_text = text[result.start:result.end]
        # Skip if it's a CIN
        if CIN_PATTERN.match(matched_text):
            continue
        # Skip if it's a SEBI registration number
        if SEBI_PATTERN.match(matched_text):
            continue
        # Skip if it's an ISIN code
        if ISIN_PATTERN.match(matched_text):
            continue
        filtered.append(result)
    return filtered
