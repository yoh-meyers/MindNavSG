from enums.SupportNeed import SupportNeed
from pydantic import BaseModel, Field


class SupportService(BaseModel):
    id: str
    name: str
    category: str  # e.g., "CREST", "FSC", "CHAS_GP", "24/7 Text"
    towns_served: list[str]  # ["Islandwide"] or ["Hougang", "Sengkang"]
    postal_code: str | None = Field(
        None,
        pattern=r"^\d{6}$",
        description="6-digit SG postal code for OneMap geocoding",
    )
    lat: float | None = None  # Populated at build time via OneMap API
    lng: float | None = None
    supported_needs: list[SupportNeed]
    is_hospital_free: bool  # True = zero hospital/IMH involvement
    open_to_pass_holders: bool  # True = accessible without NRIC/PR
    cost_summary: str  # Plain-English transparent cost
    referral_rule: str  # e.g., "Self-referral via WhatsApp/walk-in"
    typical_wait: str  # e.g., "Same-day text / 3-5 days intake"
    contact: str
    official_url: str
