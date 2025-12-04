"""Trade table renderer with whale highlighting."""
from datetime import datetime
from typing import Any

import pandas as pd
import streamlit as st

from src.models.trade_row import TradeRow


class TradeTableRenderer:
    """Renders trade tables with whale highlighting."""
    
    def __init__(self, whale_threshold: int, min_trade_size: int = 0) -> None:
        self.whale_threshold = whale_threshold
        self.min_trade_size = min_trade_size
    
    def render(self, trades: list[dict[str, Any]], slug: str) -> None:
        """Render the trade inspector table with whale highlighting."""
        trade_rows = self._parse_trades(trades)
        trade_rows = [t for t in trade_rows if t.volume_usd >= self.min_trade_size]
        
        if not trade_rows:
            st.warning(f"No trades above ${self.min_trade_size:,} filter.")
            return
        
        trade_data = [{
            "Time": t.time,
            "Side": t.side,
            "Price": t.price,
            "Size (Shares)": t.size,
            "Vol (USD)": t.volume_usd
        } for t in trade_rows]
        
        tdf = pd.DataFrame(trade_data)
        
        st.dataframe(
            tdf.style.apply(self._highlight_row, axis=1),
            width="stretch",
            hide_index=True
        )
        
        st.markdown(f"[View on Polymarket](https://polymarket.com/event/{slug})")
    
    def _parse_trades(self, trades: list[dict[str, Any]]) -> list[TradeRow]:
        """Parse raw trade data into TradeRow objects."""
        rows = []
        for t in trades:
            size = float(t.get('size', 0))
            price = float(t.get('price', 0))
            volume_usd = size * price
            side = t.get('side', 'UNKNOWN')
            ts = int(t.get('timestamp', 0))
            
            rows.append(TradeRow(
                time=datetime.fromtimestamp(ts).strftime('%H:%M:%S'),
                side=side,
                price=f"{price:.3f}",
                size=f"{size:,.0f}",
                volume_usd=volume_usd
            ))
        return rows
    
    def _highlight_row(self, row: pd.Series) -> list[str]:
        """Apply styling to trade rows."""
        is_buy = row['Side'] == 'BUY'
        is_whale = row['Vol (USD)'] > self.whale_threshold
        
        if is_buy and is_whale:
            return ['background-color: #28a745; color: white; font-weight: bold'] * len(row)
        elif is_buy:
            return ['color: #6c9b6c'] * len(row)
        else:
            return ['color: #888888'] * len(row)
