"""
Recognizer Registry — Registers all custom recognizers with Presidio's AnalyzerEngine.

This module configures the analyzer with:
  - Built-in Presidio recognizers (EMAIL, CREDIT_CARD, US_SSN)
  - All custom India-specific recognizers
  - Proper entity allowlist to avoid noisy generic tags
"""

from presidio_analyzer import AnalyzerEngine, RecognizerRegistry
from presidio_analyzer.nlp_engine import NlpEngineProvider

from .indian_phone import IndianPhoneRecognizer
from .indian_address import IndianAddressRecognizer
from .company_name import CompanyNameRecognizer
from .pan_recognizer import PanRecognizer
from .aadhaar_recognizer import AadhaarRecognizer
from .din_recognizer import DinRecognizer
from .dob_context import DobContextRecognizer
from .ip_strict import StrictIpRecognizer


# Entity types we actively detect — anything not in this list is dropped
ACTIVE_ENTITIES = [
    "PERSON",           # Full names (spaCy NER)
    "EMAIL_ADDRESS",    # Email addresses (Presidio built-in)
    "PHONE_NUMBER",     # Phone numbers (custom Indian + Presidio)
    "COMPANY_NAME",     # Company names (custom)
    "ADDRESS",          # Physical addresses (custom Indian)
    "US_SSN",           # Social Security Numbers (Presidio built-in)
    "CREDIT_CARD",      # Credit card numbers (Presidio built-in)
    "DATE_OF_BIRTH",    # Dates of birth (custom context-aware)
    "IP_ADDRESS",       # IP addresses (custom strict)
    "IN_PAN",           # PAN numbers (custom, bonus)
    "IN_AADHAAR",       # Aadhaar numbers (custom, bonus)
    "IN_DIN",           # Director IDs (custom, bonus)
]


def create_analyzer() -> AnalyzerEngine:
    """
    Create and configure a Presidio AnalyzerEngine with all recognizers.

    Returns:
        Configured AnalyzerEngine ready for PII detection.
    """
    # Configure spaCy NLP engine
    nlp_config = {
        "nlp_engine_name": "spacy",
        "models": [{"lang_code": "en", "model_name": "en_core_web_lg"}],
    }

    nlp_engine = NlpEngineProvider(nlp_configuration=nlp_config).create_engine()

    # Create registry with default recognizers
    registry = RecognizerRegistry()
    registry.load_predefined_recognizers(nlp_engine=nlp_engine)

    # Add all custom recognizers
    custom_recognizers = [
        IndianPhoneRecognizer(),
        IndianAddressRecognizer(),
        CompanyNameRecognizer(),
        PanRecognizer(),
        AadhaarRecognizer(),
        DinRecognizer(),
        DobContextRecognizer(),
        StrictIpRecognizer(),
    ]

    for recognizer in custom_recognizers:
        registry.add_recognizer(recognizer)

    # Create analyzer engine
    analyzer = AnalyzerEngine(
        registry=registry,
        nlp_engine=nlp_engine,
        supported_languages=["en"],
    )

    return analyzer


def get_active_entities():
    """Return the list of PII entity types we actively detect."""
    return ACTIVE_ENTITIES.copy()
