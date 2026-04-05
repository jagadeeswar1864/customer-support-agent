"""
Email Sender
-------------
Sends the final reviewed reply to the customer via SMTP.

Uses Gmail SMTP by default — works with any SMTP provider.

Gmail Setup:
  Same App Password used for IMAP works here too.
  SMTP host: smtp.gmail.com, port: 587 (TLS)
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from app.config import config


def send_email(to_address: str, subject: str, body: str) -> bool:
    """
    Sends an email reply to the customer.

    Args:
        to_address : Customer's email address
        subject    : Reply subject line (usually "Re: original subject")
        body       : Final reviewed reply text

    Returns:
        True if sent successfully, False if failed
    """
    try:
        # Build the email
        msg = MIMEMultipart()
        msg["From"] = config.SMTP_EMAIL
        msg["To"] = to_address
        msg["Subject"] = subject
        msg.attach(MIMEText(body, "plain"))

        # Connect and send via TLS
        with smtplib.SMTP(config.SMTP_SERVER, config.SMTP_PORT) as server:
            server.ehlo()
            server.starttls()   # encrypt the connection
            server.login(config.SMTP_EMAIL, config.SMTP_PASSWORD)
            server.sendmail(config.SMTP_EMAIL, to_address, msg.as_string())

        return True

    except smtplib.SMTPAuthenticationError:
        print(f"  ✗ SMTP auth failed — check your App Password in .env")
        return False

    except smtplib.SMTPException as e:
        print(f"  ✗ Failed to send email to {to_address}: {e}")
        return False
