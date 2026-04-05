"""
Config
-------
Loads all environment variables from .env file.
All sensitive credentials stay in .env — never hardcoded.
"""

import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    # OpenAI
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")

    # IMAP — for reading incoming emails
    IMAP_SERVER: str = os.getenv("IMAP_SERVER", "imap.gmail.com")
    IMAP_EMAIL: str = os.getenv("IMAP_EMAIL", "")
    IMAP_PASSWORD: str = os.getenv("IMAP_PASSWORD", "")

    # SMTP — for sending replies
    SMTP_SERVER: str = os.getenv("SMTP_SERVER", "smtp.gmail.com")
    SMTP_PORT: int = int(os.getenv("SMTP_PORT", "587"))
    SMTP_EMAIL: str = os.getenv("SMTP_EMAIL", "")
    SMTP_PASSWORD: str = os.getenv("SMTP_PASSWORD", "")

    def validate(self):
        """Check all required keys are present before running."""
        missing = []
        required = ["OPENAI_API_KEY", "IMAP_EMAIL", "IMAP_PASSWORD",
                    "SMTP_EMAIL", "SMTP_PASSWORD"]
        for key in required:
            if not getattr(self, key):
                missing.append(key)
        if missing:
            raise ValueError(f"Missing required environment variables: {missing}")


config = Config()
