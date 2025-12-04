"""Underdog market opportunity."""
from dataclasses import dataclass


@dataclass
class Opportunity:
    """Represents an underdog market opportunity."""
    question: str | None
    outcome: str
    price: float
    market_volume: float
    condition_id: str | None
    asset_id: str
    slug: str | None
