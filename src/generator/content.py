import logging

from src.models.product import Product
from src.providers.interface import get_provider
from src.utils.config import get_config

logger = logging.getLogger("affiliate")


def generate_review(product: Product) -> str:
    cfg = get_config()
    writer_cfg = cfg.ai_writer
    content_cfg = cfg.content

    provider = get_provider(writer_cfg.provider)

    prompt = _build_prompt(product, content_cfg)
    logger.info("Generating review for: %s", product.name[:50])

    review = provider.generate_text(prompt)

    if content_cfg.auto_insert_affiliate_link and product.affiliate_url:
        link_text = _make_link_text(product)
        max_content_len = content_cfg.max_length - len(link_text)
        if len(review) > max_content_len:
            review = _truncate_at_word(review, max_content_len)
        review = review + link_text
    elif len(review) > content_cfg.max_length:
        review = _truncate_at_word(review, content_cfg.max_length)

    return review


def _truncate_at_word(text: str, max_len: int) -> str:
    if len(text) <= max_len:
        return text
    text = text[:max_len]
    space = text.rfind(" ")
    if space > 0:
        text = text[:space]
    else:
        text = text[: max_len - 3]
    return text + "..."


def _build_prompt(product: Product, content_cfg) -> str:
    specs_text = ""
    if product.specs:
        specs_text = "\n".join(f"- {k}: {v}" for k, v in product.specs.items())

    return f"""Viết bài review ngắn cho sản phẩm sau:

Tên: {product.name}
Giá: {product.price}₫
Đánh giá: {product.rating}/5
Mô tả: {product.description[:300] if product.description else 'Không có'}
Thông số: {specs_text if specs_text else 'Không có'}

Yêu cầu:
- Độ dài: tối đa {content_cfg.max_length} ký tự
- Giọng văn: {content_cfg.style.replace('_', ' ')}
- Ngôn ngữ: tiếng Việt
- Tập trung vào lợi ích, trải nghiệm thực tế
- Không quảng cáo lố, giữ tự nhiên
- Dùng icon cảm xúc phù hợp (1-3 icon)"""


def _make_link_text(product: Product) -> str:
    return f"\n\nMua ngay: {product.affiliate_url}"
