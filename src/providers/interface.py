from abc import ABC, abstractmethod
from dataclasses import dataclass, field


@dataclass
class ProductInfo:
    name: str = ""
    price: str = ""
    description: str = ""
    specs: dict = field(default_factory=dict)
    rating: str = ""
    images: list = field(default_factory=list)


class AIProvider(ABC):
    @abstractmethod
    def generate_text(self, prompt: str) -> str:
        ...

    @abstractmethod
    def generate_image(self, prompt: str) -> "Image":
        ...

    @abstractmethod
    def extract_product_info(self, html: str) -> ProductInfo:
        ...


def get_provider(name: str) -> AIProvider:
    """Factory: return the configured provider instance.

    Names match config values: 'claude', 'openai', 'deepseek', 'gemini', 'replicate'.
    """
    from src.providers.claude import ClaudeProvider
    from src.providers.openai import OpenAIProvider
    from src.providers.deepseek import DeepSeekProvider
    from src.providers.gemini import GeminiProvider
    from src.providers.replicate import ReplicateProvider

    registry = {
        "claude": ClaudeProvider,
        "openai": OpenAIProvider,
        "deepseek": DeepSeekProvider,
        "gemini": GeminiProvider,
        "replicate": ReplicateProvider,
    }
    cls = registry.get(name)
    if cls is None:
        raise ValueError(f"Unknown AI provider: {name}. Choose: {list(registry.keys())}")
    return cls()
