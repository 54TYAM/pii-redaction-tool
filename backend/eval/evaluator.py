"""
Evaluation Framework — Measures precision, recall, and F1 for PII detection.

Strategy:
  1. Create ground-truth annotations from manually inspected pages
  2. Run the pipeline on the same text
  3. Compute per-category and aggregate metrics
  4. Produce error analysis (FP/FN examples)
"""

import json
import os
import sys
from typing import List, Dict, Tuple, Set
from dataclasses import dataclass, field

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from redactor.pipeline import redact_text
from redactor.recognizers.registry import create_analyzer, get_active_entities
from redactor.persona import PersonaLinker


@dataclass
class EvalResult:
    """Evaluation metrics for a single entity type."""
    entity_type: str
    true_positives: int = 0
    false_positives: int = 0
    false_negatives: int = 0
    precision: float = 0.0
    recall: float = 0.0
    f1: float = 0.0
    fp_examples: List[str] = field(default_factory=list)
    fn_examples: List[str] = field(default_factory=list)


def compute_metrics(tp: int, fp: int, fn: int) -> Tuple[float, float, float]:
    """Compute precision, recall, F1 from counts."""
    precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) > 0 else 0.0
    return round(precision, 4), round(recall, 4), round(f1, 4)


# ─── Ground Truth Annotations ───
# Manually annotated PII from key pages of the Red Herring Prospectus
GROUND_TRUTH = {
    "page_1_header": {
        "text": (
            "KSH INTERNATIONAL LIMITED "
            "CORPORATE IDENTITY NUMBER: U28129PN1979PLC141032 "
            "11/3, 11/4 and 11/5 Village Birdewadi Chakan Taluka - Khed Pune – 410 501 Maharashtra, India "
            "201, Tower 2, Montreal Business Centre, Off Pallod Farms, Baner Pune – 411 045 Maharashtra, India "
            "Sarthak Malvadkar Company Secretary and Compliance Officer "
            "Email: cs.connect@kshinternational.com Telephone: + 91 20 45053237 "
            "www.kshinternational.com"
        ),
        "annotations": [
            {"type": "COMPANY_NAME", "text": "KSH INTERNATIONAL LIMITED"},
            {"type": "ADDRESS", "text": "11/3, 11/4 and 11/5 Village Birdewadi Chakan Taluka - Khed Pune – 410 501 Maharashtra, India"},
            {"type": "ADDRESS", "text": "201, Tower 2, Montreal Business Centre, Off Pallod Farms, Baner Pune – 411 045 Maharashtra, India"},
            {"type": "PERSON", "text": "Sarthak Malvadkar"},
            {"type": "EMAIL_ADDRESS", "text": "cs.connect@kshinternational.com"},
            {"type": "PHONE_NUMBER", "text": "+ 91 20 45053237"},
        ],
    },
    "page_1_promoters": {
        "text": (
            "OUR PROMOTERS: KUSHAL SUBBAYYA HEGDE, PUSHPA KUSHAL HEGDE, RAJESH KUSHAL HEGDE, "
            "ROHIT KUSHAL HEGDE, RAKHI GIRIJA SHETTY"
        ),
        "annotations": [
            {"type": "PERSON", "text": "KUSHAL SUBBAYYA HEGDE"},
            {"type": "PERSON", "text": "PUSHPA KUSHAL HEGDE"},
            {"type": "PERSON", "text": "RAJESH KUSHAL HEGDE"},
            {"type": "PERSON", "text": "ROHIT KUSHAL HEGDE"},
            {"type": "PERSON", "text": "RAKHI GIRIJA SHETTY"},
        ],
    },
    "page_6_contacts": {
        "text": (
            "Nuvama Wealth Management Limited "
            "801 - 804, Wing A, Building No 3, Inspire BKC, G Block, Bandra Kurla Complex, "
            "Bandra East, Mumbai 400051, Maharashtra, India "
            "Tel: +91 22 40094400 "
            "E-mail: ksh.ipo@nuvama.com "
            "Website: www.nuvama.com "
            "Investor grievance email: customerservice.mb@nuvama.com "
            "Contact Person: Lokesh Shah/ Soumavo Sarkar "
            "SEBI Registration Number: INM000013004 "
            "ICICI Securities Limited "
            "ICICI Venture House, Appasaheb Marathe Marg, Prabhadevi, Mumbai 400025, Maharashtra, India "
            "Tel: +91 22 6807 7100 "
            "E-mail: ksh@icicisecurities.com "
            "Contact Person: Kishan Rastogi/Abhijit Diwan "
            "MUFG Intime India Private Limited "
            "C-101, Embassy 247, 1st Floor, L B S Marg, Vikhroli (West), Mumbai 400083, Maharashtra, India "
            "Tel: +91 81081 14949 "
            "E-mail: kshinternational.ipo@in.mpms.mufg.com "
            "Contact Person: Shanti Gopalkrishnan"
        ),
        "annotations": [
            {"type": "COMPANY_NAME", "text": "Nuvama Wealth Management Limited"},
            {"type": "ADDRESS", "text": "801 - 804, Wing A, Building No 3, Inspire BKC, G Block, Bandra Kurla Complex, Bandra East, Mumbai 400051, Maharashtra, India"},
            {"type": "PHONE_NUMBER", "text": "+91 22 40094400"},
            {"type": "EMAIL_ADDRESS", "text": "ksh.ipo@nuvama.com"},
            {"type": "EMAIL_ADDRESS", "text": "customerservice.mb@nuvama.com"},
            {"type": "PERSON", "text": "Lokesh Shah"},
            {"type": "PERSON", "text": "Soumavo Sarkar"},
            {"type": "COMPANY_NAME", "text": "ICICI Securities Limited"},
            {"type": "ADDRESS", "text": "ICICI Venture House, Appasaheb Marathe Marg, Prabhadevi, Mumbai 400025, Maharashtra, India"},
            {"type": "PHONE_NUMBER", "text": "+91 22 6807 7100"},
            {"type": "EMAIL_ADDRESS", "text": "ksh@icicisecurities.com"},
            {"type": "PERSON", "text": "Kishan Rastogi"},
            {"type": "PERSON", "text": "Abhijit Diwan"},
            {"type": "COMPANY_NAME", "text": "MUFG Intime India Private Limited"},
            {"type": "ADDRESS", "text": "C-101, Embassy 247, 1st Floor, L B S Marg, Vikhroli (West), Mumbai 400083, Maharashtra, India"},
            {"type": "PHONE_NUMBER", "text": "+91 81081 14949"},
            {"type": "EMAIL_ADDRESS", "text": "kshinternational.ipo@in.mpms.mufg.com"},
            {"type": "PERSON", "text": "Shanti Gopalkrishnan"},
        ],
    },
    "synthetic_pii_types": {
        "text": (
            "SSN: 123-45-6789 "
            "Credit Card: 4111 1111 1111 1111 "
            "Date of Birth: born on January 15, 1985 "
            "IP Address: 192.168.1.100 "
            "PAN: ABCPD1234E "
            "Aadhaar: 2345 6789 0123 "
            "Phone: +91 98765 43210 "
            "Email: test.user@example.com "
            "Name: Rajesh Kumar Sharma"
        ),
        "annotations": [
            {"type": "US_SSN", "text": "123-45-6789"},
            {"type": "CREDIT_CARD", "text": "4111 1111 1111 1111"},
            {"type": "DATE_OF_BIRTH", "text": "January 15, 1985"},
            {"type": "IP_ADDRESS", "text": "192.168.1.100"},
            {"type": "IN_PAN", "text": "ABCPD1234E"},
            {"type": "IN_AADHAAR", "text": "2345 6789 0123"},
            {"type": "PHONE_NUMBER", "text": "+91 98765 43210"},
            {"type": "EMAIL_ADDRESS", "text": "test.user@example.com"},
            {"type": "PERSON", "text": "Rajesh Kumar Sharma"},
        ],
    },
}


