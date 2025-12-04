"""Market scanning and filtering logic."""
import json
import re
from typing import Any

import pandas as pd

from src.models.opportunity import Opportunity


# Patterns for spam/gambling markets to filter out
SPAM_PATTERNS = [
    r"bitcoin.*reach.*\$[\d,]+",        # "Will Bitcoin reach $X"
    r"btc.*reach.*\$[\d,]+",            # "Will BTC reach $X"
    r"bitcoin.*hit.*\$[\d,]+",          # "Will Bitcoin hit $X"
    r"btc.*hit.*\$[\d,]+",              # "Will BTC hit $X"
    r"bitcoin.*above.*\$[\d,]+",        # "Bitcoin above $X"
    r"bitcoin.*below.*\$[\d,]+",        # "Bitcoin below $X"
    r"btc.*above.*\$[\d,]+",            # "BTC above $X"
    r"btc.*below.*\$[\d,]+",            # "BTC below $X"
    r"ethereum.*reach.*\$[\d,]+",       # ETH price predictions
    r"eth.*reach.*\$[\d,]+",
    r"bitcoin up or down",              # BTC up/down gambling
    r"btc.?up.?down",                   # BTC updown variations
    r"15min.*btc",                      # 15-minute BTC bets
    r"btc.*15.*min",
]

SPAM_REGEX = re.compile("|".join(SPAM_PATTERNS), re.IGNORECASE)


class MarketScanner:
    """Scans markets for underdog opportunities."""
    
    def __init__(self, min_volume: float, max_odds: float) -> None:
        """Initialize scanner with filter thresholds.
        
        Args:
            min_volume: Minimum market volume in USD
            max_odds: Maximum odds percentage (e.g., 5 for 5%)
        """
        self.min_volume: float = min_volume
        self.max_price: float = max_odds / 100  # Convert percentage to decimal
    
    def scan(self, data: list[dict[str, Any]]) -> pd.DataFrame:
        """Scan market data for underdog opportunities.
        
        Args:
            data: Raw event data from Gamma API
            
        Returns:
            DataFrame of matching opportunities
        """
        opportunities = []
        
        for event in data:
            for opp in self._scan_event(event):
                opportunities.append({
                    "Question": opp.question,
                    "Outcome": opp.outcome,
                    "Price": opp.price,
                    "Market Vol": opp.market_volume,
                    "Condition ID": opp.condition_id,
                    "Asset ID": opp.asset_id,
                    "Slug": opp.slug
                })
        
        return pd.DataFrame(opportunities)
    
    def _scan_event(self, event: dict[str, Any]) -> list[Opportunity]:
        """Scan a single event for opportunities."""
        opportunities = []
        slug = event.get('slug')
        title = event.get('title', '')
        
        # Skip spam/gambling markets
        if self._is_spam_market(title):
            return opportunities
        
        for market in event.get('markets', []):
            # Also check market question for spam
            question = market.get('question', '')
            if self._is_spam_market(question):
                continue
            
            for opp in self._scan_market(market, slug):
                opportunities.append(opp)
        
        return opportunities
    
    def _is_spam_market(self, text: str) -> bool:
        """Check if market title/question matches spam patterns."""
        return bool(SPAM_REGEX.search(text))
    
    def _scan_market(self, market: dict[str, Any], slug: str | None) -> list[Opportunity]:
        """Scan a single market for opportunities."""
        opportunities: list[Opportunity] = []
        outcomes = market.get('outcomes', [])
        clob_token_ids = market.get('clobTokenIds', [])
        condition_id = market.get('conditionId')
        
        # Parse JSON strings if needed (API returns strings like '["Yes", "No"]')
        if isinstance(outcomes, str):
            outcomes = json.loads(outcomes)
        if isinstance(clob_token_ids, str):
            clob_token_ids = json.loads(clob_token_ids)
        
        if not outcomes or not clob_token_ids or len(outcomes) != len(clob_token_ids):
            return opportunities
        
        try:
            prices_raw = market.get('outcomePrices', [])
            if not prices_raw:
                return opportunities
            
            # Parse JSON string if needed (API returns string like '["0.004", "0.996"]')
            if isinstance(prices_raw, str):
                prices_raw = json.loads(prices_raw)
            
            outcome_prices = [float(p) for p in prices_raw]
            total_vol = float(market.get('volume', 0))
            
            for i, price in enumerate(outcome_prices):
                if self._is_underdog(price, total_vol):
                    opportunities.append(Opportunity(
                        question=market.get('question'),
                        outcome=outcomes[i],
                        price=price,
                        market_volume=total_vol,
                        condition_id=condition_id,
                        asset_id=clob_token_ids[i],
                        slug=slug
                    ))
        except Exception:
            pass
        
        return opportunities
    
    def _is_underdog(self, price: float, volume: float) -> bool:
        """Check if an outcome qualifies as an underdog opportunity."""
        return 0.001 < price <= self.max_price and volume > self.min_volume
