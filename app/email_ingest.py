"""
Email Ingestor
--------------
Connects to Gmail (or any IMAP server) and fetches unread emails
from the support inbox.

Why IMAP?
  Industry standard for reading emails programmatically.
  Works with Gmail, Outlook, Yahoo — any email provider.

Gmail Setup:
  Use an App Password (not your regular password).
  Gmail → Account → Security → App Passwords → Generate.
"""

import imaplib
import email
from email.header import decode_header
from app.config import config


def fetch_emails() -> list:
    """
    Connects to IMAP server and fetches all unread emails.

    Returns list of dicts:
        [{"from": "...", "subject": "...", "body": "..."}, ...]
    """
    emails = []

    try:
        # Connect to IMAP server
        mail = imaplib.IMAP4_SSL(config.IMAP_SERVER)
        mail.login(config.IMAP_EMAIL, config.IMAP_PASSWORD)
        mail.select("inbox")

        # Search for unread emails only
        status, messages = mail.search(None, "UNSEEN")

        if status != "OK" or not messages[0]:
            return []

        email_ids = messages[0].split()
        print(f"  Found {len(email_ids)} unread email(s)")

        for email_id in email_ids:
            # Fetch full email
            status, msg_data = mail.fetch(email_id, "(RFC822)")
            if status != "OK":
                continue

            raw_email = msg_data[0][1]
            msg = email.message_from_bytes(raw_email)

            # Decode subject
            subject, encoding = decode_header(msg["Subject"])[0]
            if isinstance(subject, bytes):
                subject = subject.decode(encoding or "utf-8", errors="ignore")

            sender = msg.get("From", "")

            # Extract plain text body
            body = ""
            if msg.is_multipart():
                for part in msg.walk():
                    if part.get_content_type() == "text/plain":
                        body = part.get_payload(decode=True).decode(
                            "utf-8", errors="ignore"
                        )
                        break
            else:
                body = msg.get_payload(decode=True).decode("utf-8", errors="ignore")

            if body.strip():
                emails.append({
                    "from": sender,
                    "subject": subject,
                    "body": body.strip()
                })

        mail.logout()

    except imaplib.IMAP4.error as e:
        print(f"  IMAP connection error: {e}")
        print("  Tip: Enable IMAP in Gmail settings and use an App Password.")

    return emails
