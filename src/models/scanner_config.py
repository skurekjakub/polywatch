"""Scanner threshold configuration."""
from dataclasses import dataclass


@dataclass
class ScannerConfig:
    """Scanner threshold configuration."""
    min_market_volume: int = 1000
    whale_trade_size: int = 2000
    max_price_odds: float = 0.20
    refresh_seconds: int = 30
