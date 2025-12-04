"""Logging service - orchestrates trade logging."""
from typing import Any

from src.logging.entries import LogEntry, UnderdogLogEntry
from src.logging.notifier import WindowsNotifier
from src.logging.writers import UnderdogLogWriter, WhaleLogWriter


class LoggingService:
    """Service that orchestrates whale trade logging."""
    
    def __init__(self) -> None:
        self.whale_writer = WhaleLogWriter()
        self.underdog_writer = UnderdogLogWriter()
        self.notifier = WindowsNotifier()
    
    def log_trades(self, trades: list[dict[str, Any]], whale_threshold: int, max_odds: float) -> int:
        """Log trades that meet criteria. Returns count of logged trades."""
        count = 0
        for trade in trades:
            tx_hash = trade.get('transactionHash', '')
            
            # Skip if no tx hash
            if not tx_hash:
                continue
            
            # Create base entry to check volume
            entry = LogEntry.from_trade(trade)
            
            # Skip if below whale threshold
            if entry.volume_usd < whale_threshold:
                continue
            
            # Log to whale file if not duplicate
            if not self.whale_writer.is_duplicate(tx_hash):
                self.whale_writer.write(entry)
                self.notifier.send(entry)
                count += 1
            
            # Also log to underdog file if below max odds
            if entry.price <= max_odds and not self.underdog_writer.is_duplicate(tx_hash):
                underdog_entry = UnderdogLogEntry.from_trade(trade)
                self.underdog_writer.write(underdog_entry)
                self.notifier.send(underdog_entry)
        
        return count


# Global singleton
_service: LoggingService | None = None


def get_logging_service() -> LoggingService:
    """Get or create the global logging service."""
    global _service
    if _service is None:
        _service = LoggingService()
    return _service
