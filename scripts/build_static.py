import json
from pathlib import Path

from ingest_sources import load_all_services
from ollama import Client
from schemas.SupportService import SupportService
from utils.geocode import geocode_sg_postal
from utils.seeder import SEED_SERVICES
from utils.translate import TargetLanguage, generate_explained_card

OUTPUT_PATH = Path(__file__).resolve().parent.parent / "public" / "services.json"


def build_catalog(catalog: list[SupportService]) -> dict:
    ollama_client = Client()
    export_records = []
    guardrail_stats = {"total_cards": 0, "verified_llm": 0, "deterministic_fallback": 0}

    for svc in catalog:
        # 1. Enrich 6-digit Singapore postal code with OneMap coordinates
        if svc.postal_code and (svc.lat is None or svc.lng is None):
            coords = geocode_sg_postal(svc.postal_code)
            if coords:
                svc.lat, svc.lng = coords

        # 2. Generate & verify multilingual explanations
        explained_by_lang: dict[str, dict] = {}
        for lang in TargetLanguage:
            card = generate_explained_card(svc, lang, ollama_client)
            explained_by_lang[lang.name.lower()] = card.model_dump()

            guardrail_stats["total_cards"] += 1
            if card.guardrail_passed:
                guardrail_stats["verified_llm"] += 1
            else:
                guardrail_stats["deterministic_fallback"] += 1

        export_records.append(
            {
                **svc.model_dump(mode="json"),
                "explained": explained_by_lang,
            }
        )

        print(f"[ok] Translations: Finished {len(export_records)} of {len(catalog)} items.")

    return {
        "meta": {
            "source": "MindNav SG Build Pipeline (Pydantic + OneMap + Guardrails)",
            "service_count": len(export_records),
            "guardrail_stats": guardrail_stats,
        },
        "services": export_records,
    }


if __name__ == "__main__":
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    all_services = load_all_services(SEED_SERVICES)
    payload = build_catalog(all_services)

    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)

    print(
        f"✅ Built {payload['meta']['service_count']} services -> {OUTPUT_PATH}\n"
        f"   Guardrail stats: {payload['meta']['guardrail_stats']}"
    )
