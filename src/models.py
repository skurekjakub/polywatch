"""Data models and dataclasses for Polywatch."""
from dataclasses import dataclass


@dataclass
class APIConfig:
    """API endpoint configuration."""
    gamma_url: str = "https://gamma-api.polymarket.com/events"
    trade_url: str = "https://data-api.polymarket.com/trades"


@dataclass
class ScannerConfig:
    """Scanner threshold configuration."""
    min_market_volume: int = 1000      # Market must have >$1k volume to be scanned
    whale_trade_size: int = 5000       # Highlight individual trades larger than this USD
    max_price_odds: float = 0.05       # "Underdog" threshold (e.g. 5 cents)
    refresh_seconds: int = 30          # Cache TTL for API data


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


@dataclass
class TradeRow:
    """Represents a single trade for display."""
    time: str
    side: str
    price: str
    size: str
    volume_usd: float
