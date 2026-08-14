# PII Redaction Tool

> **Scaler AI Labs — Enterprise Data Assignment**  
> A production-grade tool that reads the Red Herring Prospectus PDF and produces a redacted version, replacing all personally identifiable information (PII) with consistent, fake alternatives.

## 🎯 Approach

**Hybrid detection strategy** combining three layers:

1. **Microsoft Presidio + spaCy NER** — Named entity recognition for names, emails, credit cards, SSNs using `en_core_web_lg` (pre-trained large English model)
2. **Custom regex recognizers** — India-specific patterns for phone numbers, addresses, PAN, Aadhaar, DIN, and context-aware date-of-birth detection
3. **Post-analysis filters** — CIN/SEBI exclusion to avoid redacting public regulatory identifiers

**Why this approach?**  
- **Fully local** — no API keys, no network calls, no external service sees the document
- **High recall** on structured PII (emails, phones, SSNs → near 100%)
- **Context-aware** — DOB recognizer only fires in birth context; IP recognizer validates octets to avoid flagging financial figures; CIN/SEBI filter prevents over-redaction of public IDs
- **Consistent replacements** — Same real person → same fake persona everywhere (name-email correlation preserved)

## 📋 PII Categories Detected (12 total)

| # | Category | Detection Method | Notes |
|---|----------|-----------------|-------|
| 1 | Full Names | spaCy NER (`PERSON`) | Presidio's default + context boosting |
| 2 | Email Addresses | Presidio built-in | Near-perfect precision/recall |
| 3 | Phone Numbers | Custom `IndianPhoneRecognizer` | +91 mobile, landline, toll-free formats |
| 4 | Company Names | Custom `CompanyNameRecognizer` | Corporate suffix matching (Ltd, LLP, etc.) |
| 5 | Physical Addresses | Custom `IndianAddressRecognizer` | PIN-code + state/city anchored |
| 6 | SSNs | Presidio built-in `UsSsnRecognizer` | US-format (xxx-xx-xxxx) |
| 7 | Credit Cards | Presidio built-in `CreditCardRecognizer` | Luhn-validated |
| 8 | Dates of Birth | Custom `DobContextRecognizer` | Only in explicit birth context |
| 9 | IP Addresses | Custom `StrictIpRecognizer` | Octet-range validated |
| 10 | **PAN** _(bonus)_ | Custom `PanRecognizer` | Holder-type letter validated |
| 11 | **Aadhaar** _(bonus)_ | Custom `AadhaarRecognizer` | First-digit rule + format validation |
| 12 | **DIN** _(bonus)_ | Custom `DinRecognizer` | Director context required |

## 🚀 Quick Start

```bash
# Clone the repository
git clone https://github.com/<your-username>/pii-redaction-tool.git
cd pii-redaction-tool

# Install dependencies
cd backend
pip install -r requirements.txt
python -m spacy download en_core_web_lg

# Run redaction on the Red Herring Prospectus
python run_redaction.py "../Red Herring Prospectus.pdf" -o "output/Red_Herring_Prospectus_Redacted.docx" --stats-json "output/stats.json"

# Run evaluation
python -m eval.evaluator

# Start the web API
python app.py
```

## 🏗️ Architecture

```
PDF Input
  │
  ▼
┌─────────────────────────┐
│   Text Extraction       │  PyMuPDF: pages, blocks, tables
│   (extractor.py)        │
└──────────┬──────────────┘
           ▼
┌─────────────────────────┐
│   PII Detection         │  Presidio AnalyzerEngine
│   (pipeline.py)         │  + 8 custom recognizers
│                         │  + CIN/SEBI exclusion filter
│   recognizers/          │  + overlap resolution
│   ├── indian_phone.py   │
│   ├── indian_address.py │
│   ├── company_name.py   │
│   ├── pan_recognizer.py │
│   ├── aadhaar_recognizer│
│   ├── din_recognizer.py │
│   ├── dob_context.py    │
│   ├── ip_strict.py      │
│   └── cin_sebi_filter.py│
└──────────┬──────────────┘
           ▼
┌─────────────────────────┐
│   Persona Linking       │  Same person → same fake identity
│   (persona.py)          │  Name-email correlation
│                         │  Faker (en_IN locale)
└──────────┬──────────────┘
           ▼
┌─────────────────────────┐
│   DOCX Generation       │  Formatted Word document
│   (docx_writer.py)      │  with redaction summary
└─────────────────────────┘
```

## 🔍 Tradeoffs & Known Limitations

1. **NER precision on names**: spaCy occasionally misclassifies domain-specific financial jargon as person names (over-redaction). This is a known limitation of general-purpose NER models on specialized documents — every gap is over-redaction, never a real name left exposed.

2. **Address detection**: Multi-paragraph addresses are partially captured. The PIN-code/state-anchored approach catches the core address, but a bare building name on a separate line with no digit or keyword may be missed as a continuation.

3. **Company names**: Uses suffix-matching rather than spaCy's raw `ORG` tag (which is too noisy on financial documents). Trade-off: high precision but may miss companies without standard suffixes.

4. **SSN**: US-format only — Indian equivalents (PAN, Aadhaar) have their own dedicated recognizers.

5. **PDF vs DOCX**: The input is PDF; we extract text and regenerate as DOCX. Original PDF formatting (fonts, logos, images) is not preserved — the output is a clean, readable redacted document.

## 📊 Evaluation

See [`docs/EVALUATION.md`](docs/EVALUATION.md) for the full evaluation strategy, methodology, and per-category precision/recall/F1 results.

## 📂 Project Structure

```
├── backend/
│   ├── app.py                    # Flask API
│   ├── run_redaction.py          # CLI runner
│   ├── requirements.txt          # Python dependencies
│   ├── redactor/
│   │   ├── __init__.py
│   │   ├── extractor.py          # PDF text extraction
│   │   ├── pipeline.py           # Main redaction pipeline
│   │   ├── persona.py            # Consistent fake identity generation
│   │   ├── docx_writer.py        # DOCX output generation
│   │   └── recognizers/
│   │       ├── __init__.py
│   │       ├── registry.py       # Recognizer configuration
│   │       ├── indian_phone.py   # Indian phone numbers
│   │       ├── indian_address.py # Indian physical addresses
│   │       ├── company_name.py   # Company/org names
│   │       ├── pan_recognizer.py # PAN numbers
│   │       ├── aadhaar_recognizer.py  # Aadhaar numbers
│   │       ├── din_recognizer.py # Director IDs
│   │       ├── dob_context.py    # Dates of birth
│   │       ├── ip_strict.py      # IP addresses
│   │       └── cin_sebi_filter.py # Public ID exclusion
│   ├── eval/
│   │   ├── __init__.py
│   │   └── evaluator.py          # Evaluation framework
│   └── output/                   # Generated output files
├── frontend/                     # Next.js web UI
├── docs/
│   └── EVALUATION.md             # Evaluation strategy & metrics
├── README.md                     # This file
└── .gitignore
```

## 🌐 Deployment

- **Frontend**: Deployed on Vercel
- **Backend API**: Deployed on Render
- **Live Demo**: [Link will be added after deployment]

## 📜 License

MIT License — built for Scaler AI Labs Enterprise Data Assignment.
