"""Log entry dataclasses with inheritance."""
from dataclasses import dataclass
from datetime import datetime
from typing import Any


@dataclass
class LogEntry:
    """Base log entry for trades."""
    tx_hash: str
    timestamp: datetime
    title: str
    outcome: str
    market_slug: str
    side: str
    size: float
    price: float
    volume_usd: float
    trader: str
    
    @classmethod
    def from_trade(cls, trade: dict[str, Any]) -> "LogEntry":
        """Create LogEntry from API trade data."""
        size = float(trade['size'])
        price = float(trade['price'])
        return cls(
            tx_hash=trade['transactionHash'],
            timestamp=datetime.fromtimestamp(int(trade['timestamp'])),
            title=trade['title'],
            outcome=trade['outcome'],
            market_slug=trade['eventSlug'],
            side=trade['side'],
            size=size,
            price=price,
            volume_usd=size * price,
            trader=trade.get('pseudonym', trade.get('name', 'Unknown'))
        )
    
    def to_markdown(self) -> str:
        """Render entry as markdown."""
        time_str = self.timestamp.strftime('%Y-%m-%d %H:%M:%S')
        return f"""
## {time_str} - ${self.volume_usd:,.0f} {self.side}

| Field | Value |
|-------|-------|
| **Market** | [{self.title}](https://polymarket.com/event/{self.market_slug}) |
| **Outcome** | {self.outcome} |
| **Side** | {self.side} |
| **Size** | {self.size:,.2f} shares |
| **Price** | {self.price:.4f} |
| **Volume** | ${self.volume_usd:,.2f} |
| **Trader** | {self.trader} |
| **Tx** | `{self.tx_hash}` |

---
"""
    
    def notification_title(self) -> str:
        return f"🐋 ${self.volume_usd:,.0f} {self.side}"
    
    def notification_message(self) -> str:
        return f"{self.outcome} on {self.title[:50]}"


@dataclass
class UnderdogLogEntry(LogEntry):
    """Log entry for underdog whale trades with odds info."""
    
    @property
    def odds_pct(self) -> float:
        return self.price * 100
    
    def to_markdown(self) -> str:
        """Render entry as markdown with odds."""
        time_str = self.timestamp.strftime('%Y-%m-%d %H:%M:%S')
        return f"""
## {time_str} - ${self.volume_usd:,.0f} {self.side} @ {self.odds_pct:.1f}% odds 🎯

| Field | Value |
|-------|-------|
| **Market** | [{self.title}](https://polymarket.com/event/{self.market_slug}) |
| **Outcome** | {self.outcome} |
| **Side** | {self.side} |
| **Odds** | {self.odds_pct:.2f}% |
| **Size** | {self.size:,.2f} shares |
| **Price** | {self.price:.4f} |
| **Volume** | ${self.volume_usd:,.2f} |
| **Trader** | {self.trader} |
| **Tx** | `{self.tx_hash}` |

---
"""
    
    def notification_title(self) -> str:
        return f"🎯 UNDERDOG ${self.volume_usd:,.0f} {self.side}"
    
    def notification_message(self) -> str:
        return f"{self.outcome} @ {self.odds_pct:.1f}% on {self.title[:40]}"
