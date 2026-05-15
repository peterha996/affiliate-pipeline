import logging
from datetime import datetime, timezone

from src.crawler.fetcher import fetch_page, resolve_affiliate_url
from src.crawler.parser import ParsedProduct, parse_product_html
from src.crawler.fallback import fetch_page_selenium
from src.models.base import get_session
from src.models.product import Product
from src.utils.config import get_config

logger = logging.getLogger("affiliate")


def crawl_product(affiliate_url: str) -> Product | None:
    """Crawl a Shopee product from an affiliate link and save to DB.

    Returns the Product if successful, None otherwise.
    """
    cfg = get_config().crawler

    try:
        final_url = resolve_affiliate_url(affiliate_url)
    except Exception as e:
        logger.error("Failed to resolve affiliate URL: %s", e)
        return None

    parsed = _fetch_and_parse(final_url)

    if not parsed or not parsed.name:
        if cfg.use_selenium_fallback:
            logger.info("HTTP parse got no product name, trying Selenium fallback")
            try:
                html = fetch_page_selenium(final_url)
                parsed = parse_product_html(html, final_url)
            except Exception as e:
                logger.error("Selenium fallback also failed: %s", e)
                return None
        else:
            logger.warning("Selenium fallback disabled in config")

    if not parsed or not parsed.name:
        logger.error(
            "Could not extract product info from %s. Shopee may require login or "
            "the page is JS-rendered beyond what Selenium can handle. "
            "Try a different product URL or check network.",
            final_url[:60],
        )
        return None

    return _save_product(affiliate_url, final_url, parsed)


def _fetch_and_parse(url: str) -> ParsedProduct | None:
    try:
        html = fetch_page(url)
        return parse_product_html(html, url)
    except Exception as e:
        logger.warning("HTTP fetch failed: %s", e)
        return None


def _save_product(affiliate_url: str, final_url: str, parsed: ParsedProduct) -> Product:
    session = get_session()
    try:
        existing = session.query(Product).filter(
            Product.shopee_url == final_url
        ).first()
        if existing:
            logger.info("Product already in DB: id=%d", existing.id)
            existing.affiliate_url = affiliate_url
            existing.name = parsed.name
            existing.price = parsed.price
            existing.description = parsed.description
            existing.specs = parsed.specs
            existing.rating = parsed.rating
            existing.images = parsed.images
            existing.crawled_at = datetime.now(timezone.utc)
            session.commit()
            return existing

        product = Product(
            shopee_url=final_url,
            affiliate_url=affiliate_url,
            name=parsed.name,
            price=parsed.price,
            description=parsed.description,
            specs=parsed.specs,
            rating=parsed.rating,
            images=parsed.images,
            crawled_at=datetime.now(timezone.utc),
        )
        session.add(product)
        session.commit()
        logger.info("Saved product id=%d name=%s", product.id, product.name[:30])
        return product
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
