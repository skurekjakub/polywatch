"""Streamlit UI components and styling."""
from datetime import datetime
from typing import Any

import pandas as pd
import streamlit as st

from src.models import TradeRow


class SidebarRenderer:
    """Renders the sidebar with scanner settings."""
    
    def __init__(self, default_volume: int, default_odds: float, 
                 whale_threshold: int, refresh_seconds: int) -> None:
        self.default_volume: int = default_volume
        self.default_odds: float = default_odds
        self.whale_threshold: int = whale_threshold
        self.refresh_seconds: int = refresh_seconds
    
    def render(self) -> tuple[int, int, int]:
        """Render sidebar and return (min_volume, max_odds, whale_threshold) settings."""
        with st.sidebar:
            st.header("⚙️ Scanner Settings")
            
            min_volume = st.slider(
                "Minimum Market Volume (USD)",
                min_value=100,
                max_value=50000,
                value=self.default_volume,
                step=100,
                help="Only show markets with volume above this threshold"
            )
            
            max_odds = st.slider(
                "Maximum Odds (%)",
                min_value=1,
                max_value=25,
                value=int(self.default_odds * 100),
                step=1,
                help="Only show outcomes with odds below this percentage"
            )
            
            whale_threshold = st.slider(
                "Whale Threshold (USD)",
                min_value=100,
                max_value=50000,
                value=self.whale_threshold,
                step=100,
                help="Highlight trades above this USD value as whale trades"
            )
        
        return min_volume, max_odds, whale_threshold


class LiveFeedRenderer:
    """Renders the live trade feed in the sidebar."""
    
    def __init__(self, whale_threshold: int) -> None:
        self.whale_threshold: int = whale_threshold
    
    def render(self, trades: list[dict[str, Any]]) -> None:
        """Render live feed of recent trades (with sidebar wrapper)."""
        with st.sidebar:
            st.divider()
            st.subheader("📊 Live Feed")
            self.render_content(trades)
    
    def render_content(self, trades: list[dict[str, Any]]) -> None:
        """Render live feed content (without sidebar wrapper, for use in fragments)."""
        feed_container = st.container(height=300)
        
        with feed_container:
            for trade in trades:
                self._render_trade_item(trade)
    
    def _render_trade_item(self, trade: dict[str, Any]) -> None:
        """Render a single trade item in the feed."""
        size = float(trade['size'])
        price = float(trade['price'])
        volume_usd = size * price
        side = trade['side']
        ts = int(trade['timestamp'])
        time_str = datetime.fromtimestamp(ts).strftime('%H:%M:%S')
        
        # Get market info for link
        market_slug = trade['eventSlug']
        title = trade['title']
        # Truncate long titles
        display_title = title[:30] + '...' if len(title) > 30 else title
        
        # Determine styling
        is_buy = side == 'BUY'
        is_whale = volume_usd > self.whale_threshold
        
        if is_buy and is_whale:
            icon = "🐋"
            color = "#28a745"
        elif is_buy:
            icon = "🟢"
            color = "#6c9b6c"
        else:
            icon = "🔴"
            color = "#888888"
        
        # Build market link
        market_url = f"https://polymarket.com/event/{market_slug}"
        title_html = f"<a href='{market_url}' target='_blank' style='color: {color}; text-decoration: none;'>{display_title}</a>"
        
        # Compact display with market title link
        st.markdown(
            f"<div style='font-size: 0.8em; color: {color}; padding: 2px 0;'>"
            f"{icon} <b>{time_str}</b> ${volume_usd:,.0f} @ {price:.3f}<br/>"
            f"<span style='font-size: 0.9em; opacity: 0.9;'>{title_html}</span>"
            f"</div>",
            unsafe_allow_html=True
        )


class MarketCardRenderer:
    """Renders market opportunity cards."""
    
    @staticmethod
    def render(row: pd.Series, index: int) -> bool:
        """Render a single market card.
        
        Returns:
            True if the Deep Dive button was clicked
        """
        with st.container():
            c1, c2, c3, c4, c5 = st.columns([3, 1, 1, 1, 0.3])
            c1.markdown(f"**{row['Question']}**")
            c2.caption(f"Outcome: {row['Outcome']}")
            c3.caption(f"Price: {row['Price']:.3f}¢")
            c4.caption(f"Vol: ${row['Market Vol']:,.0f}")
            
            clicked = c5.button("🔍", key=f"btn_{index}")
            st.divider()
            return clicked


class TradeTableRenderer:
    """Renders trade tables with whale highlighting."""
    
    def __init__(self, whale_threshold: int, min_trade_size: int = 0) -> None:
        self.whale_threshold: int = whale_threshold
        self.min_trade_size: int = min_trade_size
    
    def render(self, trades: list[dict[str, Any]], slug: str) -> None:
        """Render the trade inspector table with whale highlighting."""
        trade_rows = self._parse_trades(trades)
        
        # Filter by minimum trade size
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
        """Apply styling to trade rows based on BUY side and volume.
        
        - Whale BUY trades (above threshold): bold green background
        - Regular BUY trades (below threshold): faded green text (no background)
        - SELL trades: muted gray text
        """
        is_buy = row['Side'] == 'BUY'
        is_whale = row['Vol (USD)'] > self.whale_threshold
        
        if is_buy and is_whale:
            # Bold green for whale buys
            return ['background-color: #28a745; color: white; font-weight: bold'] * len(row)
        elif is_buy:
            # Faded green text for regular buys (same background as sells)
            return ['color: #6c9b6c'] * len(row)
        else:
            # Gray for sells
            return ['color: #888888'] * len(row)
