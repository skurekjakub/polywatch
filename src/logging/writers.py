"""File writers for log entries."""
import re
from abc import ABC, abstractmethod
from pathlib import Path

from src.logging.entries import LogEntry, UnderdogLogEntry


class BaseLogWriter(ABC):
    """Abstract base writer for log files."""
    
    def __init__(self, log_path: str) -> None:
        self.log_path = Path(log_path)
        self.logged_hashes: set[str] = set()
        self._load_existing_hashes()
    
    def _load_existing_hashes(self) -> None:
        """Load already logged transaction hashes from file."""
        if not self.log_path.exists():
            self._init_log_file()
            return
        content = self.log_path.read_text()
        hashes = re.findall(r'`(0x[a-fA-F0-9]{64})`', content)
        self.logged_hashes = set(hashes)
    
    @abstractmethod
    def _init_log_file(self) -> None:
        """Create log file with header."""
        pass
    
    def is_duplicate(self, tx_hash: str) -> bool:
        return not tx_hash or tx_hash in self.logged_hashes
    
    def write(self, entry: LogEntry) -> None:
        """Write entry to log file."""
        with open(self.log_path, 'a') as f:
            f.write(entry.to_markdown())
        self.logged_hashes.add(entry.tx_hash)


class WhaleLogWriter(BaseLogWriter):
    """Writer for whale trade logs."""
    
    def __init__(self) -> None:
        super().__init__("whale_trades.md")
    
    def _init_log_file(self) -> None:
        header = """# 🐋 Whale Trade Log

Trades above threshold captured by Polywatch.

---

"""
        self.log_path.write_text(header)


class UnderdogLogWriter(BaseLogWriter):
    """Writer for underdog whale trade logs."""
    
    def __init__(self) -> None:
        super().__init__("underdog_whale_trades.md")
    
    def _init_log_file(self) -> None:
        header = """# 🎯 Underdog Whale Trade Log

Whale trades on underdog outcomes (below max odds threshold).

---

"""
        self.log_path.write_text(header)
