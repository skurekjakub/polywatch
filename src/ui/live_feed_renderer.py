"""Live trade feed renderer."""
from datetime import datetime
from typing import Any

import streamlit as st


class LiveFeedRenderer:
    """Renders the live trade feed in the sidebar."""
    
    def __init__(self, whale_threshold: int) -> None:
        self.whale_threshold = whale_threshold
    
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
        
        market_slug = trade['eventSlug']
        title = trade['title']
        display_title = title[:30] + '...' if len(title) > 30 else title
        
        is_buy = side == 'BUY'
        is_whale = volume_usd > self.whale_threshold
        
        if is_buy and is_whale:
            icon, color = "🐋", "#28a745"
        elif is_buy:
            icon, color = "🟢", "#6c9b6c"
        else:
            icon, color = "🔴", "#888888"
        
        market_url = f"https://polymarket.com/event/{market_slug}"
        title_html = f"<a href='{market_url}' target='_blank' style='color: {color}; text-decoration: none;'>{display_title}</a>"
        
        st.markdown(
            f"<div style='font-size: 0.8em; color: {color}; padding: 2px 0;'>"
            f"{icon} <b>{time_str}</b> ${volume_usd:,.0f} @ {price:.3f}<br/>"
            f"<span style='font-size: 0.9em; opacity: 0.9;'>{title_html}</span>"
            f"</div>",
            unsafe_allow_html=True
        )
