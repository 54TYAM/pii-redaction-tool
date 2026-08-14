"""
Date of Birth Context Recognizer — Only redacts dates in birth-specific contexts.

Bare dates (filing dates, fiscal year ends) are NOT PII.
Only dates preceded by "date of birth", "DOB", "born on", "age", etc. are redacted.
"""

from presidio_analyzer import Pattern, PatternRecognizer


class DobContextRecognizer(PatternRecognizer):
    """Detects dates of birth — only in explicit birth/age context."""

    PATTERNS = [
        # DD/MM/YYYY or DD-MM-YYYY or DD.MM.YYYY
        Pattern("DOB_DMY", r"\b\d{1,2}[/\-\.]\d{1,2}[/\-\.]\d{2,4}\b", 0.30),
        # Month DD, YYYY (e.g., January 15, 1985)
        Pattern(
            "DOB_MONTH_NAME",
            r"\b(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},?\s+\d{4}\b",
            0.30,
        ),
        # DD Month YYYY (e.g., 15 January 1985)
        Pattern(
            "DOB_DAY_MONTH",
            r"\b\d{1,2}\s+(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{4}\b",
            0.30,
        ),
    ]

    # CRITICAL: Only match in birth/age context — otherwise score is too low to surface
    CONTEXT_WORDS = [
        "date of birth", "dob", "born on", "born", "birth date",
        "birthday", "birthdate", "age", "aged", "years old",
        "year of birth", "d.o.b", "d.o.b.",
    ]

    def __init__(self):
        super().__init__(
            supported_entity="DATE_OF_BIRTH",
            patterns=self.PATTERNS,
            context=self.CONTEXT_WORDS,
            supported_language="en",
            name="DobContextRecognizer",
        )
