"""Dashboard header with market statistics."""
from typing import Any

import streamlit as st


class HeaderRenderer:
    """Renders the dashboard header with market statistics."""
    
    @staticmethod
    def render(raw_data: list[dict[str, Any]], underdog_count: int, max_odds: int) -> None:
        """Render header with market stats."""
        total_markets = 0
        total_volume_24h = 0.0
        
        for event in raw_data:
            markets = event.get('markets', [])
            total_markets += len(markets)
            for market in markets:
                total_volume_24h += float(market.get('volume24hr', 0))
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("📊 Active Events", f"{len(raw_data):,}")
        
        with col2:
            st.metric("🎯 Active Markets", f"{total_markets:,}")
        
        with col3:
            if total_volume_24h >= 1_000_000:
                vol_str = f"${total_volume_24h / 1_000_000:.1f}M"
            else:
                vol_str = f"${total_volume_24h / 1_000:,.0f}K"
            st.metric("💰 24h Volume", vol_str)
        
        with col4:
            st.metric(f"🐋 Underdogs (<{max_odds}%)", f"{underdog_count:,}")
        
        st.divider()
