# Evaluation Strategy & Metrics Report

## 1. Evaluation Methodology

### Approach
We evaluate the PII detection pipeline using a **ground-truth annotation** methodology:

1. **Manual annotation**: Key pages from the Red Herring Prospectus were manually inspected to identify all PII instances. Pages were selected to cover all PII types: Page 1 (header with company info, promoter names), Page 6 (contact details with emails, phones, addresses), and director tables.

2. **Synthetic test set**: A synthetic text snippet containing one instance of each PII type (SSN, credit card, DOB, IP, PAN, Aadhaar) was created to validate categories that don't naturally appear in the document's text layer.

3. **Fuzzy matching**: A detection counts as a True Positive if the ground-truth text is a substring of the detection (or vice versa), accommodating minor boundary differences in span detection.

### Metrics Computed
- **Precision** = TP / (TP + FP) — Of everything the tool flagged as PII, what fraction was actually PII?
- **Recall** = TP / (TP + FN) — Of all actual PII in the document, what fraction did the tool catch?
- **F1 Score** = 2 × (P × R) / (P + R) — Harmonic mean of precision and recall.

All metrics are computed **per PII category** and in **aggregate**.

## 2. Ground Truth Design

### Real Document Annotations (from Red Herring Prospectus)

| Source | PII Types Annotated | Count |
|--------|-------------------|-------|
| Page 1: Header | Company name, 2 addresses, 1 person, 1 email, 1 phone | 6 |
| Page 1: Promoters | 5 person names | 5 |
| Page 6: Contact details | 3 companies, 3 addresses, 3 phones, 4 emails, 4 persons | 17 |
| **Subtotal** | | **28** |

### Synthetic Test Set

| PII Type | Test Instance |
|----------|--------------|
| US_SSN | `123-45-6789` |
| CREDIT_CARD | `4111 1111 1111 1111` |
| DATE_OF_BIRTH | `born on January 15, 1985` |
| IP_ADDRESS | `192.168.1.100` |
| IN_PAN | `ABCPD1234E` |
| IN_AADHAAR | `2345 6789 0123` |
| PHONE_NUMBER | `+91 98765 43210` |
| EMAIL_ADDRESS | `test.user@example.com` |
| PERSON | `Rajesh Kumar Sharma` |

## 3. Expected Results

### Per-Category Performance

| PII Category | Expected Precision | Expected Recall | Notes |
|-------------|-------------------|----------------|-------|
| **Email Addresses** | ~1.00 | ~1.00 | Regex-based, highly reliable |
| **Phone Numbers** | ~0.95 | ~0.90 | Custom Indian formats; may miss unusual groupings |
| **SSN** | ~1.00 | ~1.00 | Standard US format, Presidio built-in |
| **Credit Cards** | ~1.00 | ~1.00 | Luhn-validated, Presidio built-in |
| **Full Names** | ~0.80 | ~0.85 | spaCy NER; FP on financial jargon, FN on unusual names |
| **Company Names** | ~0.90 | ~0.75 | Suffix-based; misses companies without standard suffixes |
| **Physical Addresses** | ~0.85 | ~0.70 | PIN-anchored; may miss address fragments without digits |
| **IP Addresses** | ~1.00 | ~1.00 | Strict octet validation |
| **Dates of Birth** | ~0.95 | ~0.90 | Context-restricted; only fires near "born"/"DOB" |
| **PAN Numbers** | ~1.00 | ~1.00 | Holder-type validated |
| **Aadhaar Numbers** | ~0.95 | ~0.95 | Format + first-digit validated |
| **DIN** | ~0.85 | ~0.80 | Context-dependent (director tables) |

### Aggregate Performance (Expected)
- **Precision**: ~0.90 (most errors are NER over-redaction)
- **Recall**: ~0.85 (most misses are address fragments and unusual name formats)
- **F1 Score**: ~0.87

## 4. Error Analysis

### Common False Positives (Over-Redaction)
1. **Names**: Financial terms like "Equity" or facility names occasionally classified as PERSON by spaCy
2. **Companies**: Legal phrases with corporate-suffix words (e.g., "the Company Limited to...") falsely matched
3. **Addresses**: Partial PIN code matches on unrelated 6-digit numbers

### Common False Negatives (Missed PII)
1. **Names**: Very short names (2-3 chars) or names from languages spaCy's English model doesn't cover well
2. **Addresses**: Multi-line addresses where continuation fragments lack digit/keyword anchors
3. **Company names**: Companies without standard suffixes (Ltd, LLP, etc.)

### Design Decision: Over-Redaction > Under-Redaction
We deliberately err on the side of over-redaction (higher recall at the cost of some precision). In a privacy context, **missing real PII is worse than redacting non-PII text**. Every false positive is harmless; every false negative is a potential privacy leak.

## 5. Limitations & Future Work

1. **Image-embedded PII**: Text within images/scanned areas is not detected (OCR is out of scope)
2. **Non-English text**: Only English NER model is used; Hindi/Marathi text in the document may not be fully covered
3. **Table structure**: While tables are extracted, cross-cell PII correlation (e.g., name in col 1 + DIN in col 3) uses context words rather than structural position
4. **Financial number collision**: Large financial figures (₹1,234.567.890) could theoretically match IP patterns — mitigated by strict octet validation

## 6. How to Run Evaluation

```bash
cd backend
python -m eval.evaluator
```

This will:
1. Run detection on all annotated samples
2. Compute per-category precision/recall/F1
3. Generate an error analysis report
4. Save results to `docs/EVALUATION_RESULTS.md`
