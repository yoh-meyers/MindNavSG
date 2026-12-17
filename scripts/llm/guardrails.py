import re

from schemas.GuardrailedCard import GuardrailedCard
from schemas.SupportService import SupportService


def fallback_card(service: SupportService, reason: str) -> GuardrailedCard:
    """Safe deterministic fallback if LLM fails schema or hallucination checks."""
    return GuardrailedCard(
        service_id=service.id,
        plain_summary=f"{service.name} ({service.category}) provides community support. {service.referral_rule}.",
        what_to_expect=f"Cost: {service.cost_summary}. Typical wait: {service.typical_wait}.",
        verified_contact=service.contact,
        verified_url=service.official_url,
        guardrail_passed=False,  # Logged for observability / evaluation metrics
    )


def verify_and_ground_output(llm_output: GuardrailedCard, source_service: SupportService) -> GuardrailedCard:
    """
    Deterministic post-LLM guardrail:
    1. Rejects any hallucinated digits/phone numbers or URLs in LLM-generated text.
    2. Re-attaches verified contact & official URL directly from the deterministic database.
    """
    combined_text = f"{llm_output.plain_summary} {llm_output.what_to_expect}"

    # Guardrail 1: Block any URLs generated inside free-text fields
    if re.search(r"https?://|www\.|\.gov\.sg|\.org\.sg|\.com", combined_text, re.IGNORECASE):
        return fallback_card(source_service, reason="blocked_unverified_url")

    # Guardrail 2: Block 8-digit SG phone numbers or 4-digit hotlines (e.g., 1767, 9151 1767)
    # unless they explicitly appear in the verified source record
    digits_in_llm = re.findall(r"\b\d{4}[\s-]?\d{4}\b|\b1\d{3}\b", combined_text)
    for num in digits_in_llm:
        if num.replace(" ", "") not in source_service.contact.replace(" ", ""):
            return fallback_card(source_service, reason="blocked_unverified_phone")

    # Guardrail 3: Inject ground-truth contact & URL directly from Pydantic source
    llm_output.verified_contact = source_service.contact
    llm_output.verified_url = source_service.official_url
    llm_output.guardrail_passed = True

    return llm_output
