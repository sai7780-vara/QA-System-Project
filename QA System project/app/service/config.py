import os

class Config:
    # NOTE: use HTTP (not HTTPS) and include trailing slash to avoid redirect issues.
    MESSAGES_API_URL: str = os.getenv(
        "MESSAGES_API_URL",
        "http://november7-730026606190.europe-west1.run.app/messages/"
    )

cfg = Config()
