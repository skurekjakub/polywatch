"""Whale trade logger - saves triggered trades to markdown file."""
import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Any


def _send_notification(title: str, message: str, url: str) -> None:
    """Send Windows toast notification (works from WSL and native Windows)."""
    # Escape quotes for PowerShell
    title = title.replace('"', '`"').replace("'", "`'")
    message = message.replace('"', '`"').replace("'", "`'")
    
    # PowerShell script for Windows toast notification
    ps_script = f'''
    [Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, ContentType = WindowsRuntime] | Out-Null
    [Windows.Data.Xml.Dom.XmlDocument, Windows.Data.Xml.Dom.XmlDocument, ContentType = WindowsRuntime] | Out-Null
    
    $template = @"
    <toast duration="long" launch="{url}">
        <visual>
            <binding template="ToastText02">
                <text id="1">{title}</text>
                <text id="2">{message}</text>
            </binding>
        </visual>
        <audio src="ms-winsoundevent:Notification.Default"/>
    </toast>
"@
    
    $xml = New-Object Windows.Data.Xml.Dom.XmlDocument
    $xml.LoadXml($template)
    $toast = [Windows.UI.Notifications.ToastNotification]::new($xml)
    [Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier("Polywatch").Show($toast)
    '''
    
    try:
        # Try powershell.exe (works from WSL and native Windows)
        subprocess.run(
            ['powershell.exe', '-NoProfile', '-Command', ps_script],
            capture_output=True,
            timeout=5
        )
    except (FileNotFoundError, subprocess.TimeoutExpired):
        # PowerShell not available (Linux without WSL, or timeout)
        pass


class WhaleLogger:
    """Logs whale trades to a markdown file, preventing duplicates."""
    
    def __init__(self, log_path: str = "whale_trades.md") -> None:
        self.log_path = Path(log_path)
        self.logged_hashes: set[str] = set()
        self._load_existing_hashes()
    
    def _load_existing_hashes(self) -> None:
        """Load already logged transaction hashes from file."""
        if not self.log_path.exists():
            self._init_log_file()
            return
        
        content = self.log_path.read_text()
        # Extract tx hashes from markdown (format: `0x...`)
        import re
        hashes = re.findall(r'`(0x[a-fA-F0-9]{64})`', content)
        self.logged_hashes = set(hashes)
    
    def _init_log_file(self) -> None:
        """Create log file with header."""
        header = """# 🐋 Whale Trade Log

Trades above threshold captured by Polywatch.

---

"""
        self.log_path.write_text(header)
    
    def log_trade(self, trade: dict[str, Any], threshold: int) -> bool:
        """Log a whale trade if not already logged.
        
        Args:
            trade: Trade data from API
            threshold: The whale threshold that was triggered
            
        Returns:
            True if trade was logged, False if duplicate
        """
        tx_hash = trade.get('transactionHash', '')
        if not tx_hash or tx_hash in self.logged_hashes:
            return False
        
        # Calculate trade details
        size = float(trade['size'])
        price = float(trade['price'])
        volume_usd = size * price
        
        # Only log if above threshold
        if volume_usd < threshold:
            return False
        
        side = trade['side']
        ts = int(trade['timestamp'])
        time_str = datetime.fromtimestamp(ts).strftime('%Y-%m-%d %H:%M:%S')
        title = trade['title']
        outcome = trade['outcome']
        market_slug = trade['eventSlug']
        trader = trade.get('pseudonym', trade.get('name', 'Unknown'))
        
        # Build markdown entry
        entry = f"""
## {time_str} - ${volume_usd:,.0f} {side}

| Field | Value |
|-------|-------|
| **Market** | [{title}](https://polymarket.com/event/{market_slug}) |
| **Outcome** | {outcome} |
| **Side** | {side} |
| **Size** | {size:,.2f} shares |
| **Price** | {price:.4f} |
| **Volume** | ${volume_usd:,.2f} |
| **Trader** | {trader} |
| **Tx** | `{tx_hash}` |

---
"""
        
        # Append to file
        with open(self.log_path, 'a') as f:
            f.write(entry)
        
        self.logged_hashes.add(tx_hash)
        
        # Send Windows notification
        _send_notification(
            title=f"🐋 ${volume_usd:,.0f} {side}",
            message=f"{outcome} on {title[:50]}",
            url=f"https://polymarket.com/event/{market_slug}"
        )
        
        return True
    
    def log_trades(self, trades: list[dict[str, Any]], threshold: int) -> int:
        """Log multiple trades, returns count of newly logged trades."""
        count = 0
        for trade in trades:
            if self.log_trade(trade, threshold):
                count += 1
        return count


# Global logger instance
_logger: WhaleLogger | None = None


def get_whale_logger() -> WhaleLogger:
    """Get or create the global whale logger."""
    global _logger
    if _logger is None:
        _logger = WhaleLogger()
    return _logger
