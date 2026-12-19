"""Responsive HTML notification template for automated processes.

Typical use: an RPA sends "process finished" or "process failed" emails.
Colors, logo and footer are parameters, so the template carries no branding.
"""
from __future__ import annotations

from html import escape

STATUS_STYLES = {
    "success": {"color": "#1a7f37", "icon": "&#10004;", "label": "Proceso exitoso"},
    "error": {"color": "#cf222e", "icon": "&#10006;", "label": "Proceso con errores"},
    "info": {"color": "#0969da", "icon": "&#8505;", "label": "Información"},
}


def notification_html(title: str, message: str, status: str = "success", *,
                      details: dict[str, str] | None = None, logo_url: str | None = None,
                      footer: str = "Mensaje generado automáticamente. Por favor no responder.") -> str:
    """Build the HTML body. ``message`` may contain simple HTML; ``details`` renders a table."""
    style = STATUS_STYLES.get(status, STATUS_STYLES["info"])
    logo = f'<img src="{escape(logo_url)}" alt="logo" style="max-height:48px;margin-bottom:12px;">' if logo_url else ""
    rows = "".join(
        f'<tr><td style="padding:6px 10px;color:#57606a;">{escape(k)}</td>'
        f'<td style="padding:6px 10px;font-weight:600;">{escape(str(v))}</td></tr>'
        for k, v in (details or {}).items()
    )
    table = f'<table style="width:100%;border-collapse:collapse;margin-top:16px;background:#f6f8fa;">{rows}</table>' if rows else ""
    return f"""<!DOCTYPE html>
<html><body style="margin:0;padding:24px;background:#f0f2f5;font-family:Segoe UI,Arial,sans-serif;">
  <div style="max-width:600px;margin:auto;background:#ffffff;border-radius:8px;overflow:hidden;">
    <div style="background:{style['color']};color:#ffffff;padding:28px 24px;text-align:center;">
      {logo}
      <div style="font-size:36px;line-height:1;">{style['icon']}</div>
      <div style="font-size:13px;letter-spacing:1px;text-transform:uppercase;margin-top:8px;">{style['label']}</div>
    </div>
    <div style="padding:24px;color:#24292f;">
      <h2 style="margin:0 0 12px;font-size:20px;">{escape(title)}</h2>
      <div style="font-size:15px;line-height:1.5;">{message}</div>
      {table}
    </div>
    <div style="padding:14px 24px;background:#f6f8fa;color:#57606a;font-size:12px;text-align:center;">{escape(footer)}</div>
  </div>
</body></html>"""
