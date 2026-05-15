import logging
import os
from io import BytesIO

from PIL import Image

from src.providers.interface import AIProvider, ProductInfo
from src.utils.config import get_config

logger = logging.getLogger("affiliate")


class GeminiProvider(AIProvider):
    def __init__(self):
        cfg = get_config().ai_gemini
        self._api_key = os.getenv("GEMINI_API_KEY")
        self._text_model = cfg.get("text_model", "gemini-2.0-flash")
        self._image_model = cfg.get("image_model", "gemini-2.0-flash-exp")
        self._max_tokens = cfg.get("max_tokens", 2000)
        self._temperature = cfg.get("temperature", 0.8)

    @property
    def _client(self):
        from google import genai
        return genai.Client(api_key=self._api_key)

    def generate_text(self, prompt: str) -> str:
        logger.info("Gemini generating text, model=%s", self._text_model)
        response = self._client.models.generate_content(
            model=self._text_model,
            contents=prompt,
            config={
                "max_output_tokens": self._max_tokens,
                "temperature": self._temperature,
                "system_instruction": (
                    "Bạn là copywriter người Việt chuyên viết bài review sản phẩm Shopee. "
                    "Giọng văn: thân thiện, cá nhân, tự nhiên. Dùng tiếng Việt."
                ),
            },
        )
        text = response.text
        logger.info("Gemini response: %d chars", len(text))
        return text

    def generate_image(self, prompt: str) -> Image.Image:
        logger.info("Gemini generating image, model=%s", self._image_model)

        # Gemini 2.0 Flash image generation
        response = self._client.models.generate_content(
            model=self._image_model,
            contents=(
                f"{prompt}\n\n"
                "Generate a clean, professional product photo. "
                "No text, no watermark, no logo overlay."
            ),
            config={"response_modalities": ["IMAGE", "TEXT"]},
        )

        for part in response.candidates[0].content.parts:
            if getattr(part, "inline_data", None):
                img = Image.open(BytesIO(part.inline_data.data))
                logger.info("Gemini image: %dx%d", img.width, img.height)
                return img

        # Fallback: try text-to-image via Imagen
        logger.info("No inline image, trying Imagen fallback")
        response = self._client.models.generate_images(
            model="imagen-3.0-generate-001",
            prompt=prompt,
            config={"number_of_images": 1},
        )
        if response.generated_images:
            img_data = response.generated_images[0].image.image_bytes
            img = Image.open(BytesIO(img_data))
            logger.info("Imagen image: %dx%d", img.width, img.height)
            return img

        raise RuntimeError("Gemini did not return an image")

    def extract_product_info(self, html: str) -> ProductInfo:
        import json
        logger.info("Gemini extracting product info from %d bytes", len(html))
        html = html[:8000]
        response = self._client.models.generate_content(
            model=self._text_model,
            contents=(
                "Trích xuất thông tin sản phẩm từ HTML sau. Chỉ trả về JSON.\n"
                "Các trường: name, price, description, rating, images (list URL).\n\n"
                f"HTML:\n{html}"
            ),
            config={
                "max_output_tokens": 1024,
                "temperature": 0.3,
                "system_instruction": (
                    "Bạn là công cụ trích xuất thông tin sản phẩm từ HTML. "
                    "Chỉ trả về JSON, không thêm text nào khác."
                ),
            },
        )
        try:
            text = response.text
            data = json.loads(text)
            return ProductInfo(
                name=data.get("name", ""),
                price=data.get("price", ""),
                description=data.get("description", ""),
                rating=data.get("rating", ""),
                images=data.get("images", []),
            )
        except (json.JSONDecodeError, KeyError):
            logger.warning("Gemini returned non-JSON")
            return ProductInfo()
