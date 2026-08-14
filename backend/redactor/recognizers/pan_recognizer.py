"""
PAN (Permanent Account Number) Recognizer — India's tax identification number.

Format: AAAPL1234C
  - First 3 chars: alphabetic (AAA)
  - 4th char: holder type (C=Company, P=Person, H=HUF, F=Firm, A=AOP, T=Trust, etc.)
  - 5th char: first letter of surname/name
  - Next 4: digits (0001-9999)
  - Last: alphabetic check letter
"""

import re
from presidio_analyzer import Pattern, PatternRecognizer


# Valid holder type codes for the 4th character
VALID_HOLDER_TYPES = set("ABCFGHLJPT")


class PanRecognizer(PatternRecognizer):
    """Detects Indian PAN numbers with holder-type validation."""

    PATTERNS = [
        Pattern(
            "INDIAN_PAN",
            r"\b[A-Z]{3}[ABCFGHLJPT][A-Z]\d{4}[A-Z]\b",
            0.80,
        ),
    ]

    CONTEXT_WORDS = [
        "pan", "permanent account number", "income tax",
        "tax identification", "pan number", "pan card",
    ]

    def __init__(self):
        super().__init__(
            supported_entity="IN_PAN",
            patterns=self.PATTERNS,
            context=self.CONTEXT_WORDS,
            supported_language="en",
            name="PanRecognizer",
        )