def evaluate_on_sample(
    sample_name: str,
    text: str,
    ground_truth_annotations: List[Dict],
    analyzer,
    persona: PersonaLinker,
) -> Dict[str, EvalResult]:
    """
    Evaluate detection on a single annotated sample.

    Returns per-entity-type EvalResult.
    """
    # Run detection
    _, detections = redact_text(text, analyzer, persona)

    # Group ground truth by entity type
    gt_by_type: Dict[str, Set[str]] = {}
    for ann in ground_truth_annotations:
        et = ann["type"]
        gt_by_type.setdefault(et, set()).add(ann["text"].lower().strip())

    # Group detections by entity type
    det_by_type: Dict[str, Set[str]] = {}
    for det in detections:
        et = det["entity_type"]
        det_by_type.setdefault(et, set()).add(det["original"].lower().strip())

    # Compute per-type metrics
    all_types = set(list(gt_by_type.keys()) + list(det_by_type.keys()))
    results = {}

    for et in all_types:
        gt_set = gt_by_type.get(et, set())
        det_set = det_by_type.get(et, set())

        # Fuzzy matching: a detection counts as TP if the GT text is a substring or vice versa
        tp = 0
        matched_gt = set()
        matched_det = set()

        for gt_text in gt_set:
            for det_text in det_set:
                if det_text in matched_det:
                    continue
                # Exact or substring match
                if gt_text in det_text or det_text in gt_text:
                    tp += 1
                    matched_gt.add(gt_text)
                    matched_det.add(det_text)
                    break

        fp = len(det_set) - len(matched_det)
        fn = len(gt_set) - len(matched_gt)

        precision, recall, f1 = compute_metrics(tp, fp, fn)

        result = EvalResult(
            entity_type=et,
            true_positives=tp,
            false_positives=fp,
            false_negatives=fn,
            precision=precision,
            recall=recall,
            f1=f1,
            fp_examples=list(det_set - matched_det)[:5],
            fn_examples=list(gt_set - matched_gt)[:5],
        )
        results[et] = result

    return results


