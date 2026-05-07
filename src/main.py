"""Affiliate Pipeline — Entry point."""

from src.models.base import init_db
from src.utils.logger import setup_logging


def main():
    logger = setup_logging()
    logger.info("Affiliate Pipeline starting...")

    init_db()
    logger.info("Database initialized.")

    # TODO: Start Telegram bot (M3)
    logger.info("Bot not yet implemented. Exiting.")


if __name__ == "__main__":
    main()
