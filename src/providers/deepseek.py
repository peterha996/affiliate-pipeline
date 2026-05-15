import json
import logging
import os

from openai import OpenAI

from src.providers.interface import AIProvider, ProductInfo
from src.utils.config import get_config

logger = logging.getLogger("affiliate")

DEEPSEEK_BASE_URL = "https://api.deepseek.com"


class DeepSeekProvider(AIProvider):
    def __init__(self):
        cfg = get_config().ai_deepseek
        self._client = OpenAI(
            api_key=os.getenv("DEEPSEEK_API_KEY"),
            base_url=DEEPSEEK_BASE_URL,
        )
        self._model = cfg.model
        self._max_tokens = cfg.max_tokens
        self._temperature = cfg.temperature

    def generate_text(self, prompt: str) -> str:
        logger.info("DeepSeek generating text, model=%s", self._model)
        response = self._client.chat.completions.create(
            model=self._model,
            max_tokens=self._max_tokens,
            temperature=self._temperature,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "Bạn là copywriter người Việt chuyên viết bài review sản phẩm Shopee. "
                        "Giọng văn: thân thiện, cá nhân, tự nhiên. Dùng tiếng Việt."
                    ),
                },
                {"role": "user", "content": prompt},
            ],
        )
        text = response.choices[0].message.content
        logger.info("DeepSeek response: %d chars", len(text))
        return text

    def generate_image(self, prompt: str) -> "Image":
        raise NotImplementedError("DeepSeek does not support image generation")

    def extract_product_info(self, html: str) -> ProductInfo:
        logger.info("DeepSeek extracting product info from %d bytes", len(html))
        html = html[:8000]
        response = self._client.chat.completions.create(
            model=self._model,
            max_tokens=1024,
            temperature=0.3,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "Bạn là công cụ trích xuất thông tin sản phẩm từ HTML. "
                        "Chỉ trả về JSON. Các trường: name, price, description, rating, images (list URL)."
                    ),
                },
                {
                    "role": "user",
                    "content": f"Trích xuất thông tin sản phẩm từ HTML sau. Chỉ trả về JSON:\n\nHTML:\n{html}",
                },
            ],
        )
        try:
            text = response.choices[0].message.content
            data = json.loads(text)
            return ProductInfo(
                name=data.get("name", ""),
                price=data.get("price", ""),
                description=data.get("description", ""),
                rating=data.get("rating", ""),
                images=data.get("images", []),
            )
        except (json.JSONDecodeError, KeyError):
            logger.warning("DeepSeek returned non-JSON, using empty ProductInfo")
            return ProductInfo()
