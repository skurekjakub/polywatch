"""Polywatch - Polymarket Whale Hunter Dashboard."""
from typing import Any

import streamlit as st

from src.api import PolymarketClient
from src.config import SCANNER_CONFIG
from src.logging.service import get_logging_service
from src.models.scanner_config import ScannerConfig
from src.scanner import MarketScanner
from src.ui.header_renderer import HeaderRenderer
from src.ui.live_feed_renderer import LiveFeedRenderer
from src.ui.market_card_renderer import MarketCardRenderer
from src.ui.sidebar_renderer import SidebarRenderer
from src.ui.trade_table_renderer import TradeTableRenderer


class Dashboard:
    """Main dashboard application."""
    
    def __init__(self) -> None:
        self.client: PolymarketClient = PolymarketClient()
        self.config: ScannerConfig = SCANNER_CONFIG
        self._setup_page()
        self._init_session_state()
    
    def _setup_page(self) -> None:
        """Configure Streamlit page settings."""
        st.set_page_config(page_title="Polymarket Whale Hunter", layout="wide")
        st.title("🐋 Polymarket 'Underdog' Deep Dive")
    
    def _init_session_state(self) -> None:
        """Initialize session state for UI interactions."""
        if 'selected_market' not in st.session_state:
            st.session_state.selected_market = None
    
    def run(self) -> None:
        """Run the dashboard application."""
        # Render sidebar and get user settings
        sidebar = SidebarRenderer(
            default_volume=self.config.min_market_volume,
            default_odds=self.config.max_price_odds,
            whale_threshold=self.config.whale_trade_size,
            refresh_seconds=self.config.refresh_seconds
        )
        min_volume, max_odds, whale_threshold = sidebar.render()
        
        # Store whale_threshold in session state for live feed fragment
        st.session_state.whale_threshold = whale_threshold
        st.session_state.max_odds = max_odds / 100  # Convert percentage to decimal
        
        # Render live feed in sidebar
        self._render_live_feed()
        
        # Fetch data once and reuse
        raw_data = None
        df = None
        try:
            raw_data = self._get_markets()
            scanner = MarketScanner(min_volume, max_odds)
            df = scanner.scan(raw_data)
            HeaderRenderer.render(raw_data, len(df), max_odds)
        except RuntimeError:
            pass
        
        st.markdown(
            f"Scanning for volume spikes on outcomes with "
            f"**<{max_odds}% odds** and **>${min_volume:,} USD** volume."
        )
        
        # Main layout
        col1, col2 = st.columns([2, 1])
        
        with col1:
            self._render_scanner(min_volume, max_odds, df)
        
        with col2:
            self._render_trade_inspector(whale_threshold)
    
    def _render_scanner(self, min_volume: int, max_odds: int, df: Any = None) -> None:
        """Render the market scanner panel."""
        st.subheader("📡 Live Scanner")
        
        if st.button("Refresh Scanner"):
            st.cache_data.clear()
            st.rerun()
        
        try:
            if df is None:
                raw_data = self._get_markets()
                scanner = MarketScanner(min_volume, max_odds)
                df = scanner.scan(raw_data)
            
            if not df.empty:
                df = df.sort_values(by="Price", ascending=False)
                
                for i, (idx, row) in enumerate(df.iterrows()):
                    if MarketCardRenderer.render(row, i):
                        st.session_state.selected_market = row
            else:
                st.info("No active anomalies found.")
        except RuntimeError as e:
            st.error(str(e))
    
    def _render_trade_inspector(self, whale_threshold: int) -> None:
        """Render the trade inspector panel."""
        st.subheader("🔬 Trade Inspector")
        
        # Filter controls
        min_trade_size = st.slider(
            "Min Trade Size (USD)",
            min_value=0,
            max_value=10000,
            value=0,
            step=100,
            help="Filter out trades smaller than this USD value"
        )
        
        if st.session_state.selected_market is not None:
            sel = st.session_state.selected_market
            st.info(f"Inspecting: {sel['Outcome']} on '{sel['Question']}'")
            
            try:
                trades = self.client.fetch_trades(sel['Condition ID'], sel['Asset ID'])
                
                if trades:
                    renderer = TradeTableRenderer(whale_threshold, min_trade_size)
                    renderer.render(trades, sel['Slug'])
                else:
                    st.warning("No recent trades found for this specific outcome.")
            except RuntimeError as e:
                st.error(str(e))
        else:
            st.caption("Select a market from the left to see individual trades.")
    
    def _render_live_feed(self) -> None:
        """Render live trade feed in sidebar with auto-refresh."""
        
        @st.fragment(run_every=5)
        def live_feed_fragment() -> None:
            try:
                trades = self.client.fetch_recent_trades(limit=20)
                whale_threshold = st.session_state.get('whale_threshold', self.config.whale_trade_size)
                max_odds = st.session_state.get('max_odds', self.config.max_price_odds)
                
                # Log whale and underdog trades
                logger = get_logging_service()
                logger.log_trades(trades, whale_threshold, max_odds)
                
                feed_renderer = LiveFeedRenderer(whale_threshold)
                feed_renderer.render_content(trades)
            except RuntimeError:
                st.caption("Live feed unavailable")
        
        with st.sidebar:
            st.divider()
            st.subheader("📊 Live Feed")
            live_feed_fragment()
    
    @st.cache_data(ttl=SCANNER_CONFIG.refresh_seconds)
    def _get_markets(_self) -> list[dict[str, Any]]:
        """Fetch markets with caching."""
        return _self.client.fetch_markets()


# Run the dashboard
if __name__ == "__main__":
    app = Dashboard()
    app.run()
else:
    # Streamlit runs the file directly, not as __main__
    app = Dashboard()
    app.run()
