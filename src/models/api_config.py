"""API endpoint configuration."""
from dataclasses import dataclass


@dataclass
class APIConfig:
    """API endpoint configuration."""
    gamma_url: str = "https://gamma-api.polymarket.com/events"
    trade_url: str = "https://data-api.polymarket.com/trades"
