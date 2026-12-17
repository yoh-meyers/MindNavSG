from schemas.SupportService import SupportService
from utils.data_scrape.crest import ingest_crest_teams
from utils.data_scrape.msf_fam import ingest_msf_fam_centres
from utils.data_scrape.msf_fsc import ingest_msf_fsc_geojson


def load_all_services(base_seed: list[SupportService]) -> list[SupportService]:
    """
    Combines base islandwide hotlines/GPs with all 3 ingested directory sources,
    deduplicated by ID.
    """
    combined = list(base_seed)
    combined.extend(ingest_msf_fsc_geojson())
    combined.extend(ingest_msf_fam_centres())
    combined.extend(ingest_crest_teams())

    deduped: dict[str, SupportService] = {}
    for svc in combined:
        deduped[svc.id] = svc

    return list(deduped.values())
