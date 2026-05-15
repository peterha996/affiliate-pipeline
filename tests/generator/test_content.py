import pytest
from unittest.mock import MagicMock, patch

from src.models.product import Product
from src.generator.content import generate_review, _build_prompt, _make_link_text


@pytest.fixture
def sample_product():
    p = Product(
        id=1,
        shopee_url="https://shopee.vn/product/123",
        affiliate_url="https://shope.ee/test123",
        name="Áo Thun Cotton Form Rộng",
        price="149000",
        description="Áo thun 100% cotton, thoáng mát",
        rating="4.8",
    )
    p.specs = {"Chất liệu": "Cotton", "Size": "M, L, XL"}
    return p


class TestBuildPrompt:
    def test_includes_product_name(self, sample_product):
        from src.utils.config import get_config
        cfg = get_config()
        prompt = _build_prompt(sample_product, cfg.content)
        assert "Áo Thun Cotton Form Rộng" in prompt
        assert "149000" in prompt
        assert "4.8" in prompt
        assert "Cotton" in prompt
        assert "tiếng Việt" in prompt

    def test_handles_empty_specs(self, sample_product):
        from src.utils.config import get_config
        sample_product.specs = {}
        prompt = _build_prompt(sample_product, get_config().content)
        assert "Không có" in prompt


class TestMakeLinkText:
    def test_contains_affiliate_url(self, sample_product):
        result = _make_link_text(sample_product)
        assert "shope.ee/test123" in result
        assert "Mua ngay" in result


class TestGenerateReview:
    @patch("src.generator.content.get_provider")
    def test_calls_provider_and_inserts_link(self, mock_get_provider, sample_product):
        mock_provider = MagicMock()
        mock_provider.generate_text.return_value = "Bài review mẫu về áo thun"
        mock_get_provider.return_value = mock_provider

        result = generate_review(sample_product)

        mock_provider.generate_text.assert_called_once()
        assert "Bài review mẫu" in result
        assert "shope.ee/test123" in result

    @patch("src.generator.content.get_provider")
    def test_truncates_long_review(self, mock_get_provider, sample_product):
        mock_provider = MagicMock()
        mock_provider.generate_text.return_value = "x" * 1000
        mock_get_provider.return_value = mock_provider

        result = generate_review(sample_product)
        assert len(result) <= 800  # max_length from config
