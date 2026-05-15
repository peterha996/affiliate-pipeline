import os
import pytest
from src.providers.interface import AIProvider, ProductInfo, get_provider


@pytest.fixture(autouse=True)
def _set_dummy_api_keys():
    os.environ.setdefault("ANTHROPIC_API_KEY", "test-key")
    os.environ.setdefault("OPENAI_API_KEY", "test-key")
    os.environ.setdefault("DEEPSEEK_API_KEY", "test-key")
    os.environ.setdefault("GEMINI_API_KEY", "test-key")
    os.environ.setdefault("REPLICATE_API_TOKEN", "test-key")


class TestProductInfo:
    def test_defaults(self):
        info = ProductInfo()
        assert info.name == ""
        assert info.specs == {}
        assert info.images == []

    def test_full_init(self):
        info = ProductInfo(
            name="Test",
            price="100000",
            description="Desc",
            rating="4.5",
            images=["img1.jpg"],
        )
        assert info.name == "Test"
        assert info.rating == "4.5"


class TestGetProvider:
    def test_returns_claude(self):
        p = get_provider("claude")
        from src.providers.claude import ClaudeProvider
        assert isinstance(p, ClaudeProvider)

    def test_returns_openai(self):
        p = get_provider("openai")
        from src.providers.openai import OpenAIProvider
        assert isinstance(p, OpenAIProvider)

    def test_returns_deepseek(self):
        p = get_provider("deepseek")
        from src.providers.deepseek import DeepSeekProvider
        assert isinstance(p, DeepSeekProvider)

    def test_returns_gemini(self):
        p = get_provider("gemini")
        from src.providers.gemini import GeminiProvider
        assert isinstance(p, GeminiProvider)

    def test_returns_replicate(self):
        p = get_provider("replicate")
        from src.providers.replicate import ReplicateProvider
        assert isinstance(p, ReplicateProvider)

    def test_unknown_provider_raises(self):
        with pytest.raises(ValueError, match="Unknown AI provider"):
            get_provider("unknown")
