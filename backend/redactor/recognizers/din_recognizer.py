"""
DIN (Director Identification Number) Recognizer — 8-digit Indian director ID.

DINs are 8-digit numbers issued by the Ministry of Corporate Affairs (MCA).
Detected structurally: an 8-digit number in the context of director information.
"""

from presidio_analyzer import Pattern, PatternRecognizer


class DinRecognizer(PatternRecognizer):
    """Detects Director Identification Numbers (DIN) — 8-digit numbers in director context."""

    PATTERNS = [
        Pattern("DIN_8DIGIT", r"\b\d{8}\b", 0.30),
    ]

    CONTEXT_WORDS = [
        "din", "director identification", "director",
        "board of directors", "managing director", "whole-time director",
        "independent director", "nominee director", "chairman",
        "designation", "appointed",
    ]

    def __init__(self):
        super().__init__(
            supported_entity="IN_DIN",
            patterns=self.PATTERNS,
            context=self.CONTEXT_WORDS,
            supported_language="en",
            name="DinRecognizer",
        )
