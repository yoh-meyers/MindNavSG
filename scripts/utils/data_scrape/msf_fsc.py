import json
import re
from pathlib import Path

from enums.SupportNeed import SupportNeed
from schemas.SupportService import SupportService

# https://data.gov.sg/datasets/d_736e30b5a0111242dfde98d7b32cfda2/view
DATA_DIR = Path(__file__).resolve().parent.parent.parent.parent / "data"


def ingest_msf_fsc_geojson() -> list[SupportService]:
    """
    Fetches official MSF Family Service Centres from Data.gov.sg GeoJSON poll-download API
    (or reads local data/msf_fsc.geojson if cached).
    """
    geojson_data = None
    local_cache = DATA_DIR / "SocialServiceAgencies.geojson"

    with open(local_cache, encoding="utf-8") as f:
        geojson_data = json.load(f)

    if not geojson_data:
        print("[info] Source 1 (Data.gov.sg FSC GeoJSON) unavailable; skipping live GeoJSON.")
        return []

    services: list[SupportService] = []
    for idx, feature in enumerate(geojson_data.get("features", [])):
        props = feature.get("properties", {})
        coords = feature.get("geometry", {}).get("coordinates", [])
        lng = float(coords[0]) if len(coords) >= 2 else None
        lat = float(coords[1]) if len(coords) >= 2 else None

        desc = props.get("Description", "")
        name_m = re.search(r"NAME</th>\s*<td>(.*?)</td>", desc, re.IGNORECASE)
        postal_m = re.search(r"ADDRESSPOSTALCODE</th>\s*<td>(\d{6})</td>", desc, re.IGNORECASE)
        tel_m = re.search(r"(?:TEL|CONTACT|PHONE).*?</th>\s*<td>(.*?)</td>", desc, re.IGNORECASE)

        name = name_m.group(1).strip() if name_m else props.get("NAME", f"MSF Family Service Centre #{idx + 1}")
        postal = postal_m.group(1) if postal_m else None
        contact = re.sub(r"<.*?>", "", tel_m.group(1)).strip() if tel_m else "ComCare Hotline: 1800 222 0000"

        services.append(
            SupportService(
                id=f"msf-fsc-{idx + 1}",
                name=name,
                category="Family Service Centre (MSF)",
                towns_served=["Neighbourhood"],
                postal_code=postal,
                lat=lat,
                lng=lng,
                supported_needs=[
                    SupportNeed.STRESS_BURNOUT,
                    SupportNeed.SOMEONE_TO_TALK,
                    SupportNeed.COUPLE_FAMILY,
                ],
                is_hospital_free=True,
                open_to_pass_holders=True,
                cost_summary="Free (government & community-funded)",
                referral_rule="Self-referral — call or walk in directly",
                typical_wait="1–2 weeks for scheduled intake",
                contact=contact,
                official_url="https://msf.gov.sg",
            )
        )

    print(f"[ok] Source 1: Parsed {len(services)} MSF Family Service Centres.")

    return services
