"""Sidebar settings renderer."""
import streamlit as st


class SidebarRenderer:
    """Renders the sidebar with scanner settings."""
    
    def __init__(self, default_volume: int, default_odds: float, 
                 whale_threshold: int, refresh_seconds: int) -> None:
        self.default_volume = default_volume
        self.default_odds = default_odds
        self.whale_threshold = whale_threshold
        self.refresh_seconds = refresh_seconds
    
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
