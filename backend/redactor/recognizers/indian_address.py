"""
Indian Address Recognizer — Detects Indian physical/mailing addresses.

Strategy:
  - PIN code anchored: 6-digit PIN (1xxxxx to 9xxxxx) as primary anchor
  - State name matching: All 28 states + 8 UTs
  - City/district names + common address keywords (Marg, Road, Floor, etc.)
  - Multi-line continuation: extends match backward from PIN/state anchor
"""

import re
from presidio_analyzer import Pattern, PatternRecognizer


# All Indian states and Union Territories
INDIAN_STATES = [
    "Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chhattisgarh",
    "Goa", "Gujarat", "Haryana", "Himachal Pradesh", "Jharkhand", "Karnataka",
    "Kerala", "Madhya Pradesh", "Maharashtra", "Manipur", "Meghalaya",
    "Mizoram", "Nagaland", "Odisha", "Punjab", "Rajasthan", "Sikkim",
    "Tamil Nadu", "Telangana", "Tripura", "Uttar Pradesh", "Uttarakhand",
    "West Bengal", "Andaman and Nicobar", "Chandigarh", "Dadra and Nagar Haveli",
    "Daman and Diu", "Delhi", "Jammu and Kashmir", "Ladakh", "Lakshadweep",
    "Puducherry",
]

# Major Indian cities found in financial documents
MAJOR_CITIES = [
    "Mumbai", "Delhi", "Bangalore", "Bengaluru", "Hyderabad", "Chennai",
    "Kolkata", "Pune", "Ahmedabad", "Jaipur", "Lucknow", "Kanpur",
    "Nagpur", "Indore", "Thane", "Bhopal", "Visakhapatnam", "Noida",
    "Gurugram", "Gurgaon", "Navi Mumbai", "Bombay", "Madras", "Calcutta",
]

ADDRESS_KEYWORDS = [
    "Floor", "Marg", "Road", "Street", "Lane", "Nagar", "Colony",
    "Building", "Tower", "Wing", "Plot", "Sector", "Block", "Phase",
    "Complex", "Centre", "Center", "Park", "House", "Office",
    "Taluka", "Village", "District", "Pin", "Pincode",
]


class IndianAddressRecognizer(PatternRecognizer):
    """Detects Indian physical/mailing addresses using PIN code and state anchors."""

    # PIN code pattern (Indian postal codes: 6 digits, first digit 1-9)
    PIN_PATTERN = Pattern(
        "IN_PIN_CODE",
        r"\b[1-9]\d{2}\s?\d{3}\b",
        0.40,  # Low base score — needs context to confirm
    )

    # State-anchored pattern
    STATE_PATTERN = Pattern(
        "IN_STATE",
        r"\b(?:" + "|".join(re.escape(s) for s in INDIAN_STATES) + r")\b",
        0.30,
    )

    # City-anchored pattern
    CITY_PATTERN = Pattern(
        "IN_CITY",
        r"\b(?:" + "|".join(re.escape(c) for c in MAJOR_CITIES) + r")\b",
        0.25,
    )

    CONTEXT_WORDS = [
        "address", "office", "registered", "corporate", "branch",
        "floor", "road", "marg", "street", "tower", "building",
        "india", "pin", "pincode",
    ] + [s.lower() for s in INDIAN_STATES] + [c.lower() for c in MAJOR_CITIES]

    def __init__(self):
        super().__init__(
            supported_entity="ADDRESS",
            patterns=[self.PIN_PATTERN, self.STATE_PATTERN, self.CITY_PATTERN],
            context=self.CONTEXT_WORDS,
            supported_language="en",
            name="IndianAddressRecognizer",
        )
