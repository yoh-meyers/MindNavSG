from enum import Enum

from llm.guardrails import (
    GuardrailedCard,
    fallback_card,
    verify_and_ground_output,
)
from schemas.SupportService import SupportService

SYSTEM_PROMPT = """
You are a factual civic service translator for MindNav SG.
STRICT RULES:
1. ONLY summarize and translate the verified JSON service record provided.
2. NEVER give medical, psychological, or diagnostic advice.
3. NEVER invent phone numbers, addresses, costs, or URLs.
4. Keep tone calm, practical, and free of clinical jargon.
"""


class TargetLanguage(Enum):
    ENGLISH = "English"
    MANDARIN = "Simplified Chinese (Mandarin)"
    MALAY = "Bahasa Melayu"
    TAMIL = "Tamil"


def generate_explained_card(
    svc: SupportService,
    lang: TargetLanguage,
    ollama_client=None,
) -> GuardrailedCard:
    """
    Generates a plain-language card in `lang` via LLM (if client available),
    then runs deterministic regex hallucination checks before returning.
    """
    if ollama_client is None:
        base_card = fallback_card(svc, reason="static_deterministic_build")
        return verify_and_ground_output(base_card, svc)

    try:
        completion = ollama_client.chat(
            model="translategemma:4b",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": (f"Translate and explain this verified service in {lang.value}:\n{svc.model_dump_json()}"),
                },
            ],
            format=GuardrailedCard.model_json_schema(),
            options={"temperature": 0.1},
        )
        raw_card = GuardrailedCard.model_validate_json(completion.message.content)

        return verify_and_ground_output(raw_card, svc)
    except Exception as exc:
        print(f"[warn] LLM fallback triggered for {svc.id} ({lang.value}): {exc}")
        base_card = fallback_card(svc, reason="llm_error_fallback")

        return verify_and_ground_output(base_card, svc)
