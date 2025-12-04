# Polywatch - AI Coding Instructions

## Project Overview

Polywatch is a Streamlit dashboard that monitors Polymarket prediction markets for "underdog" opportunities—outcomes with low odds but significant trading volume (potential whale activity).

## Architecture

```
dashboard.py              # Entry point - Dashboard class orchestrates the app
src/
  __init__.py             # Package exports
  models.py               # All dataclasses (APIConfig, ScannerConfig, Opportunity, TradeRow)
  config.py               # Default config instances (API_CONFIG, SCANNER_CONFIG)
  api.py                  # PolymarketClient class for API interactions
  scanner.py              # MarketScanner class for filtering opportunities
  ui.py                   # UI renderer classes (SidebarRenderer, TradeTableRenderer, etc.)
requirements.txt          # Python deps: streamlit, requests, pandas
.devcontainer/            # Dev container config (Python 3.12, auto-installs deps)
```

**Class Responsibilities:**
- `models.py` - All `@dataclass` definitions: `APIConfig`, `ScannerConfig`, `Opportunity`, `TradeRow`
- `config.py` - Default instances `API_CONFIG` and `SCANNER_CONFIG`
- `api.py` - `PolymarketClient` handles all API calls. Raise `RuntimeError` on failures.
- `scanner.py` - `MarketScanner` filters data using `Opportunity` model.
- `ui.py` - Renderer classes (`SidebarRenderer`, `MarketCardRenderer`, `TradeTableRenderer`, `LiveFeedRenderer`).
- `dashboard.py` - `Dashboard` class wires everything together, manages state.

**Data Flow:**
1. `PolymarketClient.fetch_markets()` → Gamma API → raw event data
2. `MarketScanner.scan()` → filters by price/volume → DataFrame
3. `*Renderer.render()` → Streamlit components → user sees results
4. User clicks "Deep Dive" → `PolymarketClient.fetch_trades()` → `TradeTableRenderer.render()`

## Development Workflow

```bash
# Run the dashboard (dev container auto-installs deps)
streamlit run dashboard.py

# Access at http://localhost:8501 (auto-forwarded)
```

**No tests exist** - this is a simple dashboard. Validate changes by running the app and checking the UI.

## Key Configuration Constants

Configuration dataclasses live in `src/models.py`, instances in `src/config.py`:

```python
# src/models.py
@dataclass
class ScannerConfig:
    min_market_volume: int = 1000      # Minimum USD volume to show market
    whale_trade_size: int = 5000       # Highlight trades above this USD value
    max_price_odds: float = 0.05       # Underdog threshold (5 cents / 5%)
    refresh_seconds: int = 30          # Cache TTL for API data

# src/config.py
SCANNER_CONFIG = ScannerConfig()  # Default instance
```

## Code Patterns

### OOP Structure
Each module uses classes with single responsibilities:
```python
# src/api.py
class PolymarketClient:
    def __init__(self, config: APIConfig = API_CONFIG):
        self.config = config
    
    def fetch_markets(self, limit: int = 50) -> list:
        ...
```

### Streamlit Caching
Caching is applied in `Dashboard` class (not in API client) to keep API module pure:
```python
@st.cache_data(ttl=SCANNER_CONFIG.refresh_seconds)
def _get_markets(_self) -> list:
    return _self.client.fetch_markets()
```

### Error Handling
API functions raise `RuntimeError`; UI catches and displays:
```python
# api.py
raise RuntimeError(f"Gamma API Error: {e}")

# dashboard.py
try:
    raw_data = get_markets()
except RuntimeError as e:
    st.error(str(e))
```

### Session State for UI Interactions
Market selection persists via `st.session_state` in `Dashboard` class:
```python
def _init_session_state(self):
    if 'selected_market' not in st.session_state:
        st.session_state.selected_market = None
```

### DataFrame Styling
Whale highlighting lives in `TradeTableRenderer` class in `src/ui.py`:
```python
def _highlight_row(self, row) -> list[str]:
    if row['Vol (USD)'] > self.whale_threshold:
        return ['background-color: #d4edda; color: black'] * len(row)
    return ['color: #888888'] * len(row)  # Muted gray for non-whales
```

## External APIs (No Auth Required)

| API | Endpoint | Purpose |
|-----|----------|---------|
| Gamma API | `gamma-api.polymarket.com/events` | Market metadata, prices, volumes |
| Data API | `data-api.polymarket.com/trades` | Individual trade history |

**Important:** These are read-only public APIs. The CLOB API (for trading) requires authentication and is not used here.

## When Extending

- **New filters**: Add to `scanner.py`, keep `MarketScanner.scan()` signature stable
- **New API endpoints**: Add to `PolymarketClient` in `api.py`, raise `RuntimeError` on failures
- **New UI components**: Add renderer class to `ui.py`, follow `*Renderer.render()` pattern
- **New settings**: Add to `ScannerConfig` dataclass in `models.py`, wire through `Dashboard`

## Code Style Rules

### No Backward Compatibility
Never add fallback patterns or backward-compatible code. Access dict fields directly:
```python
# WRONG - don't use fallbacks
slug = trade.get('eventSlug') or trade.get('slug', '')
title = trade.get('title', trade.get('outcome', 'Unknown'))

# CORRECT - direct access, fail fast
slug = trade['eventSlug']
title = trade['title']
```

If the API response structure changes, update the code to match the new structure. Don't maintain compatibility with old formats.
