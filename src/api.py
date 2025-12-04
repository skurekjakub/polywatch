"""Polymarket API client."""
from typing import Any

import requests

from src.config import API_CONFIG
from src.models.api_config import APIConfig


class PolymarketClient:
    """Client for Polymarket API endpoints."""
    
    def __init__(self, config: APIConfig = API_CONFIG) -> None:
        self.config: APIConfig = config
    
    def fetch_markets(self, limit: int = 50) -> list[dict[str, Any]]:
        """Fetch active markets from Gamma API, ordered by 24h volume.
        
        Args:
            limit: Maximum number of events to fetch
            
        Returns:
            List of event dictionaries
            
        Raises:
            RuntimeError: If API request fails
        """
        params = {
            "limit": limit,
            "active": "true",
            "closed": "false",
            "order": "volume_24h:desc"
        }
        try:
            response = requests.get(self.config.gamma_url, params=params)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            raise RuntimeError(f"Gamma API Error: {e}")
    
    def fetch_trades(self, condition_id: str, asset_id: str, limit: int = 100) -> list[dict[str, Any]]:
        """Fetch recent trades for a specific market outcome.
        
        Args:
            condition_id: The market condition ID
            asset_id: The specific outcome token ID
            limit: Maximum number of trades to fetch
            
        Returns:
            List of trade dictionaries filtered to the specified asset
            
        Raises:
            RuntimeError: If API request fails
        """
        params = {
            "market": condition_id,
            "limit": limit
        }
        try:
            response = requests.get(self.config.trade_url, params=params)
            response.raise_for_status()
            trades = response.json()
            # Filter strictly for the asset (outcome) we care about
            return [t for t in trades if t.get('asset') == asset_id]
        except Exception as e:
            raise RuntimeError(f"Trade API Error: {e}")

    def fetch_recent_trades(self, limit: int = 20) -> list[dict[str, Any]]:
        """Fetch most recent trades across all markets.
        
        Args:
            limit: Maximum number of trades to fetch
            
        Returns:
            List of recent trade dictionaries
            
        Raises:
            RuntimeError: If API request fails
        """
        params = {"limit": limit}
        try:
            response = requests.get(self.config.trade_url, params=params)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            raise RuntimeError(f"Trade API Error: {e}")
