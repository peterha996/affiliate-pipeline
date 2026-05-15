import logging
import os

import anthropic

from src.providers.interface import AIProvider, ProductInfo
from src.utils.config import get_config

logger = logging.getLogger("affiliate")


class ClaudeProvider(AIProvider):
    def __init__(self):
        cfg = get_config().ai_writer
        self._client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
        self._model = cfg.model
        self._max_tokens = cfg.max_tokens
        self._temperature = cfg.temperature

    def generate_text(self, prompt: str) -> str:
        logger.info("Claude generating text, model=%s", self._model)
        response = self._client.messages.create(
            model=self._model,
            max_tokens=self._max_tokens,
            temperature=self._temperature,
            system=(
                "Bạn là copywriter người Việt chuyên viết bài review sản phẩm Shopee. "
                "Giọng văn: thân thiện, cá nhân, tự nhiên như đang trò chuyện với bạn bè. "
                "Dùng tiếng Việt, có thể thêm icon cảm xúc phù hợp. "
                "Viết ngắn gọn, súc tích, không dài dòng."
            ),
            messages=[{"role": "user", "content": prompt}],
        )
        text = response.content[0].text
        logger.info("Claude response: %d chars", len(text))
        return text

    def generate_image(self, prompt: str) -> "Image":
        raise NotImplementedError("Claude does not support image generation")

    def extract_product_info(self, html: str) -> ProductInfo:
        logger.info("Claude extracting product info from %d bytes", len(html))
        html = html[:8000]
        response = self._client.messages.create(
            model=self._model,
            max_tokens=1024,
            temperature=0.3,
            system=(
                "Bạn là công cụ trích xuất thông tin sản phẩm từ HTML. "
                "Chỉ trả về JSON, không thêm bất kỳ text nào khác."
            ),
            messages=[{
                "role": "user",
                "content": (
                    "Trích xuất thông tin sản phẩm từ HTML bên dưới. "
                    "Trả về JSON với các trường: name, price, description, rating, images (list URL). "
                    "Nếu không tìm thấy, để chuỗi rỗng.\n\n"
                    f"HTML:\n{html}"
                ),
            }],
        )
        import json
        try:
            data = json.loads(response.content[0].text)
            return ProductInfo(
                name=data.get("name", ""),
                price=data.get("price", ""),
                description=data.get("description", ""),
                rating=data.get("rating", ""),
                images=data.get("images", []),
            )
        except (json.JSONDecodeError, KeyError):
            logger.warning("Claude returned non-JSON, using empty ProductInfo")
            return ProductInfo()
