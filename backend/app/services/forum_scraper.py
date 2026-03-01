import json
import logging

logger = logging.getLogger(__name__)

PLATFORM_ALIASES = {
    "smg": "socialmediagirls",
    "socialmediagirls": "socialmediagirls",
    "simpcity": "simpcity",
    "nudostar": "nudostar",
}


def normalize_platform(platform: str) -> str:
    """Normalize platform name to canonical form."""
    key = platform.strip().lower()
    if key not in PLATFORM_ALIASES:
        raise ValueError(f"Unknown platform: {platform}")
    return PLATFORM_ALIASES[key]


class ForumScraper:
    """Stub scraper for forum account verification."""

    def __init__(self, platform: str, db=None):
        self.platform = platform
        self.db = db

    def test_account(self, account) -> bool:
        """Test whether an account's cookies are still valid."""
        cookies = json.loads(account.cookies_json) if account.cookies_json else {}
        if not cookies.get("xf_user"):
            return False
        # In production this would make an HTTP request to the forum
        # and check for a valid logged-in response.
        logger.info(
            "Account %s@%s cookie check (stub: assuming valid)",
            account.username,
            account.platform,
        )
        return True
