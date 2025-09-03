from __future__ import annotations

from email.mime.text import MIMEText
from email.utils import formatdate
import smtplib, ssl
from ..schemas import AlertEvent, ChannelEmail

class EmailNotifier:
    def __init__(self, cfg: ChannelEmail):
        self.cfg = cfg

    def send(self, ev: AlertEvent) -> None:
        if not self.cfg.enabled or not self.cfg.smtp_host or not self.cfg.to_addrs:
            return
        msg = MIMEText(f"{ev.message}\n\nLabels: {ev.labels}\nPayload: {ev.payload}")
        msg["Subject"] = f"[{ev.severity.upper()}] {ev.title}"
        msg["From"] = self.cfg.from_addr or self.cfg.smtp_user
        msg["To"] = ", ".join(self.cfg.to_addrs)
        msg["Date"] = formatdate(localtime=True)
        if self.cfg.smtp_tls:
            context = ssl.create_default_context()
            with smtplib.SMTP(self.cfg.smtp_host, self.cfg.smtp_port, timeout=10) as s:
                s.starttls(context=context)
                if self.cfg.smtp_user:
                    s.login(self.cfg.smtp_user, self.cfg.smtp_password)
                s.sendmail(msg["From"], self.cfg.to_addrs, msg.as_string())
        else:
            with smtplib.SMTP(self.cfg.smtp_host, self.cfg.smtp_port, timeout=10) as s:
                if self.cfg.smtp_user:
                    s.login(self.cfg.smtp_user, self.cfg.smtp_password)
                s.sendmail(msg["From"], self.cfg.to_addrs, msg.as_string())
