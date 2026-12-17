import re

from enums.SupportNeed import SupportNeed
from schemas.SupportService import SupportService

from ..request import fetch_html


# SOURCE 3: AIC Community Outreach Teams (CREST) — Non-Clinical Mental Wellness
def ingest_crest_teams() -> list[SupportService]:
    """
    Scrapes public CREST provider pages (e.g., Care Corner / Club HEAL) and merges
    with verified islandwide CREST community outreach hubs.
    """
    crest_sources = [
        "https://carecorner.org.sg",
        "https://clubheal.org.sg",
    ]
    scraped_count = 0
    services: list[SupportService] = []
    seen_postals = set()

    for src_url in crest_sources:
        html = fetch_html(src_url)
        if not html:
            continue
        text = re.sub(r"<[^>]+>", " ", html)
        text = re.sub(r"\s+", " ", text)
        for m in re.finditer(r"(Blk\s+\d+[^.]{5,90}?Singapore\s+(\d{6}))", text, re.IGNORECASE):
            addr_snippet, postal = m.group(1).strip(), m.group(2)
            if postal in seen_postals:
                continue
            seen_postals.add(postal)
            provider = "Care Corner" if "carecorner" in src_url else "Club HEAL"
            services.append(
                SupportService(
                    id=f"crest-{postal}",
                    name=f"{provider} CREST Team ({addr_snippet[:42]}...)",
                    category="CREST (AIC-Funded)",
                    towns_served=["Neighbourhood"],
                    postal_code=postal,
                    supported_needs=[SupportNeed.STRESS_BURNOUT, SupportNeed.SOMEONE_TO_TALK],
                    is_hospital_free=True,
                    open_to_pass_holders=True,
                    cost_summary="Free (100% community-funded)",
                    referral_rule="No referral needed — walk in or call directly",
                    typical_wait="3–5 working days",
                    contact="AIC Hotline: 1800 650 6060",
                    official_url=src_url,
                )
            )

            scraped_count += 1

    # Always ensure flagship islandwide CREST hubs are included
    curated_crest = [
        ("crest-hougang", "CREST @ Hougang (SAMH / AIC Community Team)", "530401", ["Hougang"], "6387 3700"),
        ("crest-toa-payoh", "Care Corner CREST @ Toa Payoh", "310159", ["Toa Payoh", "Bishan"], "6353 1180"),
        ("crest-woodlands", "Care Corner CREST @ Woodlands", "737715", ["Woodlands", "Admiralty"], "6365 8751"),
        ("crest-tampines", "Club HEAL CREST @ Tampines", "520146", ["Tampines", "Simei"], "6899 3463"),
        ("crest-jurong", "Club HEAL CREST @ Bukit Batok / West", "650244", ["Bukit Batok", "Jurong"], "6899 3463"),
    ]
    for cid, name, postal, towns, tel in curated_crest:
        if postal not in seen_postals:
            seen_postals.add(postal)
            services.append(
                SupportService(
                    id=cid,
                    name=name,
                    category="CREST (AIC-Funded)",
                    towns_served=towns,
                    postal_code=postal,
                    supported_needs=[SupportNeed.STRESS_BURNOUT, SupportNeed.SOMEONE_TO_TALK],
                    is_hospital_free=True,
                    open_to_pass_holders=True,
                    cost_summary="Free (100% community-funded)",
                    referral_rule="No referral needed — walk in or call directly",
                    typical_wait="3–5 working days",
                    contact=tel,
                    official_url="https://www.aic.sg",
                )
            )

    print(f"[ok] Source 3: Loaded {len(services)} CREST teams ({scraped_count} scraped live).")

    return services
