"""Trade row for display."""
from dataclasses import dataclass


@dataclass
class TradeRow:
    """Represents a single trade for display."""
    time: str
    side: str
    price: str
    size: str
    volume_usd: float
