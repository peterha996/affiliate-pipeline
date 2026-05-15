import logging
import os
import time
from io import BytesIO

import replicate
import httpx
from PIL import Image

from src.providers.interface import AIProvider, ProductInfo
from src.utils.config import get_config

logger = logging.getLogger("affiliate")


class ReplicateProvider(AIProvider):
    def __init__(self):
        cfg = get_config().ai_image
        self._model = cfg.get("model", "stability-ai/sdxl")
        self._width = cfg.get("width", 1024)
        self._height = cfg.get("height", 1024)
        os.environ.setdefault("REPLICATE_API_TOKEN", os.getenv("REPLICATE_API_TOKEN", ""))

    def generate_text(self, prompt: str) -> str:
        raise NotImplementedError("Replicate is for image generation only")

    def generate_image(self, prompt: str) -> Image.Image:
        logger.info("Replicate generating image, model=%s", self._model)
        output = replicate.run(
            self._model,
            input={
                "prompt": prompt,
                "width": self._width,
                "height": self._height,
                "num_outputs": 1,
            },
        )

        image_url = output[0] if isinstance(output, list) else output
        logger.info("Replicate image URL: %s", str(image_url)[:80])

        response = httpx.get(str(image_url), timeout=60)
        response.raise_for_status()
        img = Image.open(BytesIO(response.content))
        logger.info("Replicate image: %dx%d", img.width, img.height)
        return img

    def extract_product_info(self, html: str) -> ProductInfo:
        raise NotImplementedError("Replicate does not support text extraction")
