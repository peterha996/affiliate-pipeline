import logging
import os

from src.models.product import Product
from src.providers.interface import get_provider
from src.utils.config import get_config

logger = logging.getLogger("affiliate")

_PROVIDER_ENV_KEYS = {
    "replicate": "REPLICATE_API_TOKEN",
    "gemini": "GEMINI_API_KEY",
}

_PLACEHOLDER_PREFIXES = ("r8_xxx", "sk-xxx", "your_")


def _should_skip_image_gen() -> bool:
    cfg = get_config()
    provider_name = cfg.ai_image.get("provider", "replicate")
    env_key = _PROVIDER_ENV_KEYS.get(provider_name, "REPLICATE_API_TOKEN")
    token = os.getenv(env_key, "")

    if not token:
        logger.info("%s not set, skipping image generation", env_key)
        return True
    for prefix in _PLACEHOLDER_PREFIXES:
        if token.startswith(prefix):
            logger.info("%s is a placeholder, skipping image generation", env_key)
            return True
    return False


def generate_images(product: Product, count: int = 2) -> list[str]:
    """Generate product images, save to output dir, return list of file paths."""
    if _should_skip_image_gen():
        return []

    cfg = get_config()
    image_cfg = cfg.ai_image
    provider = get_provider(image_cfg.get("provider", "replicate"))

    prompt = _build_image_prompt(product)
    saved_paths = []

    for i in range(count):
        logger.info("Generating image %d/%d for: %s", i + 1, count, product.name[:40])
        img = provider.generate_image(prompt)

        filename = f"product_{product.id}_{i + 1}.png"
        filepath = cfg.output_path / filename
        img.save(filepath, "PNG")
        saved_paths.append(str(filepath))
        logger.info("Saved: %s", filepath)

    return saved_paths


def _build_image_prompt(product: Product) -> str:
    parts = [f"Professional product photo of {product.name}"]
    if product.description:
        desc = product.description[:100].strip()
        if desc:
            parts.append(f"({desc})")
    parts.append(
        "clean product photography, white background, studio lighting, "
        "e-commerce style, high resolution, no text overlay, no watermark"
    )
    return " ".join(parts)
