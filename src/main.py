"""Affiliate Pipeline — Entry point."""

import sys

from src.models.base import init_db
from src.utils.logger import setup_logging

logger = setup_logging()


def main():
    logger.info("Affiliate Pipeline starting...")
    init_db()
    logger.info("Database initialized.")

    if len(sys.argv) > 1 and sys.argv[1] == "crawl":
        _cmd_crawl(sys.argv[2:])
        return

    if len(sys.argv) > 1 and sys.argv[1] == "generate":
        _cmd_generate(sys.argv[2:])
        return

    # TODO: Start Telegram bot (M3)
    logger.info("Bot not yet implemented. Usage: python -m src.main crawl|generate ...")


def _cmd_crawl(urls: list[str]):
    from src.crawler import crawl_product

    for url in urls:
        logger.info("Crawling: %s", url)
        product = crawl_product(url)
        if product:
            logger.info("Done: %s — %s", product.name, product.price)
        else:
            logger.error("Failed to crawl: %s", url)


def _cmd_generate(args: list[str]):
    from src.generator import generate_post
    from src.models.base import get_session
    from src.models.product import Product

    if not args:
        logger.error("Usage: python -m src.main generate <product_id>")
        return

    session = get_session()
    try:
        for pid_str in args:
            pid = int(pid_str)
            product = session.query(Product).get(pid)
            if not product:
                logger.error("Product id=%d not found", pid)
                continue
            post = generate_post(product)
            if post:
                logger.info("Post %d created: status=%s, %d chars", post.id, post.status, len(post.content or ""))
            else:
                logger.error("Failed to generate post for product %d", pid)
    finally:
        session.close()


if __name__ == "__main__":
    main()
