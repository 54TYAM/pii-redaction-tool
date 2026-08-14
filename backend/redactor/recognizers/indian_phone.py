"""
Indian Phone Number Recognizer — Custom Presidio recognizer for Indian phone formats.

Handles:
  - Mobile: +91 98765 43210, +91-9876543210, 09876543210
  - Landline: +91 22 40094400, +91 20 45053237
  - Spaced prefix: + 91 81081 14949
  - Toll-free: 1800-xxx-xxxx
"""

import re
from presidio_analyzer import Pattern, PatternRecognizer


class IndianPhoneRecognizer(PatternRecognizer):
    """Detects Indian phone numbers in various formats."""

    PATTERNS = [
        # +91 XXXXX XXXXX (mobile, 5+5 grouping)
        Pattern("IN_MOBILE_SPACED", r"\+\s*91[\s\-]?\d{5}[\s\-]?\d{5}", 0.85),
        # +91 XX XXXX XXXX (landline with STD code)
        Pattern("IN_LANDLINE", r"\+\s*91[\s\-]?\d{2,4}[\s\-]?\d{4}[\s\-]?\d{4}", 0.80),
        # +91 XXXXXXXXXX (10 digits, no space)
        Pattern("IN_MOBILE_COMPACT", r"\+\s*91[\s\-]?\d{10}", 0.85),
        # 0XX-XXXXXXXX (landline with leading 0)
        Pattern("IN_LANDLINE_ZERO", r"\b0\d{2,4}[\s\-]?\d{6,8}\b", 0.60),
        # 10-digit mobile without country code (starts with 6-9)
        Pattern("IN_MOBILE_BARE", r"\b[6-9]\d{4}[\s\-]?\d{5}\b", 0.50),
        # Toll-free
        Pattern("IN_TOLLFREE", r"\b1800[\s\-]?\d{3}[\s\-]?\d{4}\b", 0.70),
    ]

    CONTEXT_WORDS = [
        "tel", "telephone", "phone", "mobile", "contact",
        "call", "fax", "landline", "+91", "91",
    ]

    def __init__(self):
        super().__init__(
            supported_entity="PHONE_NUMBER",
            patterns=self.PATTERNS,
            context=self.CONTEXT_WORDS,
            supported_language="en",
            name="IndianPhoneRecognizer",
        )
