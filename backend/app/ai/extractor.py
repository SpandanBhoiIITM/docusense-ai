"""
Structured extraction via Gemini — the core AI value-add of the platform.

Per-category prompt templates (not one generic "extract everything" prompt)
because asking an LLM for a rigid schema works far better when the schema is
specific to the document type — a generic prompt for "extract key fields"
from a resume vs. an invoice produces wildly inconsistent JSON shapes, which
is exactly what we need to AVOID since extracted_fields feeds tables/exports
downstream.
"""
import json
import logging

from google import genai
from tenacity import retry, stop_after_attempt, wait_exponential

from app.config.settings import settings

logger = logging.getLogger(__name__)

_client = genai.Client(api_key=settings.GEMINI_API_KEY)

# Only the 3 MVP-scoped types (see Phase 1 doc) get a dedicated schema.
# Everything else gets summary + key points only — no invented fields.
FIELD_SCHEMAS: dict[str, list[str]] = {
    "invoice": ["vendor", "invoice_number", "gst_number", "invoice_date", "line_items",
                "tax_amount", "total_amount"],
    "resume": ["full_name", "email", "phone", "skills", "education", "experience",
               "projects", "certifications"],
    "contract": ["parties", "effective_date", "expiry_date", "payment_terms",
                 "important_clauses", "risk_clauses"],
}

EXTRACTION_PROMPT = """You are an enterprise document data extraction system.
Document category: {category}

Extract the following fields as a JSON object with EXACTLY these keys: {fields}
- If a field is not present in the document, use null.
- For list-type fields (line_items, skills, education, experience, projects,
  certifications, parties, important_clauses, risk_clauses), return a JSON array.
- Do not invent information not present in the text.

Then also provide:
- "summary": a 2-3 sentence plain-English summary of the document
- "key_points": an array of 3-5 short bullet-point strings
- "risk_flags": an array of objects {{"clause": str, "severity": "low"|"medium"|"high", "reason": str}}
  (empty array if none — only relevant for contracts/legal documents)
- "confidence": your confidence in this extraction, float 0-1
- "suggested_tags": an array of 2-5 short lowercase tag strings

Respond with ONLY a single JSON object, no markdown formatting, no explanation.

Document text:
---
{text}
---"""

GENERIC_PROMPT = """You are an enterprise document analysis system.
This document did not match a category with a specific extraction schema.

Provide a JSON object with:
- "summary": a 2-3 sentence plain-English summary
- "key_points": an array of 3-5 short bullet-point strings
- "suggested_tags": an array of 2-5 short lowercase tag strings
- "confidence": your confidence in this analysis, float 0-1

Respond with ONLY a single JSON object, no markdown formatting, no explanation.

Document text:
---
{text}
---"""

# Gemini 2.0 Flash has a large context window, but we still cap input to keep
# latency and cost predictable — 12000 chars covers the overwhelming majority
# of business documents (invoices, resumes, single contracts) in full.
MAX_EXTRACTION_CHARS = 12000


class ExtractionResult:
    def __init__(self, extracted_fields: dict, summary: str, key_points: list,
                 risk_flags: list, suggested_tags: list, confidence: float):
        self.extracted_fields = extracted_fields
        self.summary = summary
        self.key_points = key_points
        self.risk_flags = risk_flags
        self.suggested_tags = suggested_tags
        self.confidence = confidence


@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
def _call_gemini(prompt: str) -> str:
    response = _client.models.generate_content(model=settings.GEMINI_MODEL, contents=prompt)
    return response.text


def _parse_json_response(raw: str) -> dict:
    cleaned = raw.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
    return json.loads(cleaned)


def extract_fields(text: str, category: str) -> ExtractionResult:
    sample = text[:MAX_EXTRACTION_CHARS]

    if category in FIELD_SCHEMAS:
        fields = FIELD_SCHEMAS[category]
        prompt = EXTRACTION_PROMPT.format(category=category, fields=json.dumps(fields), text=sample)
    else:
        prompt = GENERIC_PROMPT.format(text=sample)

    try:
        raw = _call_gemini(prompt)
        parsed = _parse_json_response(raw)

        extracted_fields = {k: parsed.get(k) for k in FIELD_SCHEMAS.get(category, [])}
        return ExtractionResult(
            extracted_fields=extracted_fields,
            summary=parsed.get("summary", ""),
            key_points=parsed.get("key_points", []) or [],
            risk_flags=parsed.get("risk_flags", []) or [],
            suggested_tags=parsed.get("suggested_tags", []) or [],
            confidence=float(parsed.get("confidence", 0.5)),
        )
    except Exception as exc:
        # A failed extraction should route the document to manual review, not
        # crash the pipeline — the Celery task checks confidence==0 and sets
        # review_status accordingly.
        logger.error("extractor.failed", exc_info=exc, extra={"category": category})
        return ExtractionResult(
            extracted_fields={}, summary="", key_points=[], risk_flags=[],
            suggested_tags=[], confidence=0.0,
        )
