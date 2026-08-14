"""
Flask API — Web interface for the PII Redaction Tool.

Endpoints:
  POST /api/redact     — Upload a PDF, get back a redacted DOCX
  GET  /api/health     — Health check
  GET  /api/stats      — Get stats from the last redaction run
"""

import os
import json
import tempfile
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS

from redactor.pipeline import run_pipeline
from redactor.docx_writer import create_redacted_docx

app = Flask(__name__)
CORS(app, origins=["*"])

# Store last run stats
_last_stats = {}
_last_detections = []


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "healthy", "service": "pii-redaction-api"})


@app.route("/api/redact", methods=["POST"])
def redact():
    """Upload a PDF and get back a redacted DOCX."""
    global _last_stats, _last_detections

    if "file" not in request.files:
        return jsonify({"error": "No file uploaded. Use 'file' field."}), 400

    file = request.files["file"]
    if not file.filename:
        return jsonify({"error": "No file selected."}), 400

    if not file.filename.lower().endswith(".pdf"):
        return jsonify({"error": "Only PDF files are supported."}), 400

    # Save uploaded file to temp
    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp_pdf:
        file.save(tmp_pdf.name)
        pdf_path = tmp_pdf.name

    try:
        # Run the redaction pipeline
        score_threshold = float(request.form.get("threshold", 0.35))
        result = run_pipeline(pdf_path, score_threshold=score_threshold)

        # Generate redacted DOCX
        output_path = tempfile.mktemp(suffix=".docx")
        create_redacted_docx(
            redacted_text=result.redacted_text,
            output_path=output_path,
            detections=result.detections,
            stats=result.stats,
            original_pdf_name=file.filename,
        )

        # Store stats
        _last_stats = result.stats
        _last_detections = result.detections[:100]  # Cap for API response

        # Send the DOCX file
        return send_file(
            output_path,
            as_attachment=True,
            download_name=f"{os.path.splitext(file.filename)[0]}_redacted.docx",
            mimetype="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        )

    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        # Clean up temp PDF
        if os.path.exists(pdf_path):
            os.unlink(pdf_path)


@app.route("/api/stats", methods=["GET"])
def stats():
    """Get statistics from the last redaction run."""
    return jsonify({
        "stats": _last_stats,
        "sample_detections": _last_detections[:20],
        "total_detections": len(_last_detections),
    })


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
