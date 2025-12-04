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
