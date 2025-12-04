# 🐋 Polywatch - Polymarket Whale Hunter

A local Streamlit dashboard to track "underdog" markets on Polymarket with significant volume.

## Features

- Tracks markets with **<5% odds** but significant trading volume
- Uses Polymarket's free Gamma API (no API keys required)
- Auto-refreshes data every 30 seconds
- Runs entirely locally for safety

## Quick Start

### Using Dev Container (Recommended)

1. Open this folder in VS Code
2. When prompted, click "Reopen in Container"
3. Once the container is built, run:
   ```bash
   streamlit run dashboard.py
   ```
4. The dashboard will open automatically at `http://localhost:8501`

### Manual Setup

```bash
pip install -r requirements.txt
streamlit run dashboard.py
```

## Configuration

Edit these variables in `dashboard.py` to customize:

| Variable | Default | Description |
|----------|---------|-------------|
| `MIN_VOLUME_THRESHOLD` | 1000 | Minimum market volume in USD |
| `MAX_PRICE_ODDS` | 0.05 | Maximum price/odds (5% = 0.05) |
| `REFRESH_SECONDS` | 30 | Cache TTL for API data |

## Architecture

- **Data Source**: Gamma API (`gamma-api.polymarket.com`) - Polymarket's indexer
- **Filter Logic**: Active markets → outcomes with price < 5% and volume > threshold
- **Visualization**: Streamlit renders as auto-refreshing table

## API Notes

- **Gamma API** (used here): Read-only, public, no keys required - perfect for dashboards
- **CLOB API**: For trading/placing orders - requires API keys and signing

## Upgrading to "Pro" Version

To track specific trade spikes (e.g., "Someone just bought $5k of NO"), you can extend the script to hit the CLOB Ticker Endpoint:

```
GET https://clob.polymarket.com/trades?token_id=<clobTokenId>
```

This returns individual buy/sell orders for whale signal detection.
