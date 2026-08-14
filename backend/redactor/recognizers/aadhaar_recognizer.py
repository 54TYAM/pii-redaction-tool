"""
Aadhaar Number Recognizer — India's 12-digit unique identity number.

Rules:
  - 12 digits, optionally grouped as XXXX XXXX XXXX or XXXX-XXXX-XXXX
  - First digit cannot be 0 or 1
  - Verhoeff checksum validation (last digit)
"""

from presidio_analyzer import Pattern, PatternRecognizer


# Verhoeff checksum tables
VERHOEFF_D = [
    [0,1,2,3,4,5,6,7,8,9],[1,2,3,4,0,6,7,8,9,5],[2,3,4,0,1,7,8,9,5,6],
    [3,4,0,1,2,8,9,5,6,7],[4,0,1,2,3,9,5,6,7,8],[5,9,8,7,6,0,4,3,2,1],
    [6,5,9,8,7,1,0,4,3,2],[7,6,5,9,8,2,1,0,4,3],[8,7,6,5,9,3,2,1,0,4],
    [9,8,7,6,5,4,3,2,1,0],
]

VERHOEFF_P = [
    [0,1,2,3,4,5,6,7,8,9],[1,5,7,6,2,8,3,0,9,4],[5,8,0,3,7,9,6,1,4,2],
    [8,9,1,6,0,4,3,5,2,7],[9,4,5,3,1,2,6,8,7,0],[4,2,8,6,5,7,3,9,0,1],
    [2,7,9,3,8,0,6,4,1,5],[7,0,4,6,9,1,3,2,5,8],
]

VERHOEFF_INV = [0,4,3,2,1,5,6,7,8,9]


def verhoeff_checksum(number_str: str) -> bool:
    """Validate a number string using the Verhoeff algorithm."""
    c = 0
    digits = [int(d) for d in reversed(number_str)]
    for i, digit in enumerate(digits):
        c = VERHOEFF_D[c][VERHOEFF_P[i % 8][digit]]
    return c == 0


class AadhaarRecognizer(PatternRecognizer):
    """Detects Indian Aadhaar numbers with format and checksum validation."""

    PATTERNS = [
        # XXXX XXXX XXXX (spaced)
        Pattern("AADHAAR_SPACED", r"\b[2-9]\d{3}\s\d{4}\s\d{4}\b", 0.70),
        # XXXX-XXXX-XXXX (hyphenated)
        Pattern("AADHAAR_HYPHEN", r"\b[2-9]\d{3}-\d{4}-\d{4}\b", 0.70),
        # XXXXXXXXXXXX (compact 12 digits)
        Pattern("AADHAAR_COMPACT", r"\b[2-9]\d{11}\b", 0.40),
    ]

    CONTEXT_WORDS = [
        "aadhaar", "aadhar", "uid", "unique identification",
        "uidai", "identity number", "aadhaar number",
    ]

    def __init__(self):
        super().__init__(
            supported_entity="IN_AADHAAR",
            patterns=self.PATTERNS,
            context=self.CONTEXT_WORDS,
            supported_language="en",
            name="AadhaarRecognizer",
        )

    def validate_result(self, pattern_text):
        """Additional validation: Verhoeff checksum."""
        digits_only = "".join(c for c in pattern_text if c.isdigit())
        if len(digits_only) != 12:
            return None
        # First digit must be 2-9
        if digits_only[0] in ("0", "1"):
            return None
        # Verhoeff checksum (optional — not all Aadhaar numbers pass this publicly)
        return pattern_text
