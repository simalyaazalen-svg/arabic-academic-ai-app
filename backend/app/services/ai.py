import json
import os
import re
from openai import OpenAI
from app.schemas import ProcessedDocument, Section

DOCUMENT_JSON_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "required": ["title", "subtitle", "language", "abstract", "keywords", "sections"],
    "properties": {
        "title": {"type": "string"},
        "subtitle": {"type": "string"},
        "language": {"type": "string", "enum": ["ar"]},
        "abstract": {"type": "string"},
        "keywords": {"type": "array", "items": {"type": "string"}},
        "sections": {
            "type": "array",
            "items": {
                "type": "object",
                "additionalProperties": False,
                "required": ["level", "title", "paragraphs"],
                "properties": {
                    "level": {"type": "integer", "enum": [1, 2, 3]},
                    "title": {"type": "string"},
                    "paragraphs": {"type": "array", "items": {"type": "string"}},
                },
            },
        },
    },
}

SYSTEM_PROMPT = """
أنت محرر أكاديمي محترف متخصص في اللغة العربية.
مهمتك تحويل النص العربي الخام إلى وثيقة أكاديمية منظمة.
التزم بما يلي:
- صحح الأخطاء اللغوية والنحوية والإملائية دون تغيير المعنى.
- احذف رموز التنسيق غير الضرورية مثل ** و ## و --- و — إذا كانت زائدة.
- استخرج عنواناً رئيسياً مناسباً إن لم يكن موجوداً.
- اكتشف العناوين والعناوين الفرعية ورتبها بمستويات 1 و2 و3.
- حسّن علامات الترقيم والفقرات.
- حافظ على اللغة العربية الفصحى والأسلوب الأكاديمي.
- لا تضف معلومات جديدة غير موجودة في النص.
- أعد النتيجة كبنية JSON مطابقة للمخطط فقط.
""".strip()


def _strip_noise(value: str) -> str:
    value = re.sub(r"(\*\*|__|`|#+)", "", value)
    value = re.sub(r"[\u0640]+", "", value)  # tatweel
    value = re.sub(r"[ \t]+", " ", value)
    value = re.sub(r"\n{3,}", "\n\n", value)
    return value.strip()


def _fallback_process(raw_text: str) -> ProcessedDocument:
    """A deterministic fallback for local development without an API key."""
    cleaned = _strip_noise(raw_text)
    lines = [line.strip(" -–—\t") for line in cleaned.splitlines() if line.strip()]

    title = lines[0] if lines else "وثيقة أكاديمية"
    sections: list[Section] = []
    current = Section(level=1, title=title, paragraphs=[])

    for line in lines[1:]:
        is_heading = len(line) <= 80 and not line.endswith((".", "،", "؟", ":", ";"))
        if is_heading:
            if current.paragraphs or current.title != title:
                sections.append(current)
            current = Section(level=2, title=line, paragraphs=[])
        else:
            current.paragraphs.append(line)

    if current.paragraphs or not sections:
        sections.append(current)

    return ProcessedDocument(
        title=title,
        subtitle="نسخة منسقة آلياً",
        abstract="",
        keywords=[],
        sections=sections,
    )


def process_with_ai(raw_text: str) -> ProcessedDocument:
    api_key = os.getenv("OPENAI_API_KEY")
    model = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")

    if not api_key:
        return _fallback_process(raw_text)

    client = OpenAI(api_key=api_key)
    response = client.responses.create(
        model=model,
        input=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": raw_text},
        ],
        text={
            "format": {
                "type": "json_schema",
                "name": "arabic_academic_document",
                "schema": DOCUMENT_JSON_SCHEMA,
                "strict": True,
            }
        },
        temperature=0.2,
    )

    data = json.loads(response.output_text)
    return ProcessedDocument.model_validate(data)
