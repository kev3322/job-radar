"""Desktop notification when a new PDF report is ready (Windows toast, macOS, Linux notify-send).

Best effort: if the system has no notification support, it prints a line and moves on.
Turn it off with `notify: false` in config.yaml.
"""
from __future__ import annotations

import platform
import shutil
import subprocess
import sys
from pathlib import Path
from xml.sax.saxutils import escape

TEXT = {
    "es": ("job-radar: {n} ofertas nuevas", "Haz clic para abrir el PDF"),
    "en": ("job-radar: {n} new jobs", "Click to open the PDF"),
    "pt": ("job-radar: {n} vagas novas", "Clique para abrir o PDF"),
}

# PowerShell's own AppUserModelID: registered on every Windows 10/11, so no shortcut or install is needed.
_PS_APP_ID = r"{1AC14E77-02E7-4E5D-B744-2EB1AE5198B7}\WindowsPowerShell\v1.0\powershell.exe"


def windows_script(title: str, body: str, pdf: Path) -> str:
    uri = escape(pdf.resolve().as_uri(), {'"': "&quot;"})
    xml = (f'<toast activationType="protocol" launch="{uri}"><visual><binding template="ToastGeneric">'
           f"<text>{escape(title)}</text><text>{escape(body)}</text></binding></visual></toast>")
    xml = xml.replace("'", "''")  # PowerShell single-quoted string
    return (
        "[Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, ContentType=WindowsRuntime] > $null;"
        "[Windows.Data.Xml.Dom.XmlDocument, Windows.Data.Xml.Dom.XmlDocument, ContentType=WindowsRuntime] > $null;"
        f"$x = New-Object Windows.Data.Xml.Dom.XmlDocument; $x.LoadXml('{xml}');"
        "$t = New-Object Windows.UI.Notifications.ToastNotification $x;"
        f"[Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier('{_PS_APP_ID}').Show($t)"
    )


def command(title: str, body: str, pdf: Path, system: str | None = None) -> list[str] | None:
    """The command that shows the notification on this system, or None if there is none."""
    system = system or platform.system()
    if system == "Windows":
        return ["powershell", "-NoProfile", "-NonInteractive", "-WindowStyle", "Hidden",
                "-Command", windows_script(title, body, pdf)]
    if system == "Darwin":
        q = lambda v: v.replace("\\", "\\\\").replace('"', '\\"')  # AppleScript string
        return ["osascript", "-e", f'display notification "{q(f"{body}: {pdf}")}" with title "{q(title)}"']
    if shutil.which("notify-send"):
        return ["notify-send", "--app-name=job-radar", "--icon=x-office-document", title, f"{body}\n{pdf}"]
    return None


def send(n: int, pdf: Path, lang: str = "en") -> bool:
    title, body = TEXT.get(lang, TEXT["en"])
    cmd = command(title.format(n=n), body, pdf)
    if not cmd:
        print(f"{title.format(n=n)}: {pdf}", file=sys.stderr)
        return False
    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    try:
        subprocess.run(cmd, check=False, timeout=20, capture_output=True, creationflags=flags)
        return True
    except (OSError, subprocess.SubprocessError) as e:
        print(f"WARNING desktop notification failed: {e}", file=sys.stderr)
        return False
