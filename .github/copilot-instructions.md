# Polywatch - AI Coding Instructions

## Overview
Streamlit dashboard monitoring Polymarket for underdog opportunities—low odds outcomes with whale activity.

## Architecture

```
dashboard.py           # Entry point - Dashboard orchestrates app
src/
  config.py            # Default instances: API_CONFIG, SCANNER_CONFIG
  api.py               # PolymarketClient - API interactions
  scanner.py           # MarketScanner - filters opportunities
  models/              # Dataclasses (one per file)
    api_config.py      # APIConfig
    scanner_config.py  # ScannerConfig
    opportunity.py     # Opportunity
    trade_row.py       # TradeRow
  ui/                  # Renderer classes (one per file)
    sidebar_renderer.py
    live_feed_renderer.py
    market_card_renderer.py
    trade_table_renderer.py
  logging/             # Trade logging (one class per file)
    entries.py         # LogEntry, UnderdogLogEntry
    writers.py         # BaseLogWriter, WhaleLogWriter, UnderdogLogWriter
    notifier.py        # WindowsNotifier
    service.py         # LoggingService
```

## OOP Principles

**One class per file.** Use inheritance for shared behavior:
```python
# entries.py - dataclass inheritance
@dataclass
class LogEntry:
    def to_markdown(self) -> str: ...

@dataclass  
class UnderdogLogEntry(LogEntry):
    def to_markdown(self) -> str: ...  # Override

# writers.py - ABC inheritance
class BaseLogWriter(ABC):
    @abstractmethod
    def _init_log_file(self) -> None: ...

class WhaleLogWriter(BaseLogWriter):
    def _init_log_file(self) -> None: ...
```

**Services orchestrate**, dataclasses hold data.

**Clean `__init__.py`** - just docstring, no exports. Import directly:
```python
# CORRECT
from src.models.scanner_config import ScannerConfig
from src.ui.sidebar_renderer import SidebarRenderer

# WRONG - don't re-export everything
from src.models import ScannerConfig  
```

## Key Patterns

**Error handling**: API raises `RuntimeError`, UI catches and displays.

**Caching**: Applied in `Dashboard`, not API client.

**No backward compatibility**: Access dict fields directly, fail fast.
```python
# WRONG
slug = trade.get('eventSlug') or trade.get('slug', '')

# CORRECT  
slug = trade['eventSlug']
```

## External APIs (No Auth)

| API | Endpoint | Purpose |
|-----|----------|---------|
| Gamma | `gamma-api.polymarket.com/events` | Market metadata |
| Data | `data-api.polymarket.com/trades` | Trade history |

## Extending

- **New filters**: Add to `MarketScanner.scan()`
- **New API calls**: Add to `PolymarketClient`, raise `RuntimeError`
- **New UI**: New file in `src/ui/`, class name `*Renderer`
- **New log types**: Inherit from `LogEntry`/`BaseLogWriter`
- **New models**: New file in `src/models/`
