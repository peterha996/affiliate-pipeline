import os
from pathlib import Path
from dataclasses import dataclass, field

import yaml
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[2]
CONFIG_DIR = PROJECT_ROOT / "config"

load_dotenv(CONFIG_DIR / ".env")


@dataclass
class AppConfig:
    name: str = "affiliate-pipeline"
    data_dir: str = "data"
    output_dir: str = "output"


@dataclass
class DatabaseConfig:
    path: str = "data/pipeline.db"


@dataclass
class AIConfig:
    provider: str = "claude"
    model: str = "claude-haiku-4-5-20251001"
    max_tokens: int = 2000
    temperature: float = 0.8


@dataclass
class CrawlerConfig:
    user_agent: str = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    request_timeout: int = 30
    rate_limit_seconds: float = 5.0
    use_selenium_fallback: bool = True


@dataclass
class ContentConfig:
    tone: str = "personal"
    style: str = "friendly_casual"
    language: str = "vi"
    max_length: int = 800
    auto_insert_affiliate_link: bool = True


@dataclass
class PublishingConfig:
    platforms: list = field(default_factory=lambda: ["facebook"])
    threads_fallback_telegram: bool = True


@dataclass
class SchedulerConfig:
    check_interval_minutes: int = 5
    auto_publish_missed: bool = True


@dataclass
class Config:
    app: AppConfig = field(default_factory=AppConfig)
    database: DatabaseConfig = field(default_factory=DatabaseConfig)
    ai_writer: AIConfig = field(default_factory=AIConfig)
    ai_crawler: AIConfig = field(default_factory=AIConfig)
    ai_deepseek: AIConfig = field(default_factory=AIConfig)
    ai_gemini: dict = field(default_factory=dict)
    ai_image: dict = field(default_factory=dict)
    crawler: CrawlerConfig = field(default_factory=CrawlerConfig)
    content: ContentConfig = field(default_factory=ContentConfig)
    publishing: PublishingConfig = field(default_factory=PublishingConfig)
    scheduler: SchedulerConfig = field(default_factory=SchedulerConfig)

    @property
    def db_path(self) -> Path:
        return PROJECT_ROOT / self.database.path

    @property
    def output_path(self) -> Path:
        p = PROJECT_ROOT / self.app.output_dir
        p.mkdir(parents=True, exist_ok=True)
        return p

    @classmethod
    def load(cls) -> "Config":
        config_file = CONFIG_DIR / "config.yaml"
        if not config_file.exists():
            return cls()

        with open(config_file, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f) or {}

        return cls(
            app=AppConfig(**data.get("app", {})),
            database=DatabaseConfig(**data.get("database", {})),
            crawler=CrawlerConfig(**data.get("crawler", {})),
            ai_writer=AIConfig(**data.get("ai", {}).get("writer", {})),
            ai_crawler=AIConfig(**data.get("ai", {}).get("crawler", {})),
            ai_deepseek=AIConfig(**data.get("ai", {}).get("deepseek", {})),
            ai_gemini=data.get("ai", {}).get("gemini", {}),
            ai_image=data.get("ai", {}).get("image", {}),
            content=ContentConfig(**data.get("content", {})),
            publishing=PublishingConfig(**data.get("publishing", {})),
            scheduler=SchedulerConfig(**data.get("scheduler", {})),
        )


_config: Config | None = None


def get_config() -> Config:
    global _config
    if _config is None:
        _config = Config.load()
    return _config
