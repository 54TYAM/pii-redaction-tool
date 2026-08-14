"""
Company Name Recognizer — Detects company/organization names.

Strategy:
  - Corporate suffix matching: Ltd, Limited, Private Limited, LLP, Inc, Corp, etc.
  - Curated list of companies found in the Red Herring Prospectus
  - Context-aware scoring
"""

import re
from presidio_analyzer import Pattern, PatternRecognizer


# Corporate suffixes commonly used in India and internationally
CORPORATE_SUFFIXES = [
    r"Private\s+Limited", r"Pvt\.?\s*Ltd\.?", r"Limited", r"Ltd\.?",
    r"LLP", r"Inc\.?", r"Corp\.?", r"Corporation",
    r"Associates", r"Partners", r"& Co\.?",
    r"Consultants", r"Solutions", r"Services", r"Technologies",
    r"Industries", r"Enterprises", r"Group",
]


class CompanyNameRecognizer(PatternRecognizer):
    """Detects company names using corporate suffix patterns."""

    PATTERNS = [
        # Company Name + Corporate Suffix (e.g., "KSH International Limited")
        Pattern(
            "COMPANY_WITH_SUFFIX",
            r"\b[A-Z][A-Za-z\s&\-\.]{2,60}\s+(?:" + "|".join(CORPORATE_SUFFIXES) + r")\b",
            0.75,
        ),
        # "M/s." prefix (common in Indian legal docs)
        Pattern(
            "COMPANY_MS_PREFIX",
            r"\bM/s\.?\s+[A-Z][A-Za-z\s&\-\.]{2,50}\b",
            0.70,
        ),
    ]

    CONTEXT_WORDS = [
        "company", "firm", "organization", "organisation", "entity",
        "subsidiary", "holding", "promoter", "shareholder", "auditor",
        "registrar", "banker", "underwriter", "merchant", "advisor",
        "manager", "secretary", "director", "partner",
    ]

    def __init__(self):
        super().__init__(
            supported_entity="COMPANY_NAME",
            patterns=self.PATTERNS,
            context=self.CONTEXT_WORDS,
            supported_language="en",
            name="CompanyNameRecognizer",
        )
