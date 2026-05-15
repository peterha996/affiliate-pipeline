import logging
import time

import httpx

from src.utils.config import get_config

logger = logging.getLogger("affiliate")

_last_request_time: float = 0.0


def _rate_limit():
    global _last_request_time
    cfg = get_config().crawler
    elapsed = time.monotonic() - _last_request_time
    if elapsed < cfg.rate_limit_seconds:
        wait = cfg.rate_limit_seconds - elapsed
        logger.debug("Rate limit: waiting %.1fs", wait)
        time.sleep(wait)
    _last_request_time = time.monotonic()


def resolve_affiliate_url(affiliate_url: str) -> str:
    """Follow redirects on an affiliate URL to get the final Shopee product URL."""
    cfg = get_config().crawler
    _rate_limit()

    with httpx.Client(
        follow_redirects=True,
        timeout=cfg.request_timeout,
        headers={"User-Agent": cfg.user_agent},
    ) as client:
        try:
            response = client.head(affiliate_url)
            response.raise_for_status()
            final_url = str(response.url)
            logger.info("Resolved affiliate URL → %s", final_url)
            return final_url
        except httpx.HTTPError:
            logger.debug("HEAD failed, trying GET for redirect resolution")
            response = client.get(affiliate_url)
            response.raise_for_status()
            final_url = str(response.url)
            logger.info("Resolved affiliate URL → %s", final_url)
            return final_url


def fetch_page(url: str) -> str:
    """Fetch the HTML content of a Shopee product page."""
    cfg = get_config().crawler
    _rate_limit()

    with httpx.Client(
        follow_redirects=True,
        timeout=cfg.request_timeout,
        headers={
            "User-Agent": cfg.user_agent,
            "Accept": "text/html,application/xhtml+xml",
            "Accept-Language": "vi-VN,vi;q=0.9",
        },
    ) as client:
        response = client.get(url)
        response.raise_for_status()
        logger.info("Fetched page: %d bytes", len(response.text))
        return response.text
