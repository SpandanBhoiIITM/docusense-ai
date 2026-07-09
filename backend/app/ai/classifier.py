"""
Document classification via Gemini.

Design choice: we send only a TRUNCATED text sample (first ~3000 chars), not
the full OCR text. Classification doesn't need the whole document — the
document type is almost always evident from the first page/header — and
truncating cuts token cost roughly proportional to document length without
hurting accuracy. Full text IS sent later during structured extraction,
where completeness actually matters.
"""
import json
import logging

from google import genai
from tenacity import retry, stop_after_attempt, wait_exponential

from app.config.settings import settings

logger = logging.getLogger(__name__)

_client = genai.Client(api_key=settings.GEMINI_API_KEY)

VALID_CATEGORIES = [
    "invoice", "contract", "resume", "purchase_order", "insurance_claim",
    "tax_document", "bank_statement", "medical_report", "legal_agreement", "others",
]

CLASSIFICATION_PROMPT = """You are a document classification system for an enterprise document platform.
Classify the following document text into EXACTLY ONE of these categories:
{categories}

Respond with ONLY a JSON object, no markdown formatting, no explanation:
{{"category": "<one of the categories above>", "confidence": <float between 0 and 1>}}

Document text:
---
{text}
---"""


class ClassificationResult:
    def __init__(self, category: str, confidence: float):
        self.category = category
        self.confidence = confidence


@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
def _call_gemini(prompt: str) -> str:
    # Retry with exponential backoff: the Gemini API, like any external
    # dependency, has transient 429/503s — retrying 3x with backoff resolves
    # the vast majority of these without surfacing an error to the user.
    response = _client.models.generate_content(model=settings.GEMINI_MODEL, contents=prompt)
    return response.text


def classify_document(text: str) -> ClassificationResult:
    if not text or not text.strip():
        return ClassificationResult(category="others", confidence=0.0)

    sample = text[:3000]
    prompt = CLASSIFICATION_PROMPT.format(categories=", ".join(VALID_CATEGORIES), text=sample)

    try:
        raw = _call_gemini(prompt)
        cleaned = raw.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
        parsed = json.loads(cleaned)
        category = parsed.get("category", "others")
        confidence = float(parsed.get("confidence", 0.5))

        if category not in VALID_CATEGORIES:
            logger.warning("classifier.invalid_category", extra={"returned": category})
            category = "others"
            confidence = 0.3

        return ClassificationResult(category=category, confidence=confidence)

    except Exception as exc:
        # Never let a classification failure fail the whole document pipeline —
        # fall back to "others" with zero confidence so it lands in the manual
        # review queue instead of crashing the Celery task.
        logger.error("classifier.failed", exc_info=exc)
        return ClassificationResult(category="others", confidence=0.0)