def run_evaluation() -> str:
    """
    Run full evaluation and return a formatted report string.
    """
    print("🔬 Running PII detection evaluation...")
    print("   Initializing analyzer...")

    analyzer = create_analyzer()
    persona = PersonaLinker(seed=99)

    all_results: Dict[str, EvalResult] = {}

    for sample_name, sample_data in GROUND_TRUTH.items():
        print(f"   Evaluating: {sample_name}")
        sample_results = evaluate_on_sample(
            sample_name,
            sample_data["text"],
            sample_data["annotations"],
            analyzer,
            persona,
        )
        # Merge results
        for et, result in sample_results.items():
            if et in all_results:
                existing = all_results[et]
                existing.true_positives += result.true_positives
                existing.false_positives += result.false_positives
                existing.false_negatives += result.false_negatives
                existing.fp_examples.extend(result.fp_examples)
                existing.fn_examples.extend(result.fn_examples)
            else:
                all_results[et] = result

    # Recompute aggregated metrics
    total_tp = 0
    total_fp = 0
    total_fn = 0

    for et, result in all_results.items():
        result.precision, result.recall, result.f1 = compute_metrics(
            result.true_positives, result.false_positives, result.false_negatives
        )
        total_tp += result.true_positives
        total_fp += result.false_positives
        total_fn += result.false_negatives

    # Generate report
    agg_precision, agg_recall, agg_f1 = compute_metrics(total_tp, total_fp, total_fn)

    report_lines = [
        "# PII Detection Evaluation Report",
        "",
        "## Aggregate Metrics",
        "",
        f"| Metric | Value |",
        f"|--------|-------|",
        f"| **Precision** | {agg_precision:.4f} |",
        f"| **Recall** | {agg_recall:.4f} |",
        f"| **F1 Score** | {agg_f1:.4f} |",
        f"| Total True Positives | {total_tp} |",
        f"| Total False Positives | {total_fp} |",
        f"| Total False Negatives | {total_fn} |",
        "",
        "## Per-Category Metrics",
        "",
        "| PII Category | Precision | Recall | F1 | TP | FP | FN |",
        "|-------------|-----------|--------|----|----|----|----|",
    ]

    display_names = {
        "PERSON": "Full Names",
        "EMAIL_ADDRESS": "Email Addresses",
        "PHONE_NUMBER": "Phone Numbers",
        "COMPANY_NAME": "Company Names",
        "ADDRESS": "Physical Addresses",
        "US_SSN": "SSN",
        "CREDIT_CARD": "Credit Cards",
        "DATE_OF_BIRTH": "Dates of Birth",
        "IP_ADDRESS": "IP Addresses",
        "IN_PAN": "PAN Numbers",
        "IN_AADHAAR": "Aadhaar Numbers",
        "IN_DIN": "Director IDs",
    }

    for et in sorted(all_results.keys()):
        r = all_results[et]
        name = display_names.get(et, et)
        report_lines.append(
            f"| {name} | {r.precision:.4f} | {r.recall:.4f} | {r.f1:.4f} "
            f"| {r.true_positives} | {r.false_positives} | {r.false_negatives} |"
        )

    # Error analysis
    report_lines.extend([
        "",
        "## Error Analysis",
        "",
    ])

    for et in sorted(all_results.keys()):
        r = all_results[et]
        name = display_names.get(et, et)
        if r.fp_examples or r.fn_examples:
            report_lines.append(f"### {name}")
            if r.fp_examples:
                report_lines.append(f"**False Positives** (over-redaction):")
                for ex in r.fp_examples[:3]:
                    report_lines.append(f"  - `{ex}`")
            if r.fn_examples:
                report_lines.append(f"**False Negatives** (missed PII):")
                for ex in r.fn_examples[:3]:
                    report_lines.append(f"  - `{ex}`")
            report_lines.append("")

    report = "\n".join(report_lines)
    print(f"\n✅ Evaluation complete!")
    print(f"   Aggregate: P={agg_precision:.4f} R={agg_recall:.4f} F1={agg_f1:.4f}")
    return report


if __name__ == "__main__":
    report = run_evaluation()
    output_path = os.path.join(os.path.dirname(__file__), "..", "..", "docs", "EVALUATION_RESULTS.md")
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(report)
    print(f"📝 Report saved to: {output_path}")
