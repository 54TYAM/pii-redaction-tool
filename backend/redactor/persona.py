"""
Persona Linking — Consistent fake identity generation.

Ensures the same real person maps to the same fake persona everywhere:
  - Rashi Patil → John Doe (consistent across all occurrences)
  - rashi.patil@gmail.com → john.doe@example.com (correlated with name)
  - Same phone number → same fake phone number

Uses Faker with en_IN locale for Indian-flavored fake data.
"""

import re
import hashlib
from typing import Dict, Optional, Tuple
from faker import Faker


class PersonaLinker:
    """
    Maintains a mapping of real PII → fake PII, ensuring consistency.

    The same real value always produces the same fake replacement.
    Name-email correlations are preserved (a person's fake email uses
    their fake name).
    """

    def __init__(self, seed: int = 42):
        self.fake = Faker(["en_IN", "en_US"])
        Faker.seed(seed)
        self.seed = seed

        # Mappings: real_value → fake_value, keyed by entity type
        self._name_map: Dict[str, str] = {}
        self._email_map: Dict[str, str] = {}
        self._phone_map: Dict[str, str] = {}
        self._company_map: Dict[str, str] = {}
        self._address_map: Dict[str, str] = {}
        self._ssn_map: Dict[str, str] = {}
        self._cc_map: Dict[str, str] = {}
        self._dob_map: Dict[str, str] = {}
        self._ip_map: Dict[str, str] = {}
        self._pan_map: Dict[str, str] = {}
        self._aadhaar_map: Dict[str, str] = {}
        self._din_map: Dict[str, str] = {}
        self._generic_map: Dict[str, str] = {}

        # Track name→persona for email correlation
        self._persona_first: Dict[str, str] = {}  # normalized_name → fake_first_name
        self._persona_last: Dict[str, str] = {}   # normalized_name → fake_last_name

    def _normalize(self, text: str) -> str:
        """Normalize text for consistent lookup."""
        return " ".join(text.strip().lower().split())

    def _generate_fake_name(self, real_name: str) -> str:
        """Generate a consistent fake name."""
        norm = self._normalize(real_name)
        if norm in self._name_map:
            return self._name_map[norm]

        first = self.fake.first_name()
        last = self.fake.last_name()
        fake_name = f"{first} {last}"

        self._name_map[norm] = fake_name
        self._persona_first[norm] = first.lower()
        self._persona_last[norm] = last.lower()
        return fake_name

    def _generate_fake_email(self, real_email: str) -> str:
        """Generate a fake email, correlated with name if possible."""
        norm = self._normalize(real_email)
        if norm in self._email_map:
            return self._email_map[norm]

        # Try to correlate with a known name
        local_part = real_email.split("@")[0].lower()
        # Check if any known name maps to this email's local part
        for real_norm, fake_first in self._persona_first.items():
            real_parts = real_norm.split()
            if len(real_parts) >= 2:
                r_first = real_parts[0]
                r_last = real_parts[-1]
                # Check common email patterns
                if (local_part.startswith(r_first) or
                    local_part.startswith(r_last) or
                    f"{r_first}.{r_last}" in local_part or
                    f"{r_first[0]}{r_last}" in local_part):
                    f_first = fake_first
                    f_last = self._persona_last.get(real_norm, self.fake.last_name().lower())
                    fake_email = f"{f_first}.{f_last}@example.com"
                    self._email_map[norm] = fake_email
                    return fake_email

        # No correlation found — generate standalone
        fake_email = self.fake.email()
        self._email_map[norm] = fake_email
        return fake_email

    def _generate_fake_phone(self, real_phone: str) -> str:
        """Generate a fake Indian phone number preserving format."""
        norm = self._normalize(real_phone)
        if norm in self._phone_map:
            return self._phone_map[norm]

        # Preserve the format
        digits = "".join(c for c in real_phone if c.isdigit())
        if len(digits) >= 10:
            # Generate 10 random digits (Indian mobile starting with 6-9)
            import random
            rng = random.Random(hash(norm))
            first_digit = rng.choice([6, 7, 8, 9])
            rest = "".join(str(rng.randint(0, 9)) for _ in range(9))
            fake_digits = f"{first_digit}{rest}"

            if "+91" in real_phone or "+ 91" in real_phone:
                # Format as +91 XXXXX XXXXX
                fake_phone = f"+91 {fake_digits[:5]} {fake_digits[5:]}"
            elif real_phone.startswith("0"):
                fake_phone = f"0{fake_digits}"
            else:
                fake_phone = f"{fake_digits[:5]} {fake_digits[5:]}"
        else:
            fake_phone = self.fake.phone_number()

        self._phone_map[norm] = fake_phone
        return fake_phone

    def _generate_fake_company(self, real_company: str) -> str:
        """Generate a fake company name."""
        norm = self._normalize(real_company)
        if norm in self._company_map:
            return self._company_map[norm]

        fake_company = self.fake.company()
        # Preserve suffix if present
        for suffix in ["Private Limited", "Pvt. Ltd.", "Limited", "Ltd.", "LLP"]:
            if suffix.lower() in real_company.lower():
                if suffix.lower() not in fake_company.lower():
                    fake_company = f"{fake_company} {suffix}"
                break

        self._company_map[norm] = fake_company
        return fake_company

    def _generate_fake_address(self, real_address: str) -> str:
        """Generate a fake Indian address."""
        norm = self._normalize(real_address)
        if norm in self._address_map:
            return self._address_map[norm]

        fake_address = self.fake.address().replace("\n", ", ")
        self._address_map[norm] = fake_address
        return fake_address

    def _generate_fake_ssn(self, real_ssn: str) -> str:
        """Generate a fake SSN."""
        norm = self._normalize(real_ssn)
        if norm in self._ssn_map:
            return self._ssn_map[norm]
        fake_ssn = self.fake.ssn()
        self._ssn_map[norm] = fake_ssn
        return fake_ssn

    def _generate_fake_cc(self, real_cc: str) -> str:
        """Generate a fake credit card number."""
        norm = self._normalize(real_cc)
        if norm in self._cc_map:
            return self._cc_map[norm]
        fake_cc = self.fake.credit_card_number()
        self._cc_map[norm] = fake_cc
        return fake_cc

    def _generate_fake_dob(self, real_dob: str) -> str:
        """Generate a fake date of birth."""
        norm = self._normalize(real_dob)
        if norm in self._dob_map:
            return self._dob_map[norm]
        fake_dob = self.fake.date_of_birth(minimum_age=25, maximum_age=70).strftime("%d/%m/%Y")
        self._dob_map[norm] = fake_dob
        return fake_dob

    def _generate_fake_ip(self, real_ip: str) -> str:
        """Generate a fake IP address."""
        norm = self._normalize(real_ip)
        if norm in self._ip_map:
            return self._ip_map[norm]
        fake_ip = self.fake.ipv4_private()
        self._ip_map[norm] = fake_ip
        return fake_ip

    def _generate_fake_pan(self, real_pan: str) -> str:
        """Generate a fake PAN number."""
        norm = self._normalize(real_pan)
        if norm in self._pan_map:
            return self._pan_map[norm]
        import random
        rng = random.Random(hash(norm))
        letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        fake_pan = (
            "".join(rng.choice(letters) for _ in range(3))
            + rng.choice("PCFHTA")
            + rng.choice(letters)
            + "".join(str(rng.randint(0, 9)) for _ in range(4))
            + rng.choice(letters)
        )
        self._pan_map[norm] = fake_pan
        return fake_pan

    def _generate_fake_aadhaar(self, real_aadhaar: str) -> str:
        """Generate a fake Aadhaar number."""
        norm = self._normalize(real_aadhaar)
        if norm in self._aadhaar_map:
            return self._aadhaar_map[norm]
        import random
        rng = random.Random(hash(norm))
        digits = str(rng.randint(2, 9)) + "".join(str(rng.randint(0, 9)) for _ in range(11))
        fake_aadhaar = f"{digits[:4]} {digits[4:8]} {digits[8:]}"
        self._aadhaar_map[norm] = fake_aadhaar
        return fake_aadhaar

    def _generate_fake_din(self, real_din: str) -> str:
        """Generate a fake DIN."""
        norm = self._normalize(real_din)
        if norm in self._din_map:
            return self._din_map[norm]
        import random
        rng = random.Random(hash(norm))
        fake_din = "".join(str(rng.randint(0, 9)) for _ in range(8))
        self._din_map[norm] = fake_din
        return fake_din

    def get_replacement(self, entity_type: str, original_text: str) -> str:
        """
        Get the fake replacement for a detected PII entity.

        Args:
            entity_type: The Presidio entity type (e.g., "PERSON", "EMAIL_ADDRESS").
            original_text: The original PII text.

        Returns:
            A consistent fake replacement string.
        """
        generators = {
            "PERSON": self._generate_fake_name,
            "EMAIL_ADDRESS": self._generate_fake_email,
            "PHONE_NUMBER": self._generate_fake_phone,
            "COMPANY_NAME": self._generate_fake_company,
            "ADDRESS": self._generate_fake_address,
            "US_SSN": self._generate_fake_ssn,
            "CREDIT_CARD": self._generate_fake_cc,
            "DATE_OF_BIRTH": self._generate_fake_dob,
            "IP_ADDRESS": self._generate_fake_ip,
            "IN_PAN": self._generate_fake_pan,
            "IN_AADHAAR": self._generate_fake_aadhaar,
            "IN_DIN": self._generate_fake_din,
        }

        generator = generators.get(entity_type)
        if generator:
            return generator(original_text)

        # Fallback for unknown types
        norm = self._normalize(original_text)
        if norm not in self._generic_map:
            self._generic_map[norm] = f"[REDACTED-{entity_type}]"
        return self._generic_map[norm]

    def get_stats(self) -> Dict[str, int]:
        """Return counts of unique PII detected per type."""
        return {
            "PERSON": len(self._name_map),
            "EMAIL_ADDRESS": len(self._email_map),
            "PHONE_NUMBER": len(self._phone_map),
            "COMPANY_NAME": len(self._company_map),
            "ADDRESS": len(self._address_map),
            "US_SSN": len(self._ssn_map),
            "CREDIT_CARD": len(self._cc_map),
            "DATE_OF_BIRTH": len(self._dob_map),
            "IP_ADDRESS": len(self._ip_map),
            "IN_PAN": len(self._pan_map),
            "IN_AADHAAR": len(self._aadhaar_map),
            "IN_DIN": len(self._din_map),
        }
