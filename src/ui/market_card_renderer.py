"""Market opportunity card renderer."""
import pandas as pd
import streamlit as st


class MarketCardRenderer:
    """Renders market opportunity cards."""
    
    @staticmethod
    def render(row: pd.Series, index: int) -> bool:
        """Render a single market card. Returns True if Deep Dive clicked."""
        with st.container():
            c1, c2, c3, c4, c5 = st.columns([3, 1, 1, 1, 0.3])
            c1.markdown(f"**{row['Question']}**")
            c2.caption(f"Outcome: {row['Outcome']}")
            c3.caption(f"Price: {row['Price']:.3f}¢")
            c4.caption(f"Vol: ${row['Market Vol']:,.0f}")
            
            clicked = c5.button("🔍", key=f"btn_{index}")
            st.divider()
            return clicked
