"""Simple SMTP email sender for digest delivery."""

from __future__ import annotations

from typing import List, Dict, Any
import os
import smtplib
from email.mime.text import MIMEText
from email.utils import formatdate


class EmailSender:
    """Send digest emails via SMTP.

    Config keys (under `email` in config.yaml):
      - enabled: bool
      - smtp_host: str
      - smtp_port: int
      - use_tls: bool
      - username: str | None
      - password: str | None
      - from_address: str
      - to_addresses: list[str]
      - subject_prefix: str
    """

    def __init__(self, config: Dict[str, Any] | None = None) -> None:
        self.config = config or {}
        self.enabled = bool(self.config.get("enabled", False))

        # Allow overriding via environment if desired
        self.smtp_host = self.config.get("smtp_host") or os.getenv("SMTP_HOST")
        self.smtp_port = int(self.config.get("smtp_port", os.getenv("SMTP_PORT") or 587))
        self.use_tls = bool(self.config.get("use_tls", True))
        self.username = self.config.get("username") or os.getenv("SMTP_USERNAME")
        self.password = self.config.get("password") or os.getenv("SMTP_PASSWORD")
        self.from_address = self.config.get("from_address") or os.getenv("SMTP_FROM")
        self.to_addresses = self.config.get("to_addresses") or (
            os.getenv("SMTP_TO").split(",") if os.getenv("SMTP_TO") else []
        )
        self.subject_prefix = self.config.get("subject_prefix", "[AI Safety Digest]")

    def send_digest(self, subject_suffix: str, markdown_body: str) -> None:
        """Send the digest email if enabled and properly configured."""
        if not self.enabled:
            print("Email sending disabled in config; skipping.")
            return

        if not (self.smtp_host and self.from_address and self.to_addresses):
            print("Email configuration incomplete; skipping email send.")
            return

        subject = f"{self.subject_prefix} {subject_suffix}".strip()

        msg = MIMEText(markdown_body, "plain", "utf-8")
        msg["Subject"] = subject
        msg["From"] = self.from_address
        msg["To"] = ", ".join(self.to_addresses)
        msg["Date"] = formatdate(localtime=True)

        try:
            with smtplib.SMTP(self.smtp_host, self.smtp_port, timeout=30) as server:
                if self.use_tls:
                    server.starttls()
                if self.username and self.password:
                    server.login(self.username, self.password)
                server.send_message(msg)
            print(f"Sent digest email to {', '.join(self.to_addresses)}")
        except Exception as e:
            print(f"Error sending digest email: {e}")


