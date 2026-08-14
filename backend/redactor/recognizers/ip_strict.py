"""
Strict IP Address Recognizer — IPv4 with octet-range validation.

Financial documents often contain dot-grouped numbers like "1.234.567.890"
that look like IP addresses but aren't. This recognizer validates each
octet is in range [0, 255] and rejects leading zeros.
"""

import re
from typing import List, Optional
from presidio_analyzer import Pattern, PatternRecognizer, RecognizerResult


class StrictIpRecognizer(PatternRecognizer):
    """Detects valid IPv4 addresses with strict octet validation."""

    PATTERNS = [
        Pattern(
            "IPV4_STRICT",
            r"\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b",
            0.40,
        ),
    ]

    CONTEXT_WORDS = [
        "ip", "ip address", "ipv4", "server", "host", "network",
        "subnet", "gateway", "dns", "proxy", "firewall",
    ]

    def __init__(self):
        super().__init__(
            supported_entity="IP_ADDRESS",
            patterns=self.PATTERNS,
            context=self.CONTEXT_WORDS,
            supported_language="en",
            name="StrictIpRecognizer",
        )

    def validate_result(self, pattern_text):
        """Validate each octet is 0-255 with no leading zeros."""
        parts = pattern_text.split(".")
        if len(parts) != 4:
            return None
        for part in parts:
            if not part:
                return None
            # Reject leading zeros (except "0" itself)
            if len(part) > 1 and part[0] == "0":
                return None
            try:
                val = int(part)
                if val < 0 or val > 255:
                    return None
            except ValueError:
                return None
        return pattern_text
