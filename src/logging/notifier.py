"""Windows toast notification sender."""
import subprocess

from src.logging.entries import LogEntry


class WindowsNotifier:
    """Sends Windows toast notifications via PowerShell."""
    
    @staticmethod
    def send(entry: LogEntry) -> None:
        """Send toast notification for a log entry."""
        title = entry.notification_title().replace('"', '`"').replace("'", "`'")
        message = entry.notification_message().replace('"', '`"').replace("'", "`'")
        url = f"https://polymarket.com/event/{entry.market_slug}"
        
        ps_script = f'''
        [Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, ContentType = WindowsRuntime] | Out-Null
        [Windows.Data.Xml.Dom.XmlDocument, Windows.Data.Xml.Dom.XmlDocument, ContentType = WindowsRuntime] | Out-Null
        
        $template = @"
        <toast duration="long" activationType="protocol" launch="{url}">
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
            subprocess.run(
                ['powershell.exe', '-NoProfile', '-Command', ps_script],
                capture_output=True,
                timeout=5
            )
        except (FileNotFoundError, subprocess.TimeoutExpired):
            pass
